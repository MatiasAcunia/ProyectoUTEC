"""Procesamiento de consultas recibidas desde el directorio inbox."""

import sys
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


class ErrorProcesamiento(Exception):
    """Error que impide iniciar el procesamiento."""


def validar_respuesta_minima(respuesta: dict, identificador: str) -> None:
    if respuesta.get("id") != identificador:
        raise ValueError("La respuesta del Webhook no conserva el identificador de la consulta.")
    if respuesta.get("status") not in ESTADOS_FINALIZADOS:
        raise ValueError("La respuesta del Webhook no contiene un estado funcional válido.")


def procesar_inbox(
    pregunta: str,
    webhook_url: str,
    id_consulta: str,
    archivo_estado: Path,
    llamar_webhook: Callable[[str, dict[str, str]], dict] = call_n8n,
) -> dict:

    estado = cargar_estado(archivo_estado)

    try:
        respuesta = llamar_webhook(
            webhook_url,
            {"id": id_consulta, "question": pregunta},
        )

        validar_respuesta_minima(respuesta, id_consulta)

    except (OSError, UnicodeError, WebhookError, ValueError) as exc:

        estado[id_consulta] = {
            "id": id_consulta,
            "status": "error",
            "reason": str(exc),
            "intentos": estado.get(id_consulta, {}).get("intentos", 0) + 1,
        }

        guardar_estado(archivo_estado, estado)
        print(f"{id_consulta}: error: {exc}", file=sys.stderr)

        return estado[id_consulta]

    estado[id_consulta] = respuesta
    guardar_estado(archivo_estado, estado)

    print(f"{id_consulta}: {respuesta['status']}.")

    return respuesta
