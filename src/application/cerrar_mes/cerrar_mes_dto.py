from dataclasses import dataclass
from typing import List
from src.domain.value_objects.detalle_pago_asistente import DetallePagoAsistente
from src.domain.value_objects.politica_tarifas import PoliticaTarifas


@dataclass(frozen=True)
class CerrarMesComando:
    """DTO de entrada para solicitar el cierre de mes y cálculo de pagos."""
    cierre_id: str
    mes: int
    anio: int
    politica_tarifas: PoliticaTarifas


@dataclass(frozen=True)
class CerrarMesRespuesta:
    """DTO de salida con los resultados consolidados del cierre de mes."""
    cierre_id: str
    mes: int
    anio: int
    monto_total_planilla: float
    total_horas_sobre_tope_no_pagadas: float
    detalles: List[DetallePagoAsistente]
    contenido_archivo_becas: str
