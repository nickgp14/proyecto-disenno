from typing import Dict, Optional, Tuple
from src.domain.entities.cierre_mes import CierreMes
from src.domain.ports.cierre_mes_repository import CierreMesRepository


class MemoriaCierreMesRepository(CierreMesRepository):
    """Implementación en memoria (Test Double) para CierreMesRepository."""

    def __init__(self) -> None:
        # Clave: (mes, anio) -> CierreMes
        self._cierres: Dict[Tuple[int, int], CierreMes] = {}

    def guardar(self, cierre: CierreMes) -> None:
        self._cierres[(cierre.mes, cierre.anio)] = cierre

    def obtener_por_periodo(self, mes: int, anio: int) -> Optional[CierreMes]:
        return self._cierres.get((mes, anio))

    def existe_cierre_en_periodo(self, mes: int, anio: int) -> bool:
        return (mes, anio) in self._cierres

    def limpiar(self) -> None:
        self._cierres.clear()
