from datetime import datetime
from src.domain.ports.clock import Clock


class SystemClock(Clock):
    """Implementación real del reloj basada en el sistema operativo."""

    def now(self) -> datetime:
        return datetime.now()
