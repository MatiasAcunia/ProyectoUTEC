"""Persistencia del estado de las consultas en JSON."""

import json
import os
import tempfile
from pathlib import Path


class ErrorEstado(Exception):
    """Error al leer o escribir el archivo de estado."""


def _guardar_json_atomico(archivo: Path, contenido: str) -> None:
    temporal: Path | None = None
    try:
        archivo.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=archivo.parent,
            prefix=f".{archivo.name}.",
            suffix=".tmp",
            delete=False,
        ) as salida:
            temporal = Path(salida.name)
            salida.write(contenido)
        os.replace(temporal, archivo)
    except OSError as exc:
        raise ErrorEstado(f"No se pudo guardar el archivo JSON en {archivo}: {exc}") from exc
    finally:
        if temporal is not None and temporal.exists():
            temporal.unlink()


def cargar_estado(ruta: Path) -> dict[str, dict[str, object]]:
    """Carga el estado; un archivo ausente representa un estado inicial vacío."""
    archivo = Path(ruta)
    if not archivo.exists():
        return {}

    try:
        contenido = archivo.read_text(encoding="utf-8")
    except OSError as exc:
        raise ErrorEstado(f"No se pudo leer el estado en {archivo}: {exc}") from exc

    try:
        estado = json.loads(contenido)
    except json.JSONDecodeError as exc:
        raise ErrorEstado(f"El archivo de estado contiene JSON inválido: {archivo}") from exc

    if not isinstance(estado, dict):
        raise ErrorEstado(f"El archivo de estado debe contener un objeto JSON: {archivo}")
    if any(not isinstance(identificador, str) or not isinstance(registro, dict)
           for identificador, registro in estado.items()):
        raise ErrorEstado(
            f"El estado debe ser un objeto indexado por identificador con registros JSON: {archivo}"
        )

    return estado


def guardar_estado(ruta: Path, estado: dict[str, dict[str, object]]) -> None:
    """Guarda el estado reemplazando el archivo de forma atómica."""
    if not isinstance(estado, dict) or any(
        not isinstance(identificador, str) or not isinstance(registro, dict)
        for identificador, registro in estado.items()
    ):
        raise ErrorEstado("El estado debe ser un objeto indexado por identificador.")

    archivo = Path(ruta)
    contenido = json.dumps(estado, ensure_ascii=False, indent=2) + "\n"
    _guardar_json_atomico(archivo, contenido)


def aplanar_json(entrada: object) -> str:
    """Convierte una estructura JSON a una cadena compacta."""
    if isinstance(entrada, str):
        entrada = json.loads(entrada)
    return json.dumps(entrada, ensure_ascii=False, separators=(",", ":"))


def _ruta_registro(ruta: Path | None) -> Path:
    if ruta is None:
        return Path(__file__).resolve().parent / "registro.json"
    return Path(ruta)


def cargar_respuesta(respuesta: object, ruta: Path | None = None) -> dict[str, object]:
    """Guarda una respuesta usando el formato anterior de registro.json."""
    datos: dict[str, object] = {"respuesta": str(respuesta)}
    archivo = _ruta_registro(ruta)
    contenido = json.dumps(datos, ensure_ascii=False, indent=2) + "\n"
    _guardar_json_atomico(archivo, contenido)
    return datos


def obtener_respuestas(ruta: Path | None = None) -> dict[str, object] | list[object]:
    """Lee el registro anterior, aceptando el objeto de respuesta o su lista."""
    archivo = _ruta_registro(ruta)
    if not archivo.exists():
        return {}
    try:
        datos = json.loads(archivo.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ErrorEstado(f"No se pudo leer el registro JSON {archivo}: {exc}") from exc
    if not isinstance(datos, (dict, list)):
        raise ErrorEstado(f"El registro debe ser un objeto o una lista JSON: {archivo}")
    return datos


def mostrar_respuestas(ruta: Path | None = None) -> dict[str, object] | list[object]:
    """Muestra el registro anterior y devuelve sus datos."""
    datos = obtener_respuestas(ruta)
    print(json.dumps(datos, ensure_ascii=False, indent=2))
    return datos


def obtener_linea(numero_linea: int, ruta: Path | None = None) -> object:
    """Obtiene un elemento del registro anterior usando numeración desde uno."""
    datos = obtener_respuestas(ruta)
    elementos = list(datos.values()) if isinstance(datos, dict) else datos
    indice = numero_linea - 1
    if indice < 0 or indice >= len(elementos):
        raise IndexError(f"El registro solo tiene {len(elementos)} elementos.")
    return elementos[indice]


def mostrar_linea(numero_linea: int, ruta: Path | None = None) -> object:
    """Muestra y devuelve un elemento del registro anterior."""
    respuesta = obtener_linea(numero_linea, ruta)
    print(respuesta)
    return respuesta
