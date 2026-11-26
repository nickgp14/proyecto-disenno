from datetime import datetime
from typing import List

from src.application.reservar_maquina.reservar_maquina_dto import (
    ReservarMaquinaComando,
    ReservarMaquinaRespuesta,
)
from src.domain.entities.reserva import Reserva
from src.domain.exceptions.exceptions import (
    InvarianteError,
    LaboratorioCerradoError,
    MaquinaFueraDeServicioError,
    MaquinaNoEncontradaError,
    MaquinaOcupadaError,
    ReservaActivaDuplicadaError,
    TopeHorasReservaSemanalExcedidoError,
)
from src.domain.ports.clock import Clock
from src.domain.ports.maquina_repository import MaquinaRepository
from src.domain.ports.reserva_repository import ReservaRepository
from src.domain.ports.turno_repository import TurnoRepository
from src.domain.value_objects.franja_horaria import FranjaHoraria


class ReservarMaquinaUseCase:
    """
    Caso de Uso: Reservar una máquina en un laboratorio.

    Implementa de punta a punta las reglas de negocio:
    1. La máquina debe existir, pertenecer al laboratorio y estar en servicio (no dañada).
    2. El laboratorio debe estar abierto (debe haber un turno de asistente cubriendo la franja).
    3. Una reserva no puede pasar de 2 horas (invariante validada en el constructor de Reserva).
    4. El estudiante no puede tener más de una reserva activa a la vez.
    5. El estudiante no puede acumular más de 6 horas reservadas en la misma semana.
    6. No debe haber traslape con otra reserva activa sobre la misma máquina.
    7. Si una reserva anterior superó los 15 minutos sin que el alumno llegue, se auto-libera
       utilizando el Clock inyectado, liberando la máquina.
    """

    TOPE_MAXIMO_HORAS_SEMANALES: float = 6.0

    def __init__(
        self,
        maquina_repo: MaquinaRepository,
        reserva_repo: ReservaRepository,
        turno_repo: TurnoRepository,
        clock: Clock,
    ) -> None:
        self._maquina_repo: MaquinaRepository = maquina_repo
        self._reserva_repo: ReservaRepository = reserva_repo
        self._turno_repo: TurnoRepository = turno_repo
        self._clock: Clock = clock

    def ejecutar(self, comando: ReservarMaquinaComando) -> ReservarMaquinaRespuesta:
        ahora = self._clock.now()

        # 1. Crear Value Object de la franja horaria solicitada (valida inicio < fin)
        nueva_franja = FranjaHoraria(inicio=comando.inicio, fin=comando.fin)

        # 2. Verificar existencia y operatividad de la máquina
        maquina = self._maquina_repo.obtener_por_id(comando.maquina_id)
        if maquina is None:
            raise MaquinaNoEncontradaError(f"No existe ninguna máquina con ID '{comando.maquina_id}'.")

        if maquina.laboratorio_id != comando.laboratorio_id:
            raise InvarianteError(
                f"La máquina '{maquina.id}' pertenece al laboratorio '{maquina.laboratorio_id}', "
                f"no a '{comando.laboratorio_id}'."
            )

        if not maquina.esta_en_servicio():
            raise MaquinaFueraDeServicioError(
                f"La máquina '{maquina.id}' está fuera de servicio por avería."
            )

        # 3. Regla de Laboratorio Abierto:
        # Solo se puede reservar si hay un turno de asistente que cubra completamente la franja
        turnos_lab = self._turno_repo.obtener_turnos_por_laboratorio(comando.laboratorio_id)
        lab_abierto = any(nueva_franja.esta_contenida_en(t.franja) for t in turnos_lab)
        if not lab_abierto:
            raise LaboratorioCerradoError(
                f"El laboratorio '{comando.laboratorio_id}' no estará abierto en la franja "
                f"solicitada ({nueva_franja}) al no contar con un turno de asistente asignado."
            )

        # 4. Actualizar reservas previas del estudiante si expiraron por no-show (15 min)
        reservas_activas_estudiante = self._reserva_repo.obtener_reservas_activas_por_estudiante(
            comando.estudiante_id
        )
        for r in list(reservas_activas_estudiante):
            if r.verificar_y_liberar_si_no_show(ahora):
                self._reserva_repo.guardar(r)

        # Re-consultar activas tras depuración de no-show
        reservas_activas_actualizadas = self._reserva_repo.obtener_reservas_activas_por_estudiante(
            comando.estudiante_id
        )
        if len(reservas_activas_actualizadas) > 0:
            raise ReservaActivaDuplicadaError(
                f"El estudiante '{comando.estudiante_id}' ya tiene una reserva activa en curso."
            )

        # 5. Regla de Tope Semanal de Reservas (Máximo 6 horas acumuladas en la semana)
        reservas_semana = self._reserva_repo.obtener_reservas_estudiante_en_semana(
            estudiante_id=comando.estudiante_id,
            fecha_referencia=nueva_franja.inicio,
        )
        horas_acumuladas = sum(r.duracion_en_horas() for r in reservas_semana)
        duracion_nueva = nueva_franja.duracion_en_horas()

        if (horas_acumuladas + duracion_nueva) > self.TOPE_MAXIMO_HORAS_SEMANALES:
            raise TopeHorasReservaSemanalExcedidoError(
                f"La reserva de {duracion_nueva:.1f}h superaría el límite de {self.TOPE_MAXIMO_HORAS_SEMANALES:.1f}h "
                f"semanales permitidas por estudiante (acumuladas esta semana: {horas_acumuladas:.1f}h)."
            )

        # 6. Regla de No Colisión sobre la misma máquina
        reservas_colision = self._reserva_repo.obtener_reservas_activas_por_maquina_en_franja(
            maquina_id=maquina.id,
            franja=nueva_franja,
        )
        # Si la reserva que colisiona ya venció por no-show, se libera automáticamente
        for r in reservas_colision:
            if r.verificar_y_liberar_si_no_show(ahora):
                self._reserva_repo.guardar(r)
            else:
                raise MaquinaOcupadaError(
                    f"La máquina '{maquina.id}' ya tiene una reserva activa en el horario solicitado."
                )

        # 7. Crear la entidad Reserva (su constructor valida la invariante de máx 2 horas)
        nueva_reserva = Reserva(
            id_=comando.reserva_id,
            estudiante_id=comando.estudiante_id,
            maquina_id=maquina.id,
            laboratorio_id=comando.laboratorio_id,
            franja=nueva_franja,
        )

        # 8. Persistir
        self._reserva_repo.guardar(nueva_reserva)

        # 9. Retornar DTO de respuesta
        return ReservarMaquinaRespuesta(
            reserva_id=nueva_reserva.id,
            estudiante_id=nueva_reserva.estudiante_id,
            maquina_id=nueva_reserva.maquina_id,
            laboratorio_id=nueva_reserva.laboratorio_id,
            inicio=nueva_reserva.franja.inicio,
            fin=nueva_reserva.franja.fin,
            duracion_horas=nueva_reserva.duracion_en_horas(),
            estado=nueva_reserva.estado.value,
        )

    def registrar_llegada_estudiante(self, reserva_id: str) -> None:
        """Permite al estudiante marcar su presencia para evitar la liberación por no-show."""
        reserva = self._reserva_repo.obtener_por_id(reserva_id)
        if reserva is None:
            raise InvarianteError(f"Reserva con ID '{reserva_id}' no encontrada.")
        reserva.registrar_llegada(self._clock.now())
        self._reserva_repo.guardar(reserva)

    def liberar_reservas_vencidas(self) -> int:
        """Barre todas las reservas activas y libera automáticamente aquellas con no-show > 15 min."""
        ahora = self._clock.now()
        activas = self._reserva_repo.obtener_todas_activas()
        liberadas = 0
        for r in activas:
            if r.verificar_y_liberar_si_no_show(ahora):
                self._reserva_repo.guardar(r)
                liberadas += 1
        return liberadas
