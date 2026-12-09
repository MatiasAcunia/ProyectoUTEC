import io
import json
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock
from urllib import error

import http_client
from http_client import WebhookError
from processor import ErrorProcesamiento, Limites
from consumidor import Consumidor, EstadoConsumidor
from persistencia import ErrorEstado, cargar_estado, guardar_estado


def ejecutar_lote(inbox, estado, webhook, **opciones):
    """Prueba un grupo de consultas, una invocación individual por elemento, sin esperas."""
    consumidor = Consumidor(inbox, estado, "http://n8n.test", llamar_webhook=webhook, **opciones)
    diferidas = consumidor.consultar_canal()
    for _ in range(len(consumidor.consultas_pendientes)):
        if consumidor.detener_evento.is_set():
            break
        consumidor.procesar_siguiente()
    return diferidas


class PersistenciaTests(unittest.TestCase):
    def test_round_trip_state_indexed_by_identifier(self):
        with tempfile.TemporaryDirectory() as directorio:
            ruta = Path(directorio) / "data" / "state.json"
            estado = {
                "consulta_001": {
                    "id": "consulta_001",
                    "status": "resolved",
                    "answer": "Respuesta de prueba",
                }
            }

            guardar_estado(ruta, estado)

            self.assertEqual(cargar_estado(ruta), estado)

    def test_corrupt_state_is_reported_without_replacement(self):
        with tempfile.TemporaryDirectory() as directorio:
            ruta = Path(directorio) / "state.json"
            contenido_corrupto = "{estado incompleto"
            ruta.write_text(contenido_corrupto, encoding="utf-8")

            with self.assertRaises(ErrorEstado):
                cargar_estado(ruta)

            self.assertEqual(ruta.read_text(encoding="utf-8"), contenido_corrupto)


class ProcesadorTests(unittest.TestCase):
    def test_skips_finished_queries_and_retries_errors(self):
        with tempfile.TemporaryDirectory() as directorio:
            raiz = Path(directorio)
            inbox = raiz / "inbox"
            inbox.mkdir()
            (inbox / "consulta_finalizada.txt").write_text("Consulta ya resuelta", encoding="utf-8")
            (inbox / "consulta_error.txt").write_text("Consulta que debe reintentarse", encoding="utf-8")
            (inbox / "consulta_nueva.txt").write_text("Consulta nueva de prueba", encoding="utf-8")
            ruta_estado = raiz / "data" / "state.json"
            guardar_estado(
                ruta_estado,
                {
                    "consulta_finalizada": {
                        "id": "consulta_finalizada",
                        "status": "resolved",
                        "answer": "Ya estaba resuelta",
                    },
                    "consulta_error": {
                        "id": "consulta_error",
                        "status": "error",
                        "reason": "Fallo anterior",
                    },
                    "resultado_anterior": {
                        "id": "resultado_anterior",
                        "status": "needs_review",
                        "reason": "Requiere revisión",
                    },
                },
            )
            llamadas = []

            def webhook(url, payload):
                llamadas.append(payload["id"])
                return {
                    "id": payload["id"],
                    "status": "resolved",
                    "category": "cursos",
                    "answer": "Respuesta",
                    "reason": None,
                    "sources": ["cursos"],
                }

            ejecutar_lote(inbox, ruta_estado, webhook)

            estado = cargar_estado(ruta_estado)
            self.assertEqual(llamadas, ["consulta_error", "consulta_nueva"])
            self.assertEqual(estado["consulta_finalizada"]["answer"], "Ya estaba resuelta")
            self.assertEqual(estado["consulta_error"]["status"], "resolved")
            self.assertEqual(estado["resultado_anterior"]["status"], "needs_review")
            self.assertEqual(estado["consulta_nueva"]["status"], "resolved")

    def test_webhook_error_is_saved_and_retried_on_next_run(self):
        with tempfile.TemporaryDirectory() as directorio:
            raiz = Path(directorio)
            inbox = raiz / "inbox"
            inbox.mkdir()
            (inbox / "consulta_001.txt").write_text("Pregunta de prueba sobre cursos", encoding="utf-8")
            ruta_estado = raiz / "state.json"
            intentos = 0

            def webhook(url, payload):
                nonlocal intentos
                intentos += 1
                if intentos == 1:
                    raise WebhookError("Webhook no disponible")
                return {
                    "id": payload["id"],
                    "status": "needs_review",
                    "category": "institucion",
                    "answer": None,
                    "reason": "Falta información",
                    "sources": [],
                }

            ejecutar_lote(inbox, ruta_estado, webhook)
            self.assertEqual(cargar_estado(ruta_estado)["consulta_001"]["status"], "error")

            ejecutar_lote(inbox, ruta_estado, webhook)

            self.assertEqual(intentos, 2)
            self.assertEqual(cargar_estado(ruta_estado)["consulta_001"]["status"], "needs_review")


