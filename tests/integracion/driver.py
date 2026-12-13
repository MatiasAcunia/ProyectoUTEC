"""Ejecuta el Consumidor real del proyecto sobre un inbox/estado temporal y resume lo ocurrido.

Uso: python driver.py <proyecto> <sandbox> <webhook_url> [--max-seg N] [--intervalo N]
      [--max-intentos N] [--reintentar-errores] [--parar-tras-llamadas N]
"""
import argparse
import json
import logging
import sys
import threading
import time
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("proyecto")
ap.add_argument("sandbox")
ap.add_argument("webhook_url")
ap.add_argument("--max-seg", type=float, default=120)
ap.add_argument("--intervalo", type=int, default=1)
ap.add_argument("--max-intentos", type=int, default=4)
ap.add_argument("--reintentar-errores", action="store_true")
ap.add_argument("--parar-tras-llamadas", type=int, default=0)
a = ap.parse_args()

sys.path.insert(0, a.proyecto)
from consumidor import Consumidor  # noqa: E402
from http_client import call_n8n  # noqa: E402
from processor import Limites  # noqa: E402

sandbox = Path(a.sandbox)
inbox = sandbox / "inbox"
estado_path = sandbox / "data" / "state.json"
estado_path.parent.mkdir(parents=True, exist_ok=True)

log = logging.getLogger("utec")
log.setLevel(logging.INFO)
log.handlers.clear()
h = logging.FileHandler(sandbox / "procesamiento.log", encoding="utf-8")
h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
log.addHandler(h)

llamadas = []
detener = threading.Event()


def llamar(url, payload):
    llamadas.append(payload["id"])
    try:
        return call_n8n(url, payload, timeout=90)
    finally:
        if a.parar_tras_llamadas and len(llamadas) >= a.parar_tras_llamadas:
            detener.set()


limites = Limites(max_intentos=a.max_intentos, intervalo_polling=a.intervalo)
c = Consumidor(inbox, estado_path, a.webhook_url, limites=limites, detener=detener,
               reintentar_errores=a.reintentar_errores, llamar_webhook=llamar)


def vigilar():
    inicio = time.monotonic()
    ciclos_quietos = 0
    while not detener.is_set():
        time.sleep(0.5)
        if time.monotonic() - inicio > a.max_seg:
            detener.set()
            break
        if c.estado.name == "CORRIENDO" and not c.consultas_pendientes and c.consulta_activa is None:
            ciclos_quietos += 1
            if ciclos_quietos >= max(6, 4 * a.intervalo):
                detener.set()
        else:
            ciclos_quietos = 0


threading.Thread(target=vigilar, daemon=True).start()
inicio = time.monotonic()
error_inicio = None
try:
    c.iniciar()
except Exception as exc:  # se informa tal cual: es parte de lo que se prueba
    error_inicio = f"{type(exc).__name__}: {exc}"
detener.set()

estado = json.loads(estado_path.read_text(encoding="utf-8")) if estado_path.exists() and error_inicio is None else None
print(json.dumps({
    "duracion_s": round(time.monotonic() - inicio, 1),
    "llamadas_al_webhook": len(llamadas),
    "ids_llamados": llamadas,
    "error_al_iniciar": error_inicio,
    "estado": estado,
}, ensure_ascii=False, indent=1))
