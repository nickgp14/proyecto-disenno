from src.application.asignar_turno.asignar_turno_dto import (
    AsignarTurnoComando,
    AsignarTurnoRespuesta,
)
from src.domain.entities.turno import Turno
from src.domain.exceptions.exceptions import (
    AsistenteInactivoError,
    AsistenteNoEncontradoError,
    DisponibilidadInvalidaError,
    TopeHorasExcedidoError,
    TraslapeTurnoError,
)
from src.domain.ports.asistente_repository import AsistenteRepository
from src.domain.ports.turno_repository import TurnoRepository
from src.domain.value_objects.franja_horaria import FranjaHoraria


class AsignarTurnoUseCase:
    """
    Caso de Uso: Asignar un turno a un asistente.
    
    Implementa de punta a punta las reglas del sistema:
    1. El asistente debe existir y estar activo.
    2. El turno no puede traslaparse con ningún otro turno que el asistente ya tenga,
       incluso si es en otro laboratorio o en otro campus.
    3. No puede superar en ninguna semana el tope de horas fijado por Becas.
    4. El bloque debe coincidir con la disponibilidad declarada en su postulación,
       salvo que el propio asistente haya dado su consentimiento explícito.
    5. Garantiza que el turno quede con exactamente una persona responsable.
    """

    def __init__(
        self,
        asistente_repo: AsistenteRepository,
        turno_repo: TurnoRepository,
    ) -> None:
        self._asistente_repo: AsistenteRepository = asistente_repo
        self._turno_repo: TurnoRepository = turno_repo

    def ejecutar(self, comando: AsignarTurnoComando) -> AsignarTurnoRespuesta:
        # 1. Verificar existencia del asistente
        asistente = self._asistente_repo.obtener_por_id(comando.asistente_id)
        if asistente is None:
            raise AsistenteNoEncontradoError(
                f"No se encontró ningún asistente con ID '{comando.asistente_id}'."
            )

        # 2. Verificar que el asistente esté activo
        if not asistente.esta_activo():
            raise AsistenteInactivoError(
                f"El asistente '{asistente.nombre}' está inactivo y no se le pueden asignar turnos."
            )

        # 3. Crear Value Object de la franja horaria solicitada (valida inicio < fin)
        nueva_franja = FranjaHoraria(inicio=comando.inicio, fin=comando.fin)

        # 4. Verificar disponibilidad declarada (salvo consentimiento explícito)
        if not asistente.esta_disponible_en(nueva_franja) and not comando.consentimiento_asistente:
            raise DisponibilidadInvalidaError(
                f"El horario {nueva_franja} no está dentro de la disponibilidad declarada por "
                f"el asistente y no se ha indicado consentimiento explícito."
            )

        # 5. Regla de No Traslapes (en cualquier laboratorio o campus)
        turnos_existentes = self._turno_repo.obtener_todos_por_asistente(asistente.id)
        for turno_existente in turnos_existentes:
            if turno_existente.franja.se_traslapa_con(nueva_franja):
                raise TraslapeTurnoError(
                    f"Conflicto de horario: El nuevo turno se traslapa con el turno "
                    f"'{turno_existente.id}' del laboratorio '{turno_existente.laboratorio_id}'."
                )

        # 6. Regla de Tope Semanal de Becas
        turnos_misma_semana = self._turno_repo.obtener_turnos_asistente_en_semana(
            asistente_id=asistente.id,
            fecha_referencia=nueva_franja.inicio,
        )
        horas_acumuladas = sum(t.duracion_en_horas() for t in turnos_misma_semana)
        duracion_nuevo_turno = nueva_franja.duracion_en_horas()

        if asistente.supera_tope_semanal(horas_acumuladas, duracion_nuevo_turno):
            raise TopeHorasExcedidoError(
                f"Asignar {duracion_nuevo_turno:.1f} horas superaría el tope semanal permitido de "
                f"{asistente.tope_horas_semanal:.1f} horas. (Horas acumuladas esta semana: {horas_acumuladas:.1f}h)."
            )

        # 7. Crear la entidad Turno (garantiza invariante de exactamente un responsable)
        nuevo_turno = Turno(
            id_=comando.turno_id,
            laboratorio_id=comando.laboratorio_id,
            asistente_id=asistente.id,
            franja=nueva_franja,
        )

        # 8. Persistir
        self._turno_repo.guardar(nuevo_turno)

        # 9. Retornar DTO de respuesta
        return AsignarTurnoRespuesta(
            turno_id=nuevo_turno.id,
            laboratorio_id=nuevo_turno.laboratorio_id,
            asistente_id=nuevo_turno.asistente_id,
            inicio=nuevo_turno.franja.inicio,
            fin=nuevo_turno.franja.fin,
            duracion_horas=nuevo_turno.duracion_en_horas(),
        )