def respuesta_valida(identificador, status="resolved"):
    return {
        "id": identificador,
        "category": "cursos",
        "status": status,
        "answer": "Respuesta" if status == "resolved" else None,
        "reason": None if status == "resolved" else "Falta información",
        "sources": ["cursos"],
    }


class BufferTests(unittest.TestCase):
    """Buffer secuencial, control de carga, errores y recuperación (n8n simulado)."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.raiz = Path(self._tmp.name)
        self.inbox = self.raiz / "inbox"
        self.inbox.mkdir()
        self.estado = self.raiz / "data" / "state.json"

    def crear(self, cantidad, texto="¿Cuándo comienza el curso de programación?"):
        for numero in range(1, cantidad + 1):
            (self.inbox / f"consulta_{numero:03d}.txt").write_text(texto, encoding="utf-8")

    def ejecutar(self, webhook, **opciones):
        return ejecutar_lote(self.inbox, self.estado, webhook, **opciones)

    def test_sequential_in_arrival_order_without_overlap(self):
        self.crear(4)
        orden, en_curso, maximo = [], 0, 0

        def webhook(url, payload):
            nonlocal en_curso, maximo
            en_curso += 1
            maximo = max(maximo, en_curso)
            orden.append(payload["id"])
            en_curso -= 1
            return respuesta_valida(payload["id"])

        self.ejecutar(webhook)

        self.assertEqual(orden, [f"consulta_{n:03d}" for n in range(1, 5)])
        self.assertEqual(maximo, 1)

    def test_buffer_limit_rejects_excess_and_keeps_it_for_later(self):
        self.crear(5)
        llamadas = []

        def webhook(url, payload):
            llamadas.append(payload["id"])
            return respuesta_valida(payload["id"])

        with self.assertLogs("utec", "WARNING") as registro:
            diferidas = self.ejecutar(webhook, limites=Limites(max_pendientes=2))

        self.assertEqual(llamadas, ["consulta_001", "consulta_002"])
        self.assertEqual(diferidas, 3)
        self.assertTrue(any("DIFERIDA" in linea and "consulta_003" in linea for linea in registro.output))
        self.assertEqual(len(list(self.inbox.glob("*.txt"))), 5)

        self.ejecutar(webhook, limites=Limites(max_pendientes=10))
        self.assertEqual(len(llamadas), 5)
        self.assertEqual(len(set(llamadas)), 5)

    def test_failure_does_not_stop_next_queries_and_failed_one_is_retried(self):
        self.crear(3)
        fallar = {"consulta_002"}

        def webhook(url, payload):
            if payload["id"] in fallar:
                raise WebhookError("n8n inaccesible")
            return respuesta_valida(payload["id"])

        self.ejecutar(webhook)
        estado = cargar_estado(self.estado)
        self.assertEqual(estado["consulta_003"]["status"], "resolved")
        self.assertEqual(estado["consulta_002"]["status"], "error")
        self.assertTrue(estado["consulta_002"]["recoverable"])

        fallar.clear()
        self.ejecutar(webhook)
        self.assertEqual(cargar_estado(self.estado)["consulta_002"]["status"], "resolved")

    def test_no_duplicate_processing_across_runs(self):
        self.crear(3)
        llamadas = []

        def webhook(url, payload):
            llamadas.append(payload["id"])
            return respuesta_valida(payload["id"], "needs_review")

        self.ejecutar(webhook)
        self.ejecutar(webhook)

        self.assertEqual(sorted(llamadas), sorted(set(llamadas)))
        self.assertEqual(len(llamadas), 3)

    def test_n8n_error_types_are_recoverable_errors(self):
        cuerpo_invalido = mock.MagicMock()
        cuerpo_invalido.__enter__.return_value.read.return_value = b"<html>no es json"
        casos = {
            "inaccesible": error.URLError("conexión rechazada"),
            "timeout": TimeoutError("timed out"),
            "http 404": error.HTTPError("http://n8n.test", 404, "Not Found", {}, io.BytesIO()),
            "http 500": error.HTTPError("http://n8n.test", 500, "Error", {}, io.BytesIO()),
            "json inválido": cuerpo_invalido,
        }
        for nombre, efecto in casos.items():
            with self.subTest(nombre):
                self.estado.unlink(missing_ok=True)
                self.crear(1)
                if isinstance(efecto, Exception):
                    parche = mock.patch.object(http_client.request, "urlopen", side_effect=efecto)
                else:
                    parche = mock.patch.object(http_client.request, "urlopen", return_value=efecto)
                with parche, self.assertLogs("utec", "ERROR"):
                    self.ejecutar(None)
                registro = cargar_estado(self.estado)["consulta_001"]
                self.assertEqual(registro["status"], "error")
                self.assertTrue(registro["recoverable"])
                self.assertTrue(registro["reason"])

    def test_timeout_setting_is_passed_to_http_client(self):
        self.crear(1)
        with mock.patch("processor.call_n8n", side_effect=lambda u, p, timeout: respuesta_valida(p["id"])) as parche:
            self.ejecutar(None, limites=Limites(timeout_http=7))
        self.assertEqual(parche.call_args.kwargs["timeout"], 7)

    def test_contract_violations_are_errors(self):
        malas = {
            "sin campos": lambda i: {"id": i, "status": "resolved"},
            "otro id": lambda i: respuesta_valida("otra"),
            "estado inválido": lambda i: {**respuesta_valida(i), "status": "error"},
            "sources inválido": lambda i: {**respuesta_valida(i), "sources": "cursos"},
            "resolved sin answer": lambda i: {**respuesta_valida(i), "answer": None},
        }
        for nombre, construir in malas.items():
            with self.subTest(nombre):
                self.estado.unlink(missing_ok=True)
                self.crear(1)
                with self.assertLogs("utec", "ERROR"):
                    self.ejecutar(lambda url, payload: construir(payload["id"]))
                registro = cargar_estado(self.estado)["consulta_001"]
                self.assertEqual(registro["status"], "error")
                self.assertNotIn("answer", registro)

    def test_invalid_query_is_not_recoverable_and_not_sent(self):
        (self.inbox / "consulta_001.txt").write_text("x" * 20, encoding="utf-8")
        (self.inbox / "consulta_002.txt").write_bytes(b"\xff\xfe\xfa invalido")
        (self.inbox / "consulta_003.txt").write_text("¿Cuándo comienza el curso? " * 200, encoding="utf-8")
        llamadas = []

        def webhook(url, payload):
            llamadas.append(payload["id"])
            return respuesta_valida(payload["id"])

        with self.assertLogs("utec", "ERROR"):
            self.ejecutar(webhook)
        estado = cargar_estado(self.estado)
        self.assertEqual(llamadas, [])
        for identificador in ("consulta_001", "consulta_002", "consulta_003"):
            self.assertFalse(estado[identificador]["recoverable"])

        self.ejecutar(webhook)  # no se reintentan automáticamente
        self.assertEqual(llamadas, [])

    def test_attempt_limit_turns_recoverable_error_into_final_one(self):
        self.crear(1)

        def webhook(url, payload):
            raise WebhookError("caído")

        with self.assertLogs("utec", "ERROR"):
            for _ in range(3):
                self.ejecutar(webhook, limites=Limites(max_intentos=3))
        registro = cargar_estado(self.estado)["consulta_001"]
        self.assertEqual(registro["attempts"], 3)
        self.assertFalse(registro["recoverable"])

    def test_recovers_query_left_in_processing_after_crash(self):
        self.crear(2)
        guardar_estado(self.estado, {"consulta_001": {"id": "consulta_001", "status": "processing", "attempts": 1}})
        llamadas = []

        def webhook(url, payload):
            llamadas.append(payload["id"])
            return respuesta_valida(payload["id"])

        self.ejecutar(webhook)

        self.assertEqual(llamadas, ["consulta_001", "consulta_002"])
        self.assertEqual(cargar_estado(self.estado)["consulta_001"]["status"], "resolved")

    def test_keyboard_interrupt_leaves_consistent_state_and_stops(self):
        self.crear(3)

        def webhook(url, payload):
            if payload["id"] == "consulta_002":
                raise KeyboardInterrupt
            return respuesta_valida(payload["id"])

        consumidor = Consumidor(self.inbox, self.estado, "http://n8n.test", llamar_webhook=webhook)
        with mock.patch.object(consumidor.detener_evento, "wait", return_value=False), self.assertLogs("utec", "WARNING"):
            consumidor.iniciar()
        estado = cargar_estado(self.estado)
        self.assertEqual(estado["consulta_001"]["status"], "resolved")
        self.assertEqual(estado["consulta_002"]["status"], "error")
        self.assertTrue(estado["consulta_002"]["recoverable"])
        self.assertNotIn("consulta_003", estado)
        self.assertFalse(any(e["status"] == "processing" for e in estado.values()))

        self.ejecutar(lambda url, payload: respuesta_valida(payload["id"]))
        self.assertEqual({e["status"] for e in cargar_estado(self.estado).values()}, {"resolved"})

    def test_graceful_shutdown_finishes_current_and_keeps_rest_pending(self):
        self.crear(3)
        detener = threading.Event()
        llamadas = []

        def webhook(url, payload):
            llamadas.append(payload["id"])
            detener.set()  # la señal llega mientras se procesa la primera
            return respuesta_valida(payload["id"])

        consumidor = Consumidor(self.inbox, self.estado, "http://n8n.test", detener=detener, llamar_webhook=webhook)
        with self.assertLogs("utec", "WARNING"):
            consumidor.iniciar()

        estado = cargar_estado(self.estado)
        self.assertEqual(llamadas, ["consulta_001"])
        self.assertEqual(estado["consulta_001"]["status"], "resolved")
        self.assertEqual(list(estado), ["consulta_001"])
        self.assertEqual(list(consumidor.consultas_pendientes), ["consulta_002", "consulta_003"])

        self.ejecutar(lambda url, payload: respuesta_valida(payload["id"]))
        self.assertEqual(len(cargar_estado(self.estado)), 3)

    def test_lock_prevents_concurrent_runs(self):
        self.crear(1)
        bloqueo = Path(str(self.estado) + ".lock")
        bloqueo.parent.mkdir(parents=True)
        bloqueo.write_text("", encoding="utf-8")
        consumidor = Consumidor(self.inbox, self.estado, "http://n8n.test")
        with self.assertRaises(ErrorProcesamiento):
            consumidor.iniciar()
        self.assertTrue(bloqueo.exists())

    def test_lock_is_released_after_run(self):
        self.crear(1)
        consumidor = Consumidor(self.inbox, self.estado, "http://n8n.test")
        def webhook(url, payload):
            self.assertTrue(Path(str(self.estado) + ".lock").exists())
            consumidor.detener()
            return respuesta_valida(payload["id"])
        consumidor.llamar_webhook = webhook
        consumidor.iniciar()
        self.assertFalse(Path(str(self.estado) + ".lock").exists())

    def test_persistence_error_aborts_without_losing_pending_queries(self):
        self.crear(2)
        consumidor = Consumidor(self.inbox, self.estado, "http://n8n.test", llamar_webhook=lambda url, payload: respuesta_valida(payload["id"]))
        with mock.patch("processor.guardar_estado", side_effect=ErrorEstado("disco lleno")):
            with self.assertRaises(ErrorEstado):
                consumidor.iniciar()
        self.assertEqual(len(list(self.inbox.glob("*.txt"))), 2)
        self.assertFalse(Path(str(self.estado) + ".lock").exists())


    def test_polling_capacity_and_no_duplicates(self):
        self.crear(25)
        c = Consumidor(self.inbox, self.estado, "http://n8n.test")
        c.consultar_canal()
        c.consultar_canal()
        self.assertEqual(len(c.consultas_pendientes), 20)
        self.assertEqual(c.INTERVALO_POLLING, 15)

    def test_reencola_al_final_y_procesa_una(self):
        self.crear(3)
        webhook = mock.Mock(side_effect=WebhookError("caído"))
        c = Consumidor(self.inbox, self.estado, "http://n8n.test", llamar_webhook=webhook)
        c.consultar_canal()
        c.procesar_siguiente()
        self.assertEqual(webhook.call_count, 1)
        self.assertEqual(list(c.consultas_pendientes), ["consulta_002", "consulta_003", "consulta_001"])
        self.assertIsNone(c.consulta_activa)

    def test_limite_persistente_y_estado_anterior(self):
        self.crear(1)
        guardar_estado(self.estado, {"consulta_001": {"id": "consulta_001", "status": "error", "intentos": 3}})
        webhook = mock.Mock(side_effect=WebhookError("caído"))
        c = Consumidor(self.inbox, self.estado, "http://n8n.test", llamar_webhook=webhook)
        c.consultar_canal()
        c.procesar_siguiente()
        c.consultar_canal()
        self.assertEqual(webhook.call_count, 1)
        self.assertFalse(c.consultas_pendientes)
        self.assertEqual(cargar_estado(self.estado)["consulta_001"]["attempts"], 4)
        nuevo = Consumidor(self.inbox, self.estado, "http://n8n.test")
        nuevo.consultar_canal()
        self.assertFalse(nuevo.consultas_pendientes)

    def test_reintento_manual_no_es_ilimitado(self):
        self.crear(1)
        guardar_estado(self.estado, {"consulta_001": {"id": "consulta_001", "status": "error", "attempts": 4, "recoverable": False}})
        webhook = mock.Mock(side_effect=WebhookError("caído"))
        c = Consumidor(self.inbox, self.estado, "http://n8n.test", reintentar_errores=True, llamar_webhook=webhook)
        for _ in range(10):
            c.consultar_canal()
            c.procesar_siguiente()
        self.assertEqual(webhook.call_count, 4)
        self.assertFalse(c.consultas_pendientes)

    def test_reintento_manual_no_duplica_presupuesto_de_consultas_nuevas(self):
        self.crear(1)
        webhook = mock.Mock(side_effect=WebhookError("caído"))
        c = Consumidor(self.inbox, self.estado, "http://n8n.test", reintentar_errores=True, llamar_webhook=webhook)
        for _ in range(10):
            c.consultar_canal()
            c.procesar_siguiente()
        self.assertEqual(webhook.call_count, 4)
        self.assertFalse(c.consultas_pendientes)

    def test_pausa_y_detencion(self):
        self.crear(1)
        webhook = mock.Mock(return_value=respuesta_valida("consulta_001"))
        c = Consumidor(self.inbox, self.estado, "http://n8n.test", llamar_webhook=webhook)
        c.estado = EstadoConsumidor.CORRIENDO
        c.pausar()
        c.consultar_canal()
        c.procesar_siguiente()
        webhook.assert_not_called()
        c.reanudar()
        c.consultar_canal()
        c.pausar()
        c.detener()
        self.assertEqual(c.estado, EstadoConsumidor.PARADO)
        c.procesar_siguiente()
        webhook.assert_not_called()

    def test_intervalo_entre_consultas_en_bucle(self):
        self.crear(2)
        llamadas = []
        c = Consumidor(self.inbox, self.estado, "http://n8n.test")
        def webhook(url, payload):
            llamadas.append(payload["id"])
            if len(llamadas) == 2:
                c.detener()
            return respuesta_valida(payload["id"])
        c.llamar_webhook = webhook
        with mock.patch.object(c.detener_evento, "wait", return_value=False) as espera:
            c.iniciar()
        self.assertEqual(llamadas, ["consulta_001", "consulta_002"])
        self.assertEqual(espera.call_args_list[0].args, (15,))


if __name__ == "__main__":
    unittest.main()
