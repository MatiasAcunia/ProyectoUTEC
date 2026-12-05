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
    validar_idioma,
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
    directorio_entrada: Path,
    archivo_estado: Path,
    webhook_url: str,
    llamar_webhook: Callable[[str, dict[str, str]], dict] = call_n8n,
) -> None:
    if not directorio_entrada.is_dir():
        raise ErrorProcesamiento(f"No existe el directorio de consultas: {directorio_entrada}")

    estado = cargar_estado(archivo_estado)
    consultas = sorted(directorio_entrada.glob("*.txt"))
    if not consultas:
        print(f"No se encontraron archivos .txt en {directorio_entrada}.")
        return

    for archivo_consulta in consultas:
        identificador = archivo_consulta.stem
        registro_previo = estado.get(identificador, {})
        if registro_previo.get("status") in ESTADOS_FINALIZADOS:
            print(f"{identificador}: ya procesada; se omite.")
            continue

        try:
            pregunta = archivo_consulta.read_text(encoding="utf-8")
            if not validar_tipo(pregunta):
                raise ValueError("Tipo de consulta inválido.")

            if not no_vacio(pregunta):
                raise ValueError("Consulta vacía.")

            if not validar_tamanio(pregunta):
                raise ValueError("Consulta demasiado corta.")

            if not validar_idioma(pregunta):
                raise ValueError("Idioma inválido.")

            if not proporcion_vocales(pregunta):
                raise ValueError("Proporción de vocales inválida.")

            if caracteres_repetidos(pregunta):
                raise ValueError("Caracteres repetidos o secuencias inválidas.")

            if not ratio_alfanumerico(pregunta):
                raise ValueError("Proporción alfanumérica inválida.")
            
            respuesta = llamar_webhook(
                webhook_url,
                {"id": identificador, "question": pregunta},
            )
            validar_respuesta_minima(respuesta, identificador)
        except (OSError, UnicodeError, WebhookError, ValueError) as exc:
            estado[identificador] = {
                "id": identificador,
                "status": "error",
                "reason": str(exc),
            }
            guardar_estado(archivo_estado, estado)
            print(f"{identificador}: error: {exc}", file=sys.stderr)
            continue

        estado[identificador] = respuesta
        guardar_estado(archivo_estado, estado)
        print(f"{identificador}: {respuesta['status']}.")
