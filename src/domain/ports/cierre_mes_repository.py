from abc import ABC, abstractmethod
from typing import Optional
from src.domain.entities.cierre_mes import CierreMes


class CierreMesRepository(ABC):
    """Puerto para la persistencia y consulta de los cierres mensuales."""

    @abstractmethod
    def guardar(self, cierre: CierreMes) -> None:
        """Persiste un cierre mensual inmutable."""
        pass

    @abstractmethod
    def obtener_por_periodo(self, mes: int, anio: int) -> Optional[CierreMes]:
        """Obtiene el cierre de un mes/año si ya existe."""
        pass

    @abstractmethod
    def existe_cierre_en_periodo(self, mes: int, anio: int) -> bool:
        """Determina si un mes ya fue cerrado previamente (regla de inmutabilidad)."""
        pass
