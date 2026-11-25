from enum import Enum


class EstadoMaquina(str, Enum):
    """
    Estado operativo de una máquina dentro del laboratorio.
    El asistente puede marcarla FUERA_DE_SERVICIO cuando se daña,
    y vuelve a EN_SERVICIO cuando se arregla.
    """
    EN_SERVICIO = "EN_SERVICIO"
    FUERA_DE_SERVICIO = "FUERA_DE_SERVICIO"
