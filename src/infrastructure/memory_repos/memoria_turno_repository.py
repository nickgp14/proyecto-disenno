from datetime import datetime
from typing import Dict, List, Optional
from src.domain.entities.turno import Turno
from src.domain.ports.turno_repository import TurnoRepository


class MemoriaTurnoRepository(TurnoRepository):
    """Implementación en memoria (Test Double) para TurnoRepository."""

    def __init__(self) -> None:
        self._turnos: Dict[str, Turno] = {}

    def guardar(self, turno: Turno) -> None:
        self._turnos[turno.id] = turno

    def obtener_por_id(self, turno_id: str) -> Optional[Turno]:
        return self._turnos.get(turno_id)

    def obtener_todos_por_asistente(self, asistente_id: str) -> List[Turno]:
        return [t for t in self._turnos.values() if t.asistente_id == asistente_id]

    def obtener_turnos_asistente_en_semana(
        self, asistente_id: str, fecha_referencia: datetime
    ) -> List[Turno]:
        ref_year, ref_week, _ = fecha_referencia.isocalendar()
        turnos_semana = []
        for turno in self._turnos.values():
            if turno.asistente_id == asistente_id:
                t_year, t_week, _ = turno.franja.inicio.isocalendar()
                if t_year == ref_year and t_week == ref_week:
                    turnos_semana.append(turno)
        return turnos_semana

    def obtener_turnos_por_laboratorio(self, laboratorio_id: str) -> List[Turno]:
        return [t for t in self._turnos.values() if t.laboratorio_id == laboratorio_id]

    def limpiar(self) -> None:
        self._turnos.clear()
