from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class ReservarMaquinaComando:
    """DTO de entrada para solicitar la reserva de una máquina."""
    reserva_id: str
    estudiante_id: str
    maquina_id: str
    laboratorio_id: str
    inicio: datetime
    fin: datetime


@dataclass(frozen=True)
class ReservarMaquinaRespuesta:
    """DTO de salida tras una reserva exitosa."""
    reserva_id: str
    estudiante_id: str
    maquina_id: str
    laboratorio_id: str
    inicio: datetime
    fin: datetime
    duracion_horas: float
    estado: str
