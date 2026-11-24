from typing import Any
from src.domain.exceptions.exceptions import InvarianteError
from src.domain.value_objects.franja_horaria import FranjaHoraria


class Turno:
    """
    Entidad Turno de Laboratorio.
    Invariantes del enunciado:
    - Pertenece a un laboratorio.
    - Tiene una franja horaria válida (inicio < fin).
    - Tiene EXACTAMENTE una persona responsable (no existen turnos sin asistente ni compartidos).
    Atributos estrictamente privados con verificación en constructor.
    """

    def __init__(
        self,
        id_: str,
        laboratorio_id: str,
        asistente_id: str,
        franja: FranjaHoraria,
    ) -> None:
        if not id_ or not id_.strip():
            raise InvarianteError("El ID del turno no puede estar vacío.")
        if not laboratorio_id or not laboratorio_id.strip():
            raise InvarianteError("El laboratorio_id no puede estar vacío.")
        if not asistente_id or not asistente_id.strip():
            raise InvarianteError("Invariante rota: No existen turnos sin asistente responsable.")
        if not isinstance(franja, FranjaHoraria):
            raise InvarianteError("La franja debe ser una instancia válida de FranjaHoraria.")

        self._id: str = id_.strip()
        self._laboratorio_id: str = laboratorio_id.strip()
        self._asistente_id: str = asistente_id.strip()
        self._franja: FranjaHoraria = franja

    @property
    def id(self) -> str:
        return self._id

    @property
    def laboratorio_id(self) -> str:
        return self._laboratorio_id

    @property
    def asistente_id(self) -> str:
        return self._asistente_id

    @property
    def franja(self) -> FranjaHoraria:
        return self._franja

    def duracion_en_horas(self) -> float:
        """Delega el cálculo a su Value Object FranjaHoraria."""
        return self._franja.duracion_en_horas()

    def se_traslapa_con(self, otro_turno: "Turno") -> bool:
        """Determina si este turno colisiona en horario con otro turno."""
        return self._franja.se_traslapa_con(otro_turno.franja)

    def reasignar_asistente(self, nuevo_asistente_id: str) -> None:
        """Permite reasignar el turno manteniendo la invariante de exactamente un responsable."""
        if not nuevo_asistente_id or not nuevo_asistente_id.strip():
            raise InvarianteError("No se puede asignar un turno a un asistente vacío.")
        self._asistente_id = nuevo_asistente_id.strip()

    def __eq__(self, other: Any) -> bool:
        if not isinstance(other, Turno):
            return False
        return self._id == other.id

    def __repr__(self) -> str:
        return (
            f"Turno(id={self._id}, lab={self._laboratorio_id}, "
            f"asistente={self._asistente_id}, franja={self._franja})"
        )
