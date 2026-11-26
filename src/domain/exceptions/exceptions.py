class DominioError(Exception):
    """Excepción base para todos los errores de las reglas de negocio."""
    pass


class InvarianteError(DominioError):
    """Lanzada cuando se viola una invariante de una entidad o value object en su creación."""
    pass


class AsistenteNoEncontradoError(DominioError):
    """Lanzada cuando el asistente no existe en el sistema."""
    pass


class AsistenteInactivoError(DominioError):
    """Regla: A un asistente que ya no está activo no se le puede asignar ningún turno nuevo."""
    pass


class TraslapeTurnoError(DominioError):
    """Regla: A nadie se le puede asignar un turno que se traslape con otro que ya tenga."""
    pass


class TopeHorasExcedidoError(DominioError):
    """Regla: Nadie puede superar en ninguna semana el tope de horas fijado por Becas."""
    pass


class DisponibilidadInvalidaError(DominioError):
    """Regla: No se puede asignar un bloque no declarado como disponible sin aceptación explícita."""
    pass


# ---------------------------------------------------------------------------
# EXCEPCIONES PARA EL SUBSISTEMA DE MÁQUINAS Y RESERVAS (CASO DE USO 2)
# ---------------------------------------------------------------------------

class LaboratorioCerradoError(DominioError):
    """Regla: Solo se puede reservar si hay un turno de asistente activo en esa franja."""
    pass


class MaquinaFueraDeServicioError(DominioError):
    """Regla: No se puede reservar una máquina marcada como dañada / fuera de servicio."""
    pass


class MaquinaNoEncontradaError(DominioError):
    """Lanzada cuando la máquina consultada no existe en el repositorio."""
    pass


class DuracionReservaExcedidaError(InvarianteError):
    """Regla: Una reserva no puede pasar de dos horas."""
    pass


class ReservaActivaDuplicadaError(DominioError):
    """Regla: Un estudiante no puede tener más de una reserva activa a la vez."""
    pass


class TopeHorasReservaSemanalExcedidoError(DominioError):
    """Regla: Un estudiante no puede acumular más de seis horas reservadas en una misma semana."""
    pass


class MaquinaOcupadaError(DominioError):
    """Regla: La máquina ya está reservada por otro estudiante en ese horario."""
    pass


# ---------------------------------------------------------------------------
# EXCEPCIONES PARA EL SUBSISTEMA DE CIERRE DE MES Y PAGOS (CASO DE USO 3)
# ---------------------------------------------------------------------------

class MesYaCerradoError(DominioError):
    """Regla: Un mes cerrado no se vuelve a calcular ni se corrige en el sistema."""
    pass


class PeriodoCierreInvalidoError(DominioError):
    """Regla: Solo se puede cerrar un mes completado."""
    pass
