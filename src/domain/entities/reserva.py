from datetime import datetime, timedelta
from typing import Any
from src.domain.exceptions.exceptions import DuracionReservaExcedidaError, InvarianteError
from src.domain.value_objects.estado_reserva import EstadoReserva
from src.domain.value_objects.franja_horaria import FranjaHoraria


class Reserva:
    """
    Entidad Reserva de Máquina.
    Invariantes del enunciado:
    - Asociada a un estudiante, una máquina y un laboratorio.
    - Franja horaria válida.
    - REGLA ESTRICTA: Una reserva no puede pasar de dos horas.
    - Atributos estrictamente privados.
    """

    LIMITE_MAXIMO_HORAS: float = 2.0
    MINUTOS_TOLERANCIA_NO_SHOW: int = 15

    def __init__(
        self,
        id_: str,
        estudiante_id: str,
        maquina_id: str,
        laboratorio_id: str,
        franja: FranjaHoraria,
        estado: EstadoReserva = EstadoReserva.ACTIVA,
        presente: bool = False,
    ) -> None:
        if not id_ or not id_.strip():
            raise InvarianteError("El ID de la reserva no puede estar vacío.")
        if not estudiante_id or not estudiante_id.strip():
            raise InvarianteError("El ID del estudiante no puede estar vacío.")
        if not maquina_id or not maquina_id.strip():
            raise InvarianteError("El ID de la máquina no puede estar vacío.")
        if not laboratorio_id or not laboratorio_id.strip():
            raise InvarianteError("El laboratorio_id no puede estar vacío.")
        if not isinstance(franja, FranjaHoraria):
            raise InvarianteError("La franja de la reserva debe ser una FranjaHoraria válida.")
        if not isinstance(estado, EstadoReserva):
            raise InvarianteError("El estado debe ser una instancia de EstadoReserva.")

        # Invariante clave del enunciado: Una reserva no puede pasar de dos horas
        if franja.duracion_en_horas() > self.LIMITE_MAXIMO_HORAS:
            raise DuracionReservaExcedidaError(
                f"Invariante rota: Una reserva no puede exceder las {self.LIMITE_MAXIMO_HORAS} horas. "
                f"(Duración solicitada: {franja.duracion_en_horas():.2f} horas)."
            )

        self._id: str = id_.strip()
        self._estudiante_id: str = estudiante_id.strip()
        self._maquina_id: str = maquina_id.strip()
        self._laboratorio_id: str = laboratorio_id.strip()
        self._franja: FranjaHoraria = franja
        self._estado: EstadoReserva = estado
        self._presente: bool = bool(presente)

    @property
    def id(self) -> str:
        return self._id

    @property
    def estudiante_id(self) -> str:
        return self._estudiante_id

    @property
    def maquina_id(self) -> str:
        return self._maquina_id

    @property
    def laboratorio_id(self) -> str:
        return self._laboratorio_id

    @property
    def franja(self) -> FranjaHoraria:
        return self._franja

    @property
    def estado(self) -> EstadoReserva:
        return self._estado

    @property
    def presente(self) -> bool:
        return self._presente

    def esta_activa(self) -> bool:
        return self._estado == EstadoReserva.ACTIVA

    def duracion_en_horas(self) -> float:
        return self._franja.duracion_en_horas()

    def cancelar(self) -> None:
        """Cancela la reserva (por ejemplo por máquina dañada o turno caído)."""
        self._estado = EstadoReserva.CANCELADA

    def registrar_llegada(self, hora_actual: datetime) -> None:
        """
        Registra la llegada del estudiante al laboratorio.
        Si ya pasaron los 15 minutos sin registrarse, la reserva ya está vencida.
        """
        if self.verificar_y_liberar_si_no_show(hora_actual):
            raise InvarianteError("No se puede registrar llegada: la reserva ya expiró por inasistencia.")
        self._presente = True

    def verificar_y_liberar_si_no_show(self, hora_actual: datetime) -> bool:
        """
        Regla de negocio: Si no se presenta dentro de los primeros quince minutos,
        la reserva se libera sola y la máquina vuelve a estar disponible.
        """
        if self._estado != EstadoReserva.ACTIVA:
            return False

        if self._presente:
            return False

        limite_tolerancia = self._franja.inicio + timedelta(minutes=self.MINUTOS_TOLERANCIA_NO_SHOW)
        if hora_actual >= limite_tolerancia:
            self._estado = EstadoReserva.LIBERADA_POR_NO_SHOW
            return True

        return False

    def __eq__(self, other: Any) -> bool:
        if not isinstance(other, Reserva):
            return False
        return self._id == other.id

    def __repr__(self) -> str:
        return (
            f"Reserva(id={self._id}, estudiante={self._estudiante_id}, "
            f"maquina={self._maquina_id}, franja={self._franja}, estado={self._estado.value})"
        )
