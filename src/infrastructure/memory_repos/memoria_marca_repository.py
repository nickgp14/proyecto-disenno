from typing import Dict, List
from src.domain.entities.marca_asistencia import MarcaAsistencia
from src.domain.ports.marca_repository import MarcaRepository


class MemoriaMarcaRepository(MarcaRepository):
    """Implementación en memoria (Test Double) para MarcaRepository."""

    def __init__(self) -> None:
        self._marcas: Dict[str, MarcaAsistencia] = {}

    def guardar(self, marca: MarcaAsistencia) -> None:
        self._marcas[marca.id] = marca

    def obtener_por_asistente_en_periodo(
        self, asistente_id: str, mes: int, anio: int
    ) -> List[MarcaAsistencia]:
        return [
            m for m in self._marcas.values()
            if m.asistente_id == asistente_id
            and m.entrada.month == mes
            and m.entrada.year == anio
        ]

    def obtener_todas_en_periodo(self, mes: int, anio: int) -> List[MarcaAsistencia]:
        return [
            m for m in self._marcas.values()
            if m.entrada.month == mes and m.entrada.year == anio
        ]

    def limpiar(self) -> None:
        self._marcas.clear()
