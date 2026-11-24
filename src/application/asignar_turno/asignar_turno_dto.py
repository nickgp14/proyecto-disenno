from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class AsignarTurnoComando:
    """DTO de entrada para solicitar la asignación de un turno."""
    turno_id: str
    laboratorio_id: str
    asistente_id: str
    inicio: datetime
    fin: datetime
    consentimiento_asistente: bool = False


@dataclass(frozen=True)
class AsignarTurnoRespuesta:
    """DTO de salida tras una asignación exitosa."""
    turno_id: str
    laboratorio_id: str
    asistente_id: str
    inicio: datetime
    fin: datetime
    duracion_horas: float
