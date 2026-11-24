from datetime import datetime, time
from typing import Any
from src.domain.exceptions.exceptions import InvarianteError


class FranjaHoraria:
    """
    Value Object inmutable que representa un intervalo de tiempo continuo.
    Invariante: la fecha/hora de inicio debe ser estrictamente anterior a la de fin.
    Atributos estrictamente privados.
    """

    def __init__(self, inicio: datetime, fin: datetime) -> None:
        if not isinstance(inicio, datetime) or not isinstance(fin, datetime):
            raise InvarianteError("El inicio y el fin de la franja deben ser instancias de datetime.")
        if inicio >= fin:
            raise InvarianteError(
                f"Invariante rota: la hora de inicio ({inicio}) debe ser anterior a la de fin ({fin})."
            )
        self._inicio: datetime = inicio
        self._fin: datetime = fin

    @property
    def inicio(self) -> datetime:
        return self._inicio

    @property
    def fin(self) -> datetime:
        return self._fin

    def duracion_en_horas(self) -> float:
        """Calcula la duración en horas con precisión decimal."""
        diferencia = self._fin - self._inicio
        return diferencia.total_seconds() / 3600.0

    def se_traslapa_con(self, otra: "FranjaHoraria") -> bool:
        """
        Determina si dos intervalos de tiempo colisionan.
        Existe traslape si: max(self.inicio, otra.inicio) < min(self.fin, otra.fin)
        (Un turno que termina exactamente cuando el otro empieza NO se considera traslape).
        """
        return max(self._inicio, otra.inicio) < min(self._fin, otra.fin)

    def esta_contenida_en(self, otra: "FranjaHoraria") -> bool:
        """Verifica si esta franja cae completamente dentro del rango de otra franja."""
        return self._inicio >= otra.inicio and self._fin <= otra.fin

    def __eq__(self, other: Any) -> bool:
        if not isinstance(other, FranjaHoraria):
            return False
        return self._inicio == other.inicio and self._fin == other.fin

    def __repr__(self) -> str:
        return f"FranjaHoraria(inicio={self._inicio.isoformat()}, fin={self._fin.isoformat()})"
