"""Procesa consultas de inbox, llama a n8n y conserva sus resultados."""

import argparse
import json
import sys
from pathlib import Path

from persistencia import ErrorEstado
from processor import ErrorProcesamiento
from consumer import Consumidor


DIRECTORIO_PROYECTO = Path(__file__).resolve().parent


class ErrorConfiguracion(Exception):
    """Configuración local ausente o inválida."""


def cargar_configuracion(ruta: Path) -> dict[str, str]:
    archivo = Path(ruta)
    if not archivo.is_absolute():
        archivo = DIRECTORIO_PROYECTO / archivo
    if not archivo.is_file():
        raise ErrorConfiguracion(
            f"No se encontró {archivo}. Copie config.example.json a config.json."
        )

    try:
        configuracion = json.loads(archivo.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ErrorConfiguracion(f"No se pudo leer la configuración {archivo}: {exc}") from exc

    if not isinstance(configuracion, dict):
        raise ErrorConfiguracion("La configuración debe ser un objeto JSON.")

    valores: dict[str, str] = {}
    for clave in ("webhook_url", "inbox_dir", "state_file"):
        valor = configuracion.get(clave)
        if not isinstance(valor, str) or not valor.strip():
            raise ErrorConfiguracion(
                f"La configuración requiere un valor de texto no vacío para '{clave}'."
            )
        valores[clave] = valor
    return valores


def resolver_ruta(valor: str) -> Path:
    ruta = Path(valor)
    if not ruta.is_absolute():
        ruta = DIRECTORIO_PROYECTO / ruta
    return ruta


def main() -> int:
    parser = argparse.ArgumentParser(description="Procesa las consultas pendientes del inbox.")
    parser.add_argument(
        "--config",
        type=Path,
        default=DIRECTORIO_PROYECTO / "config.json",
        help="Ruta a la configuración local (por defecto: config.json).",
    )
    argumentos = parser.parse_args()

    try:
        configuracion = cargar_configuracion(argumentos.config)
        consumidor = Consumidor(
        resolver_ruta(configuracion["inbox_dir"]),
        resolver_ruta(configuracion["state_file"]),
        configuracion["webhook_url"],
        )

        consumidor.iniciar()
    except (ErrorConfiguracion, ErrorEstado, ErrorProcesamiento) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
