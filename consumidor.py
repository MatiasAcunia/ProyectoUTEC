"""Consumidor de consultas: polling, cola limitada y ejecución secuencial."""

from enum import Enum, auto
import logging
from pathlib import Path
import threading
from typing import Callable

from persistencia import cargar_estado, guardar_estado
from processor import (
    ErrorProcesamiento, ESTADOS_FINALIZADOS, Limites, _Bloqueo,
    cantidad_intentos, procesar_inbox, validar_consulta,
)

log = logging.getLogger("utec")


class EstadoConsumidor(Enum):
    CORRIENDO = auto()
    PAUSADO = auto()
    PARADO = auto()


class Consumidor:
    def __init__(
        self,
        directorio_entrada: Path,
        archivo_estado: Path,
        webhook_url: str,
        limites: Limites = Limites(),
        detener: threading.Event | None = None,
        reintentar_errores: bool = False,
        llamar_webhook: Callable[[str, dict[str, str]], dict] | None = None,
    ):
        self.consultas_pendientes: dict[str, str] = {}
        self.consulta_activa: str | None = None
        self.estado = EstadoConsumidor.PARADO
        self.directorio_entrada = directorio_entrada
        self.archivo_estado = archivo_estado
        self.webhook_url = webhook_url
        self.limites = limites
        self.detener_evento = detener if detener is not None else threading.Event()
        self._evento_propio = detener is None
        self.reintentar_errores = reintentar_errores
        self.llamar_webhook = llamar_webhook
        self._reintentos_manuales: set[str] = set()
        self._reintentos_autorizados: set[str] | None = None
        self._diferidas: set[str] = set()
        self._ejecutando = False

    @property
    def INTERVALO_POLLING(self):
        return self.limites.intervalo_polling

    @property
    def MAX_CONSULTAS(self):
        return self.limites.max_pendientes

    @property
    def MAX_REINTENTOS(self):
        return self.limites.max_intentos - 1

    def iniciar(self):
        # Inicia el ciclo, manteniendo un único dueño del archivo de estado.
        if self._ejecutando or self.estado != EstadoConsumidor.PARADO:
            return
        if self._evento_propio:
            self.detener_evento.clear()
        if self.detener_evento.is_set():
            return
        self._reintentos_manuales.clear()
        self._reintentos_autorizados = None
        self._diferidas.clear()
        self.consultas_pendientes.clear()
        self.estado = EstadoConsumidor.CORRIENDO
        self._ejecutando = True
        try:
            with _Bloqueo(self.archivo_estado):
                self.ejecutar()
        finally:
            self.estado = EstadoConsumidor.PARADO
            self._ejecutando = False

    def pausar(self):
        # No adquiere nuevas consultas; la consulta activa puede terminar.
        if self.estado == EstadoConsumidor.CORRIENDO:
            self.estado = EstadoConsumidor.PAUSADO

    def reanudar(self):
        if self.estado == EstadoConsumidor.PAUSADO:
            self.estado = EstadoConsumidor.CORRIENDO

    def detener(self):
        # Detiene el ciclo también cuando está pausado.
        self.estado = EstadoConsumidor.PARADO
        self.detener_evento.set()

    def ejecutar(self):
        # Un único ciclo central, una llamada al webhook por iteración.
        while self.estado != EstadoConsumidor.PARADO and not self.detener_evento.is_set():
            if self.estado == EstadoConsumidor.CORRIENDO:
                self.consultar_canal()
                if self.estado == EstadoConsumidor.CORRIENDO and not self.detener_evento.is_set():
                    self.procesar_siguiente()
            self.detener_evento.wait(self.INTERVALO_POLLING)
        log.warning("Cierre solicitado: no se inician más consultas.")

    def _registrar_error(self, estado, identificador, motivo, recuperable, intentos):
        estado[identificador] = {
            "id": identificador, "status": "error", "reason": str(motivo),
            "recoverable": recuperable, "attempts": intentos,
        }
        guardar_estado(self.archivo_estado, estado)
        log.error("id=%s final=error recuperable=%s motivo=%s",
                  identificador, recuperable, motivo)

    def consultar_canal(self):
        # Incorpora consultas válidas hasta el límite. El excedente queda en inbox.
        if not self.directorio_entrada.is_dir():
            raise ErrorProcesamiento(f"No existe el directorio: {self.directorio_entrada}")
        estado = cargar_estado(self.archivo_estado)
        if self._reintentos_autorizados is None:
            # Solo rehabilita errores que ya existían al comenzar la ejecución.
            self._reintentos_autorizados = {
                identificador for identificador, registro in estado.items()
                if self.reintentar_errores and registro.get("status") not in ESTADOS_FINALIZADOS
                and (cantidad_intentos(registro) >= self.limites.max_intentos
                     or registro.get("status") == "invalid"
                     or (registro.get("status") == "error" and registro.get("recoverable") is False))
            }
        diferidas = 0
        for archivo in sorted(self.directorio_entrada.glob("*.txt")):
            if self.detener_evento.is_set() or self.estado == EstadoConsumidor.PAUSADO:
                break
            identificador = archivo.stem
            if identificador in self.consultas_pendientes or identificador == self.consulta_activa:
                continue
            previo = estado.get(identificador, {})
            status = previo.get("status")
            if status in ESTADOS_FINALIZADOS:
                continue
            intentos = cantidad_intentos(previo)
            agotada = intentos >= self.limites.max_intentos
            no_recuperable = status == "invalid" or (status == "error" and previo.get("recoverable") is False)
            manual = (agotada or no_recuperable) and identificador in self._reintentos_autorizados and identificador not in self._reintentos_manuales
            if (agotada or no_recuperable) and not manual:
                if agotada and status == "processing":
                    self._registrar_error(estado, identificador, "Se alcanzó el máximo de intentos tras una interrupción.", False, intentos)
                continue
            if not self.tiene_capacidad():
                diferidas += 1
                if identificador not in self._diferidas:
                    log.warning("id=%s DIFERIDA: buffer lleno; permanece en inbox.", identificador)
                    self._diferidas.add(identificador)
                continue
            if manual:
                self._reintentos_manuales.add(identificador)
                intentos = 0
            try:
                # Lee como máximo un carácter por encima del límite.
                with archivo.open(encoding="utf-8") as entrada:
                    pregunta = entrada.read(self.limites.max_caracteres + 1)
                validar_consulta(pregunta, self.limites)
            except (UnicodeError, ValueError) as exc:
                self._registrar_error(estado, identificador, exc, False, intentos)
                continue
            except OSError as exc:
                intentos += 1
                self._registrar_error(estado, identificador, exc,
                                      intentos < self.limites.max_intentos, intentos)
                continue
            if manual:
                estado[identificador] = {"id": identificador, "status": "error",
                                         "reason": "Reintento manual solicitado.",
                                         "recoverable": True, "attempts": 0}
                guardar_estado(self.archivo_estado, estado)
            self.registrar_consulta(identificador, pregunta)
            self._diferidas.discard(identificador)
        return diferidas

    def procesar_siguiente(self):
        # Extrae una consulta y reencola únicamente errores recuperables.
        if not self.consultas_pendientes or self.detener_evento.is_set() or self.estado == EstadoConsumidor.PAUSADO:
            return None
        identificador = next(iter(self.consultas_pendientes))
        pregunta = self.consultas_pendientes.pop(identificador)
        self.consulta_activa = identificador
        try:
            respuesta = procesar_inbox(
                pregunta, self.webhook_url, identificador, self.archivo_estado,
                self.llamar_webhook, limites=self.limites, detener=self.detener_evento,
            )
            if respuesta.get("status") == "error" and respuesta.get("recoverable"):
                self.reencolar_consulta(identificador, pregunta)
            return respuesta
        finally:
            self.finalizar_consulta()

    def tiene_capacidad(self) -> bool:
        return len(self.consultas_pendientes) < self.MAX_CONSULTAS

    def registrar_consulta(self, identificador: str, pregunta: str):
        if self.tiene_capacidad() and identificador not in self.consultas_pendientes and identificador != self.consulta_activa:
            self.consultas_pendientes[identificador] = pregunta

    def finalizar_consulta(self):
        self.consulta_activa = None

    def reencolar_consulta(self, identificador: str, pregunta: str):
        if identificador in self.consultas_pendientes or self.tiene_capacidad():
            self.consultas_pendientes.pop(identificador, None)
            self.consultas_pendientes[identificador] = pregunta
