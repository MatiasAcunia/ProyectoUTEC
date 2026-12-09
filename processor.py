"""Procesamiento secuencial de las consultas del directorio inbox.

El inbox funciona como buffer de entrada (un .txt por consulta) y state.json como
registro persistente. Una consulta solo se procesa si no tiene un estado final.
Estados guardados: processing, resolved, needs_review, error.
"""

import logging
import os
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from http_client import WebhookError, call_n8n
from persistencia import cargar_estado, guardar_estado
from validador import (
    validar_tipo,
    no_vacio,
    validar_tamanio,
    proporcion_vocales,
    caracteres_repetidos,
    ratio_alfanumerico,
)


ESTADOS_FINALIZADOS = {"resolved", "needs_review"}
CLAVES_CONTRATO = ("id", "category", "status", "answer", "reason", "sources")

log = logging.getLogger("utec")


class ErrorProcesamiento(Exception):
    """Error que impide iniciar el procesamiento."""


class ErrorContrato(Exception):
    """La respuesta del Webhook no cumple el contrato esperado."""


@dataclass(frozen=True)
class Limites:
    """Parámetros de control de carga (configurables en config.json)."""

    max_pendientes: int = 50  # consultas admitidas por ejecución; el resto se rechaza
    max_caracteres: int = 2000  # tamaño máximo de una consulta (limita memoria)
    timeout_http: int = 90  # segundos de espera por respuesta de n8n
    max_intentos: int = 3  # tras este número de fallos recuperables deja de reintentarse solo


def _texto_o_nulo(valor: object) -> bool:
    return valor is None or isinstance(valor, str)


def validar_respuesta_minima(respuesta: dict, identificador: str) -> None:
    faltantes = [clave for clave in CLAVES_CONTRATO if clave not in respuesta]
    if faltantes:
        raise ErrorContrato(f"La respuesta del Webhook no incluye: {', '.join(faltantes)}.")
    if respuesta["id"] != identificador:
        raise ErrorContrato("La respuesta del Webhook no conserva el identificador de la consulta.")
    if respuesta["status"] not in ESTADOS_FINALIZADOS:
        raise ErrorContrato("La respuesta del Webhook no contiene un estado funcional válido.")
    if not (_texto_o_nulo(respuesta["category"]) and _texto_o_nulo(respuesta["answer"])
            and _texto_o_nulo(respuesta["reason"])):
        raise ErrorContrato("category, answer y reason deben ser texto o null.")
    if not isinstance(respuesta["sources"], list):
        raise ErrorContrato("sources debe ser una lista.")
    campo = "answer" if respuesta["status"] == "resolved" else "reason"
    if not (respuesta[campo] or "").strip():
        raise ErrorContrato(f"Con status {respuesta['status']} el campo {campo} no puede estar vacío.")


def _validar_consulta(pregunta: object, limites: Limites) -> None:
    """Errores de este tipo no son recuperables: reintentar no cambia el resultado."""
    if not validar_tipo(pregunta):
        raise ValueError("Tipo de consulta inválido.")
    if not no_vacio(pregunta):
        raise ValueError("Consulta vacía.")
    if not validar_tamanio(pregunta):
        raise ValueError("Consulta demasiado corta.")
    if len(pregunta) > limites.max_caracteres:
        raise ValueError(f"Consulta demasiado larga (máximo {limites.max_caracteres} caracteres).")
    if not proporcion_vocales(pregunta):
        raise ValueError("Proporción de vocales inválida.")
    if caracteres_repetidos(pregunta):
        raise ValueError("Caracteres repetidos o secuencias inválidas.")
    if not ratio_alfanumerico(pregunta):
        raise ValueError("Proporción alfanumérica inválida.")


