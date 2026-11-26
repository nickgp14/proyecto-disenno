from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional
from src.domain.entities.reserva import Reserva
from src.domain.value_objects.franja_horaria import FranjaHoraria


class ReservaRepository(ABC):
    """Puerto para la persistencia y consulta de reservas de máquinas."""

    @abstractmethod
    def guardar(self, reserva: Reserva) -> None:
        """Persiste o actualiza una reserva."""
        pass

    @abstractmethod
    def obtener_por_id(self, reserva_id: str) -> Optional[Reserva]:
        """Obtiene una reserva por su ID."""
        pass

    @abstractmethod
    def obtener_reservas_activas_por_estudiante(self, estudiante_id: str) -> List[Reserva]:
        """
        Recupera las reservas que están en estado ACTIVA para un estudiante.
        Regla: No puede tener más de una reserva activa a la vez.
        """
        pass

    @abstractmethod
    def obtener_reservas_estudiante_en_semana(
        self, estudiante_id: str, fecha_referencia: datetime
    ) -> List[Reserva]:
        """
        Recupera las reservas que no han sido canceladas ni liberadas por no-show
        (es decir, tiempo reservado y computado) de un estudiante en la misma semana calendario.
        Regla: No acumular más de 6 horas en la misma semana.
        """
        pass

    @abstractmethod
    def obtener_reservas_activas_por_maquina_en_franja(
        self, maquina_id: str, franja: FranjaHoraria
    ) -> List[Reserva]:
        """
        Recupera reservas activas sobre una máquina específica que colisionen en horario con la franja dada.
        """
        pass

    @abstractmethod
    def obtener_todas_activas(self) -> List[Reserva]:
        """Obtiene todas las reservas activas del sistema (útil para el barrido de no-show con el Clock)."""
        pass
