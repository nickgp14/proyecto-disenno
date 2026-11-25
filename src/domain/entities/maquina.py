from src.domain.exceptions.exceptions import InvarianteError
from src.domain.value_objects.estado_maquina import EstadoMaquina


class Maquina:
    """
    Entidad Máquina de Laboratorio.
    Invariantes:
    - ID y laboratorio_id no vacíos.
    - Estado operativo válido.
    Atributos estrictamente privados.
    """

    def __init__(
        self,
        id_: str,
        laboratorio_id: str,
        estado: EstadoMaquina = EstadoMaquina.EN_SERVICIO,
    ) -> None:
        if not id_ or not id_.strip():
            raise InvarianteError("El ID de la máquina no puede estar vacío.")
        if not laboratorio_id or not laboratorio_id.strip():
            raise InvarianteError("El laboratorio_id de la máquina no puede estar vacío.")
        if not isinstance(estado, EstadoMaquina):
            raise InvarianteError("El estado debe ser una instancia de EstadoMaquina.")

        self._id: str = id_.strip()
        self._laboratorio_id: str = laboratorio_id.strip()
        self._estado: EstadoMaquina = estado

    @property
    def id(self) -> str:
        return self._id

    @property
    def laboratorio_id(self) -> str:
        return self._laboratorio_id

    @property
    def estado(self) -> EstadoMaquina:
        return self._estado

    def esta_en_servicio(self) -> bool:
        return self._estado == EstadoMaquina.EN_SERVICIO

    def marcar_fuera_de_servicio(self) -> None:
        """El asistente marca la máquina como fuera de servicio cuando se daña."""
        self._estado = EstadoMaquina.FUERA_DE_SERVICIO

    def marcar_en_servicio(self) -> None:
        """Vuelve a estar disponible cuando se repara."""
        self._estado = EstadoMaquina.EN_SERVICIO

    def __repr__(self) -> str:
        return f"Maquina(id={self._id}, lab={self._laboratorio_id}, estado={self._estado.value})"
