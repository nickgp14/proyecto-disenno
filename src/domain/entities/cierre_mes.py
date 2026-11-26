from datetime import datetime
from typing import Any, List
from src.domain.exceptions.exceptions import InvarianteError
from src.domain.value_objects.detalle_pago_asistente import DetallePagoAsistente


class CierreMes:
    """
    Entidad Cierre de Mes de Asistencias.
    Consolida las horas trabajadas y pagos de todos los asistentes.
    Invariante estricta: Una vez cerrado, es inmutable (no se vuelve a calcular ni se corrige).
    Atributos estrictamente privados.
    """

    def __init__(
        self,
        id_: str,
        mes: int,
        anio: int,
        fecha_cierre: datetime,
        detalles: List[DetallePagoAsistente],
    ) -> None:
        if not id_ or not id_.strip():
            raise InvarianteError("El ID del cierre de mes no puede estar vacío.")
        if not (1 <= mes <= 12):
            raise InvarianteError(f"Mes inválido ({mes}). Debe estar entre 1 y 12.")
        if anio < 2020:
            raise InvarianteError(f"Año inválido ({anio}).")
        if not isinstance(fecha_cierre, datetime):
            raise InvarianteError("La fecha de cierre debe ser una instancia de datetime.")
        if not isinstance(detalles, list):
            raise InvarianteError("Los detalles deben ser una lista de DetallePagoAsistente.")

        self._id: str = id_.strip()
        self._mes: int = int(mes)
        self._anio: int = int(anio)
        self._fecha_cierre: datetime = fecha_cierre
        self._detalles: List[DetallePagoAsistente] = list(detalles)

    @property
    def id(self) -> str:
        return self._id

    @property
    def mes(self) -> int:
        return self._mes

    @property
    def anio(self) -> int:
        return self._anio

    @property
    def fecha_cierre(self) -> datetime:
        return self._fecha_cierre

    @property
    def detalles(self) -> List[DetallePagoAsistente]:
        return list(self._detalles)

    def monto_total_planilla(self) -> float:
        """Suma de todos los montos a pagar de la planilla del mes."""
        return round(sum(d.monto_pago_total for d in self._detalles), 2)

    def total_horas_no_pagadas_sobre_tope(self) -> float:
        """Suma de horas trabajadas por encima del tope semanal (no pagadas)."""
        return sum(d.horas_sobre_tope_no_pagadas for d in self._detalles)

    def __eq__(self, other: Any) -> bool:
        if not isinstance(other, CierreMes):
            return False
        return self._id == other.id

    def __repr__(self) -> str:
        return (
            f"CierreMes(id={self._id}, periodo={self._mes:02d}/{self._anio}, "
            f"asistentes={len(self._detalles)}, total=₡{self.monto_total_planilla():.2f})"
        )
