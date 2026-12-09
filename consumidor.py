from enum import Enum, auto
from pathlib import Path
from collections import deque
import time
from processor import procesar_inbox, ErrorProcesamiento, ESTADOS_FINALIZADOS
import sys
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


class EstadoConsumidor(Enum):
    CORRIENDO = auto()
    PAUSADO = auto()
    PARADO = auto()
    


class Consumidor:

    INTERVALO_POLLING = 15
    MAX_CONSULTAS = 20

    def __init__(
        self,
        directorio_entrada: Path,
        archivo_estado: Path,
        webhook_url: str
    ):
        self.consultas_pendientes: dict[str, str] = {}
        self.consulta_activa: str | None = None
        self.estado = EstadoConsumidor.PARADO

        self.directorio_entrada = directorio_entrada
        self.archivo_estado = archivo_estado
        self.webhook_url = webhook_url
        self.MAX_REINTENTOS = 3

    def iniciar(self):
        # Inicia el ciclo de polling.
        if self.estado == EstadoConsumidor.PARADO:
            self.estado = EstadoConsumidor.CORRIENDO
            self.ejecutar()

    def pausar(self):
        # Suspende el procesamiento de nuevas consultas.
        # Permite finalizar la consulta activa.
        if self.estado == EstadoConsumidor.CORRIENDO:
            self.estado = EstadoConsumidor.PAUSADO

    def reanudar(self):
        # Reanuda el ciclo de polling.
        if self.estado == EstadoConsumidor.PAUSADO:
            self.estado = EstadoConsumidor.CORRIENDO

    def detener(self):
        # Finaliza la consulta activa y detiene el ciclo.
        if self.estado == EstadoConsumidor.CORRIENDO:
            self.estado = EstadoConsumidor.PARADO


    def ejecutar(self):
        # Maneja el ciclo de procesamiento
        while self.estado != EstadoConsumidor.PARADO:

            if self.estado == EstadoConsumidor.CORRIENDO:
                self.consultar_canal()
                self.procesar_siguiente()

            time.sleep(self.INTERVALO_POLLING)

    def consultar_canal(self):
        # Busca consultas y llena la cola hasta su capacidad máxima.

        if not self.directorio_entrada.is_dir():
            raise ErrorProcesamiento(
                f"No existe el directorio: {self.directorio_entrada}"
            )

        estado = cargar_estado(self.archivo_estado)
        consultas = sorted(self.directorio_entrada.glob("*.txt"))

        for archivo_consulta in consultas:

            if not self.tiene_capacidad():
                break

            identificador = archivo_consulta.stem

            if identificador in self.consultas_pendientes:
                continue

            if identificador == self.consulta_activa:
                continue

            registro_previo = estado.get(identificador, {})
            if registro_previo.get("intentos", 0) >= 1 + self.MAX_REINTENTOS:
                continue

            if registro_previo.get("status") in ESTADOS_FINALIZADOS | {"invalid"}:
                continue

            try:
                pregunta = archivo_consulta.read_text(encoding="utf-8")

                if not validar_tipo(pregunta):
                    raise ValueError("Tipo de consulta inválido.")

                if not no_vacio(pregunta):
                    raise ValueError("Consulta vacía.")

                if not validar_tamanio(pregunta):
                    raise ValueError("Consulta demasiado corta.")

                if not proporcion_vocales(pregunta):
                    raise ValueError("Proporción de vocales inválida.")

                if caracteres_repetidos(pregunta):
                    raise ValueError("Caracteres repetidos.")

                if not ratio_alfanumerico(pregunta):
                    raise ValueError("Proporción alfanumérica inválida.")

            except OSError as exc:
                print(f"{identificador}: error de lectura: {exc}")
                continue

            except ValueError as exc:
                estado[identificador] = {
                    "id": identificador,
                    "status": "invalid",
                    "reason": str(exc),
                }

                guardar_estado(self.archivo_estado, estado)
                continue

            self.registrar_consulta(identificador, pregunta)


    def procesar_siguiente(self):
        # Procesa la primera consulta de la cola.

        if not self.consultas_pendientes:
            return

        identificador = next(iter(self.consultas_pendientes))
        pregunta = self.consultas_pendientes.pop(identificador)

        self.consulta_activa = identificador

        try:
            respuesta = procesar_inbox(
                pregunta,
                self.webhook_url,
                identificador,
                self.archivo_estado
            )

            if (respuesta.get("status") == "error" and respuesta.get("intentos", 0) < 1 + self.MAX_REINTENTOS):
                self.reencolar_consulta(identificador, pregunta)

            return respuesta

        finally:
            self.finalizar_consulta()         


    def tiene_capacidad(self) -> bool:
        # Comprueba si la cola admite más consultas.
        return len(self.consultas_pendientes) < self.MAX_CONSULTAS

    def registrar_consulta(self, identificador: str, pregunta: str):
        # Agrega una consulta evitando duplicados y sobrecarga.
        if (
            self.tiene_capacidad()
            and identificador not in self.consultas_pendientes
            and identificador != self.consulta_activa
        ):
            self.consultas_pendientes[identificador] = pregunta


    def finalizar_consulta(self):
        self.consulta_activa = None

    def reencolar_consulta(self, identificador: str, pregunta : str):
        # Coloca una consulta que admite reintentos
        # al final de la cola.
        if self.tiene_capacidad():
            self.consultas_pendientes.pop(identificador, None)
            self.consultas_pendientes[identificador] = pregunta