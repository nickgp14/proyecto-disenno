from datetime import datetime
from typing import Any
from src.domain.exceptions.exceptions import InvarianteError


class MarcaAsistencia:
    """
    Entidad Marca de Asistencia.
    Registrada de pie en la puerta del laboratorio con el celular por el asistente.
    Invariante: La hora de entrada debe ser estrictamente anterior a la de salida.
    Atributos estrictamente privados.
    """

    HORA_INICIO_RECARGO_NOCTURNO: int = 18  # 6:00 p.m.

    def __init__(
        self,
        id_: str,
        asistente_id: str,
        turno_id: str,
        entrada: datetime,
        salida: datetime,
    ) -> None:
        if not id_ or not id_.strip():
            raise InvarianteError("El ID de la marca no puede estar vacío.")
        if not asistente_id or not asistente_id.strip():
            raise InvarianteError("El ID del asistente no puede estar vacío.")
        if not turno_id or not turno_id.strip():
            raise InvarianteError("El ID del turno no puede estar vacío.")
        if not isinstance(entrada, datetime) or not isinstance(salida, datetime):
            raise InvarianteError("La entrada y salida deben ser instancias de datetime.")
        if entrada >= salida:
            raise InvarianteError(
                f"Invariante rota: La hora de entrada ({entrada}) debe ser anterior a la de salida ({salida})."
            )

        self._id: str = id_.strip()
        self._asistente_id: str = asistente_id.strip()
        self._turno_id: str = turno_id.strip()
        self._entrada: datetime = entrada
        self._salida: datetime = salida

    @property
    def id(self) -> str:
        return self._id

    @property
    def asistente_id(self) -> str:
        return self._asistente_id

    @property
    def turno_id(self) -> str:
        return self._turno_id

    @property
    def entrada(self) -> datetime:
        return self._entrada

    @property
    def salida(self) -> datetime:
        return self._salida

    def horas_trabajadas(self) -> float:
        """Calcula el tiempo real trabajado a partir de las marcas."""
        segundos = (self._salida - self._entrada).total_seconds()
        return segundos / 3600.0

    def aplica_recargo(self) -> bool:
        """
        Regla de negocio:
        Las horas de turnos que empiezan a las seis de la tarde (18:00) o después,
        y las de sábado (5) y domingo (6), se pagan con un recargo.
        """
        es_fin_de_semana = self._entrada.weekday() in (5, 6)
        es_nocturno = self._entrada.hour >= self.HORA_INICIO_RECARGO_NOCTURNO
        return es_fin_de_semana or es_nocturno

    def __eq__(self, other: Any) -> bool:
        if not isinstance(other, MarcaAsistencia):
            return False
        return self._id == other.id

    def __repr__(self) -> str:
        return (
            f"MarcaAsistencia(id={self._id}, asistente={self._asistente_id}, "
            f"entrada={self._entrada.isoformat()}, salida={self._salida.isoformat()})"
        )
