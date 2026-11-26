from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional
from src.domain.entities.turno import Turno


class TurnoRepository(ABC):
    """Puerto para la persistencia y consulta de turnos de laboratorio."""

    @abstractmethod
    def guardar(self, turno: Turno) -> None:
        """Persiste un turno nuevo o actualizado."""
        pass

    @abstractmethod
    def obtener_por_id(self, turno_id: str) -> Optional[Turno]:
        """Obtiene un turno por su ID."""
        pass

    @abstractmethod
    def obtener_todos_por_asistente(self, asistente_id: str) -> List[Turno]:
        """
        Recupera todos los turnos que tiene asignados un asistente
        (en cualquier laboratorio o campus).
        """
        pass

    @abstractmethod
    def obtener_turnos_asistente_en_semana(
        self, asistente_id: str, fecha_referencia: datetime
    ) -> List[Turno]:
        """
        Recupera los turnos asignados a un asistente en la misma semana del calendario
        (de lunes a domingo según ISO 8601) de la fecha dada.
        """
        pass

    @abstractmethod
    def obtener_turnos_por_laboratorio(self, laboratorio_id: str) -> List[Turno]:
        """
        Recupera todos los turnos asignados para un laboratorio específico.
        Permite verificar si el laboratorio estará abierto (cubierto por un asistente)
        durante una franja horaria.
        """
        pass
