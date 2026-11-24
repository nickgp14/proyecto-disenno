from datetime import datetime, timedelta
from src.domain.ports.clock import Clock


class FakeClock(Clock):
    """
    Doble de prueba (Fake/Stub) para el reloj.
    Permite controlar exactamente la hora actual y simular el paso del tiempo.
    """

    def __init__(self, hora_actual: datetime) -> None:
        self._hora_actual: datetime = hora_actual

    def now(self) -> datetime:
        return self._hora_actual

    def establecer_hora(self, nueva_hora: datetime) -> None:
        self._hora_actual = nueva_hora

    def avanzar(self, delta: timedelta) -> None:
        self._hora_actual += delta
