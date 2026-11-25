from enum import Enum


class EstadoReserva(str, Enum):
    """
    Ciclo de vida de una reserva de máquina:
    - ACTIVA: Reserva vigente asignada al estudiante.
    - COMPLETADA: El estudiante se presentó y completó su uso.
    - CANCELADA: Cancelada por daño de máquina o caída de turno de asistente.
    - LIBERADA_POR_NO_SHOW: Liberada automáticamente si no llega en los primeros 15 min.
    """
    ACTIVA = "ACTIVA"
    COMPLETADA = "COMPLETADA"
    CANCELADA = "CANCELADA"
    LIBERADA_POR_NO_SHOW = "LIBERADA_POR_NO_SHOW"
