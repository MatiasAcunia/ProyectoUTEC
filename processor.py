"""Procesamiento individual, validación del contrato y persistencia de consultas."""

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

    max_pendientes: int = 20  # capacidad de la cola interna
    max_caracteres: int = 2000  # tamaño máximo de una consulta (limita memoria)
    timeout_http: int = 90  # segundos de espera por respuesta de n8n
    max_intentos: int = 4  # un intento inicial y tres reintentos
    intervalo_polling: int = 15  # segundos de espera entre ciclos


def _texto_o_nulo(valor: object) -> bool:
    return valor is None or isinstance(valor, str)


def validar_respuesta_minima(respuesta: dict, identificador: str) -> None:
    if not isinstance(respuesta, dict):
        raise ErrorContrato("La respuesta del Webhook debe ser un objeto JSON.")
    faltantes = [clave for clave in CLAVES_CONTRATO if clave not in respuesta]
    if faltantes:
        raise ErrorContrato(f"La respuesta del Webhook no incluye: {', '.join(faltantes)}.")
    if respuesta["id"] != identificador:
        raise ErrorContrato("La respuesta del Webhook no conserva el identificador de la consulta.")
    if not isinstance(respuesta["status"], str) or respuesta["status"] not in ESTADOS_FINALIZADOS:
        raise ErrorContrato("La respuesta del Webhook no contiene un estado funcional válido.")
    if not (_texto_o_nulo(respuesta["category"]) and _texto_o_nulo(respuesta["answer"])
            and _texto_o_nulo(respuesta["reason"])):
        raise ErrorContrato("category, answer y reason deben ser texto o null.")
    if not isinstance(respuesta["sources"], list):
        raise ErrorContrato("sources debe ser una lista.")
    categorias = {"institucion", "cursos", "inscripciones", "horarios", "calendario",
                  "certificaciones", "fuera_de_alcance"}
    fuentes = {"institucion", "cursos", "inscripciones", "calendario", "certificaciones"}
    if respuesta["category"] not in categorias:
        raise ErrorContrato("Categoría inválida.")
    if any(not isinstance(fuente, str) or fuente not in fuentes for fuente in respuesta["sources"]):
        raise ErrorContrato("Fuente inválida.")
    if len(set(respuesta["sources"])) != len(respuesta["sources"]):
        raise ErrorContrato("Fuentes duplicadas.")
    if respuesta["status"] == "resolved":
        if respuesta["reason"] is not None or not respuesta["sources"]:
            raise ErrorContrato("resolved requiere reason null y al menos una fuente.")
    elif respuesta["answer"] is not None:
        raise ErrorContrato("needs_review requiere answer null.")
    campo = "answer" if respuesta["status"] == "resolved" else "reason"
    if not (respuesta[campo] or "").strip():
        raise ErrorContrato(f"Con status {respuesta['status']} el campo {campo} no puede estar vacío.")


def validar_consulta(pregunta: object, limites: Limites) -> None:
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


def cantidad_intentos(registro: dict) -> int:
    """Lee el contador actual y admite el nombre de campo de la versión anterior."""
    valor = registro.get("attempts", registro.get("intentos", 0))
    if isinstance(valor, bool) or not isinstance(valor, int) or valor < 0:
        from persistencia import ErrorEstado
        raise ErrorEstado("Contador de intentos inválido en el estado persistente.")
    return valor


def procesar_inbox(
    pregunta: str,
    webhook_url: str,
    id_consulta: str,
    archivo_estado: Path,
    llamar_webhook: Callable[[str, dict[str, str]], dict] | None = None,
    *,
    limites: Limites = Limites(),
    detener: threading.Event | None = None,
) -> dict:
    """Ejecuta una sola consulta. El consumidor mantiene el bloqueo y orden de la cola."""
    estado = cargar_estado(archivo_estado)
    previo = estado.get(id_consulta, {})
    inicial = previo.get("status", "pending")
    if inicial in ESTADOS_FINALIZADOS:
        return previo
    intentos = cantidad_intentos(previo) + 1
    if inicial == "processing":
        log.warning("id=%s quedó en processing; se reintenta.", id_consulta)
    inicio = time.monotonic()
    estado[id_consulta] = {"id": id_consulta, "status": "processing", "attempts": intentos}
    guardar_estado(archivo_estado, estado)

    motivo = None
    recuperable = True
    try:
        payload = {"id": id_consulta, "question": pregunta}
        if llamar_webhook is None:
            respuesta = call_n8n(webhook_url, payload, timeout=limites.timeout_http)
        else:
            respuesta = llamar_webhook(webhook_url, payload)
        validar_respuesta_minima(respuesta, id_consulta)
    except (OSError, UnicodeError, WebhookError, ErrorContrato, ValueError) as exc:
        motivo = str(exc) or type(exc).__name__
    except KeyboardInterrupt:
        motivo = "Interrumpida por el usuario antes de recibir respuesta."
        if detener is not None:
            detener.set()
    if motivo is not None:
        if intentos >= limites.max_intentos:
            recuperable = False
            motivo += f" (se alcanzó el máximo de {limites.max_intentos} intentos)"
        respuesta = {"id": id_consulta, "status": "error", "reason": motivo,
                     "recoverable": recuperable, "attempts": intentos}
    estado[id_consulta] = respuesta
    guardar_estado(archivo_estado, estado)
    duracion = time.monotonic() - inicio
    if motivo is None:
        log.info("id=%s inicial=%s final=%s duracion=%.2fs",
                 id_consulta, inicial, respuesta["status"], duracion)
    else:
        log.error("id=%s inicial=%s final=error duracion=%.2fs recuperable=%s motivo=%s",
                  id_consulta, inicial, duracion, recuperable, motivo)
    return respuesta
