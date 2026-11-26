from datetime import datetime
from typing import Dict, List, Optional
from src.domain.entities.reserva import Reserva
from src.domain.ports.reserva_repository import ReservaRepository
from src.domain.value_objects.estado_reserva import EstadoReserva
from src.domain.value_objects.franja_horaria import FranjaHoraria


class MemoriaReservaRepository(ReservaRepository):
    """Implementación en memoria (Test Double) para ReservaRepository."""

    def __init__(self) -> None:
        self._reservas: Dict[str, Reserva] = {}

    def guardar(self, reserva: Reserva) -> None:
        self._reservas[reserva.id] = reserva

    def obtener_por_id(self, reserva_id: str) -> Optional[Reserva]:
        return self._reservas.get(reserva_id)

    def obtener_reservas_activas_por_estudiante(self, estudiante_id: str) -> List[Reserva]:
        return [
            r for r in self._reservas.values()
            if r.estudiante_id == estudiante_id and r.esta_activa()
        ]

    def obtener_reservas_estudiante_en_semana(
        self, estudiante_id: str, fecha_referencia: datetime
    ) -> List[Reserva]:
        ref_year, ref_week, _ = fecha_referencia.isocalendar()
        reservas_semana = []
        for r in self._reservas.values():
            if r.estudiante_id == estudiante_id:
                # Solo acumulan tiempo reservas válidas (activas o completadas)
                # Las canceladas o liberadas por no-show no consumen el tope semanal del estudiante
                if r.estado in (EstadoReserva.ACTIVA, EstadoReserva.COMPLETADA):
                    r_year, r_week, _ = r.franja.inicio.isocalendar()
                    if r_year == ref_year and r_week == ref_week:
                        reservas_semana.append(r)
        return reservas_semana

    def obtener_reservas_activas_por_maquina_en_franja(
        self, maquina_id: str, franja: FranjaHoraria
    ) -> List[Reserva]:
        return [
            r for r in self._reservas.values()
            if r.maquina_id == maquina_id and r.esta_activa() and r.franja.se_traslapa_con(franja)
        ]

    def obtener_todas_activas(self) -> List[Reserva]:
        return [r for r in self._reservas.values() if r.esta_activa()]

    def limpiar(self) -> None:
        self._reservas.clear()
