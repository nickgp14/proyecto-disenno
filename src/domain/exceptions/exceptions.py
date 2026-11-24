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
