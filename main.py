"""Procesa consultas de inbox, llama a n8n y conserva sus resultados."""

import argparse
import json
import logging
import signal
import sys
import threading
from pathlib import Path

from persistencia import ErrorEstado
from processor import ErrorProcesamiento, Limites
from consumidor import Consumidor


DIRECTORIO_PROYECTO = Path(__file__).resolve().parent


class ErrorConfiguracion(Exception):
    """Configuración local ausente o inválida."""


def cargar_configuracion(ruta: Path) -> dict[str, object]:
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

    valores: dict[str, object] = {}
    for clave in ("webhook_url", "inbox_dir", "state_file"):
        valor = configuracion.get(clave)
        if not isinstance(valor, str) or not valor.strip():
            raise ErrorConfiguracion(
                f"La configuración requiere un valor de texto no vacío para '{clave}'."
            )
        valores[clave] = valor

    valores["log_file"] = configuracion.get("log_file", "logs/procesamiento.log")
    if not isinstance(valores["log_file"], str) or not valores["log_file"].strip():
        raise ErrorConfiguracion("'log_file' debe ser un texto no vacío.")

    # Parámetros opcionales de control de carga; si faltan se usan los valores de Limites.
    for clave in ("max_pendientes", "max_caracteres", "timeout_http", "max_intentos", "intervalo_polling"):
        if clave in configuracion:
            valor = configuracion[clave]
            if isinstance(valor, bool) or not isinstance(valor, int) or valor < 1:
                raise ErrorConfiguracion(f"'{clave}' debe ser un entero positivo.")
            valores[clave] = valor
    return valores


def configurar_logging(ruta_log: Path) -> None:
    """Registra en consola y en archivo (sin el texto de las consultas)."""
    formato = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    log = logging.getLogger("utec")
    log.setLevel(logging.INFO)
    log.handlers.clear()
    consola = logging.StreamHandler()
    consola.setFormatter(formato)
    log.addHandler(consola)
    try:
        ruta_log.parent.mkdir(parents=True, exist_ok=True)
        archivo = logging.FileHandler(ruta_log, encoding="utf-8")
        archivo.setFormatter(formato)
        log.addHandler(archivo)
    except OSError as exc:
        log.warning("No se pudo abrir el archivo de log %s: %s", ruta_log, exc)


def instalar_cierre_controlado(detener: threading.Event) -> None:
    """Ctrl+C/SIGTERM: termina la consulta en curso y no inicia otras. Una segunda señal aborta."""
    def manejador(numero, _marco):
        if detener.is_set():
            signal.signal(numero, signal.SIG_DFL)
            raise KeyboardInterrupt
        detener.set()
        logging.getLogger("utec").warning(
            "Cierre controlado solicitado: se termina la consulta en curso. "
            "Presione Ctrl+C otra vez para abortar."
        )

    for nombre in ("SIGINT", "SIGTERM", "SIGBREAK"):
        if hasattr(signal, nombre):
            signal.signal(getattr(signal, nombre), manejador)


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
    parser.add_argument(
        "--reintentar-errores",
        action="store_true",
        help="Rehabilita una vez por ejecución las consultas agotadas o no recuperables.",
    )
    argumentos = parser.parse_args()

    try:
        configuracion = cargar_configuracion(argumentos.config)
        configurar_logging(resolver_ruta(configuracion["log_file"]))
        detener = threading.Event()
        instalar_cierre_controlado(detener)
        limites = Limites(**{
            clave: configuracion[clave]
            for clave in ("max_pendientes", "max_caracteres", "timeout_http", "max_intentos", "intervalo_polling")
            if clave in configuracion
        })
        consumidor = Consumidor(
            resolver_ruta(configuracion["inbox_dir"]),
            resolver_ruta(configuracion["state_file"]),
            configuracion["webhook_url"],
            limites=limites,
            detener=detener,
            reintentar_errores=argumentos.reintentar_errores,
        )
        consumidor.iniciar()
    except (ErrorConfiguracion, ErrorEstado, ErrorProcesamiento) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Ejecución abortada. Las consultas en curso se recuperan al reiniciar.", file=sys.stderr)
        return 130
    return 2 if detener.is_set() else 0


if __name__ == "__main__":
    raise SystemExit(main())
