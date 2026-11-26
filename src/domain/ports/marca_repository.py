from abc import ABC, abstractmethod
from typing import List
from src.domain.entities.marca_asistencia import MarcaAsistencia


class MarcaRepository(ABC):
    """Puerto para la persistencia y consulta de marcas de asistencia efectivas."""

    @abstractmethod
    def guardar(self, marca: MarcaAsistencia) -> None:
        """Persiste una marca de entrada/salida registrada por el asistente."""
        pass

    @abstractmethod
    def obtener_por_asistente_en_periodo(
        self, asistente_id: str, mes: int, anio: int
    ) -> List[MarcaAsistencia]:
        """Obtiene las marcas de un asistente específico dentro de un mes y año determinado."""
        pass

    @abstractmethod
    def obtener_todas_en_periodo(self, mes: int, anio: int) -> List[MarcaAsistencia]:
        """Recupera todas las marcas de todos los asistentes en el mes y año a liquidar."""
        pass