class _Bloqueo:
    """Archivo de bloqueo para impedir dos procesos sobre el mismo state.json."""

    def __init__(self, archivo_estado: Path):
        self.ruta = Path(str(archivo_estado) + ".lock")

    def __enter__(self):
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        try:
            descriptor = os.open(self.ruta, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            raise ErrorProcesamiento(
                f"Otra ejecución está usando {self.ruta.name}. Si no hay otra en curso "
                f"(cierre brusco previo), elimine {self.ruta}."
            ) from None
        os.close(descriptor)
        return self

    def __exit__(self, *_):
        self.ruta.unlink(missing_ok=True)


def procesar_inbox(
    directorio_entrada: Path,
    archivo_estado: Path,
    webhook_url: str,
    llamar_webhook: Callable[[str, dict[str, str]], dict] | None = None,
    limites: Limites = Limites(),
    detener: threading.Event | None = None,
    reintentar_errores: bool = False,
) -> dict[str, int]:
    """Procesa de a una las consultas pendientes y devuelve un resumen de la ejecución.

    `detener` permite un cierre controlado: la consulta en curso termina y las
    restantes quedan intactas. `reintentar_errores` vuelve a intentar también los
    errores no recuperables.
    """
    if not directorio_entrada.is_dir():
        raise ErrorProcesamiento(f"No existe el directorio de consultas: {directorio_entrada}")
    detener = detener or threading.Event()
    if llamar_webhook is None:
        def llamar_webhook(url: str, payload: dict) -> dict:
            return call_n8n(url, payload, timeout=limites.timeout_http)

    resumen = {"procesadas": 0, "errores": 0, "rechazadas": 0, "pendientes": 0}
    with _Bloqueo(archivo_estado):
        estado = cargar_estado(archivo_estado)
        pendientes = _seleccionar_pendientes(directorio_entrada, estado, reintentar_errores)
        if not pendientes:
            log.info("No hay consultas pendientes en %s.", directorio_entrada)
            return resumen

        admitidas = pendientes[: limites.max_pendientes]
        rechazadas = pendientes[limites.max_pendientes:]
        for archivo in rechazadas:
            log.warning(
                "id=%s RECHAZADA: buffer lleno (máximo %d por ejecución). Permanece en el "
                "inbox y se procesará en una ejecución posterior.",
                archivo.stem, limites.max_pendientes,
            )
        resumen["rechazadas"] = len(rechazadas)

        for posicion, archivo in enumerate(admitidas):
            if detener.is_set():
                log.warning("Cierre solicitado: no se inician más consultas.")
                break
            restantes = len(pendientes) - posicion - 1
            if _procesar_una(archivo, estado, archivo_estado, webhook_url,
                             llamar_webhook, limites, restantes, detener):
                resumen["procesadas"] += 1
            else:
                resumen["errores"] += 1
        resumen["pendientes"] = len(
            _seleccionar_pendientes(directorio_entrada, estado, reintentar_errores)
        )
    log.info("Resumen: %s", resumen)
    return resumen


def _seleccionar_pendientes(directorio: Path, estado: dict, reintentar_errores: bool) -> list[Path]:
    """Orden de llegada = orden por nombre de archivo (consulta_001, consulta_002...)."""
    pendientes = []
    for archivo in sorted(directorio.glob("*.txt")):
        registro = estado.get(archivo.stem, {})
        if registro.get("status") in ESTADOS_FINALIZADOS:
            continue
        if (registro.get("status") == "error" and registro.get("recoverable") is False
                and not reintentar_errores):
            continue
        pendientes.append(archivo)
    return pendientes


def _procesar_una(archivo, estado, archivo_estado, webhook_url, llamar_webhook,
                  limites, restantes, detener) -> bool:
    """Procesa una consulta y persiste cada transición. Devuelve True si terminó bien."""
    identificador = archivo.stem
    registro_previo = estado.get(identificador, {})
    estado_inicial = registro_previo.get("status", "pending")
    if estado_inicial == "processing":
        log.warning("id=%s quedó en 'processing' (ejecución interrumpida); se reintenta.", identificador)
    intentos = int(registro_previo.get("attempts", 0)) + 1
    inicio = time.monotonic()

    # Si el programa se interrumpe desde aquí, el estado 'processing' se recupera al reiniciar.
    estado[identificador] = {"id": identificador, "status": "processing", "attempts": intentos}
    guardar_estado(archivo_estado, estado)

    resultado = None
    motivo = None
    recuperable = True
    try:
        pregunta = archivo.read_text(encoding="utf-8")
        _validar_consulta(pregunta, limites)
        resultado = llamar_webhook(webhook_url, {"id": identificador, "question": pregunta})
        validar_respuesta_minima(resultado, identificador)
    except (UnicodeError, ValueError) as exc:
        motivo, recuperable = str(exc), False
    except (OSError, WebhookError, ErrorContrato) as exc:
        motivo = str(exc)
    except KeyboardInterrupt:
        motivo = "Interrumpida por el usuario antes de recibir respuesta."
        detener.set()

    if motivo is None:
        estado[identificador] = resultado
        final = resultado["status"]
    else:
        if recuperable and intentos >= limites.max_intentos:
            recuperable = False
            motivo += f" (se alcanzó el máximo de {limites.max_intentos} intentos)"
        estado[identificador] = {
            "id": identificador, "status": "error", "reason": motivo,
            "recoverable": recuperable, "attempts": intentos,
        }
        final = "error"
    guardar_estado(archivo_estado, estado)

    duracion = time.monotonic() - inicio
    if motivo is None:
        log.info("id=%s inicial=%s final=%s ok duracion=%.2fs pendientes=%d",
                 identificador, estado_inicial, final, duracion, restantes)
    else:
        log.error("id=%s inicial=%s final=error duracion=%.2fs pendientes=%d recuperable=%s motivo=%s",
                  identificador, estado_inicial, duracion, restantes, recuperable, motivo)
    return motivo is None
