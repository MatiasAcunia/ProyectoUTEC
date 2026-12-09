import tempfile
import unittest
from pathlib import Path

from http_client import WebhookError
from processor import procesar_inbox
from persistencia import ErrorEstado, cargar_estado, guardar_estado
from consumidor import Consumidor
from unittest.mock import patch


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
            (inbox / "consulta_nueva.txt").write_text("Consulta nueva sobre los cursos", encoding="utf-8")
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

            consumidor = Consumidor(inbox, ruta_estado, "http://n8n.test")

            with patch("consumidor.procesar_inbox", side_effect=lambda *args:
                    procesar_inbox(*args, llamar_webhook=webhook)):

                consumidor.consultar_canal()
                consumidor.procesar_siguiente()
                consumidor.procesar_siguiente()

            estado = cargar_estado(ruta_estado)
            self.assertEqual(llamadas, ["consulta_error", "consulta_nueva"])
            self.assertEqual(estado["consulta_finalizada"]["answer"], "Ya estaba resuelta")
            self.assertEqual(estado["consulta_error"]["status"], "resolved")
            self.assertEqual(estado["resultado_anterior"]["status"], "needs_review")
            self.assertEqual(estado["consulta_nueva"]["status"], "resolved")

    def test_webhook_error_is_saved_and_retried_on_next_run(self):
        with tempfile.TemporaryDirectory() as directorio:
            raiz = Path(directorio)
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

            procesar_inbox(
                "Pregunta",
                "http://n8n.test",
                "consulta_001",
                ruta_estado,
                webhook
            )

            self.assertEqual(
                cargar_estado(ruta_estado)["consulta_001"]["status"],
                "error"
            )

            procesar_inbox(
                "Pregunta",
                "http://n8n.test",
                "consulta_001",
                ruta_estado,
                webhook
            )

            self.assertEqual(intentos, 2)
            self.assertEqual(
                cargar_estado(ruta_estado)["consulta_001"]["status"],
                "needs_review"
            )

  
if __name__ == "__main__":
    unittest.main()
