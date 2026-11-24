from abc import ABC, abstractmethod
from datetime import datetime


class Clock(ABC):
    """
    Puerto para el acceso a la fecha/hora.
    Permite desacoplar el dominio del reloj real del sistema operativo,
    haciendo que los casos de uso y las pruebas sean 100% deterministas.
    """

    @abstractmethod
    def now(self) -> datetime:
        pass
