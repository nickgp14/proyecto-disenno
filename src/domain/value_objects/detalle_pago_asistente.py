from typing import Any
from src.domain.exceptions.exceptions import InvarianteError
from src.domain.value_objects.categoria import CategoriaAsistente


class DetallePagoAsistente:
    """
    Value Object inmutable que desglosa la liquidación mensual de un asistente.
    Mantiene separadas las horas regulares, con recargo y horas sobre tope no pagadas.
    """

    def __init__(
        self,
        asistente_id: str,
        nombre: str,
        categoria: CategoriaAsistente,
        horas_regulares: float,
        horas_con_recargo: float,
        horas_sobre_tope_no_pagadas: float,
        monto_pago_total: float,
    ) -> None:
        if not asistente_id or not asistente_id.strip():
            raise InvarianteError("El asistente_id no puede estar vacío.")
        if not nombre or not nombre.strip():
            raise InvarianteError("El nombre del asistente no puede estar vacío.")
        if not isinstance(categoria, CategoriaAsistente):
            raise InvarianteError("Categoría de asistente inválida.")
        if (
            horas_regulares < 0
            or horas_con_recargo < 0
            or horas_sobre_tope_no_pagadas < 0
            or monto_pago_total < 0
        ):
            raise InvarianteError("Las horas y montos no pueden ser negativos.")

        self._asistente_id: str = asistente_id.strip()
        self._nombre: str = nombre.strip()
        self._categoria: CategoriaAsistente = categoria
        self._horas_regulares: float = float(horas_regulares)
        self._horas_con_recargo: float = float(horas_con_recargo)
        self._horas_sobre_tope_no_pagadas: float = float(horas_sobre_tope_no_pagadas)
        self._monto_pago_total: float = round(float(monto_pago_total), 2)

    @property
    def asistente_id(self) -> str:
        return self._asistente_id

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def categoria(self) -> CategoriaAsistente:
        return self._categoria

    @property
    def horas_regulares(self) -> float:
        return self._horas_regulares

    @property
    def horas_con_recargo(self) -> float:
        return self._horas_con_recargo

    @property
    def horas_sobre_tope_no_pagadas(self) -> float:
        return self._horas_sobre_tope_no_pagadas

    @property
    def monto_pago_total(self) -> float:
        return self._monto_pago_total

    @property
    def total_horas_efectivas(self) -> float:
        return self._horas_regulares + self._horas_con_recargo + self._horas_sobre_tope_no_pagadas

    def __eq__(self, other: Any) -> bool:
        if not isinstance(other, DetallePagoAsistente):
            return False
        return (
            self._asistente_id == other.asistente_id
            and self._monto_pago_total == other.monto_pago_total
            and self._horas_regulares == other.horas_regulares
            and self._horas_con_recargo == other.horas_con_recargo
            and self._horas_sobre_tope_no_pagadas == other.horas_sobre_tope_no_pagadas
        )

    def __repr__(self) -> str:
        return (
            f"DetallePago(id={self._asistente_id}, regulares={self._horas_regulares:.2f}h, "
            f"recargo={self._horas_con_recargo:.2f}h, sobre_tope={self._horas_sobre_tope_no_pagadas:.2f}h, "
            f"total=₡{self._monto_pago_total:.2f})"
        )
