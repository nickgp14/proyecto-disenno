from datetime import datetime, timedelta
import pytest

from src.application.reservar_maquina.reservar_maquina_dto import ReservarMaquinaComando
from src.application.reservar_maquina.reservar_maquina_use_case import ReservarMaquinaUseCase
from src.domain.entities.maquina import Maquina
from src.domain.entities.reserva import Reserva
from src.domain.entities.turno import Turno
from src.domain.exceptions.exceptions import (
    DuracionReservaExcedidaError,
    LaboratorioCerradoError,
    MaquinaFueraDeServicioError,
    MaquinaNoEncontradaError,
    MaquinaOcupadaError,
    ReservaActivaDuplicadaError,
    TopeHorasReservaSemanalExcedidoError,
)
from src.domain.value_objects.estado_maquina import EstadoMaquina
from src.domain.value_objects.estado_reserva import EstadoReserva
from src.domain.value_objects.franja_horaria import FranjaHoraria
from src.infrastructure.fake_clock import FakeClock
from src.infrastructure.memory_repos.memoria_maquina_repository import (
    MemoriaMaquinaRepository,
)
from src.infrastructure.memory_repos.memoria_reserva_repository import (
    MemoriaReservaRepository,
)
from src.infrastructure.memory_repos.memoria_turno_repository import (
    MemoriaTurnoRepository,
)


@pytest.fixture
def clock() -> FakeClock:
    # Lunes 24 Nov 2026, 07:30 AM
    return FakeClock(datetime(2026, 11, 24, 7, 30))


@pytest.fixture
def maquina_repo() -> MemoriaMaquinaRepository:
    return MemoriaMaquinaRepository()


@pytest.fixture
def reserva_repo() -> MemoriaReservaRepository:
    return MemoriaReservaRepository()


@pytest.fixture
def turno_repo() -> MemoriaTurnoRepository:
    return MemoriaTurnoRepository()


@pytest.fixture
def use_case(
    maquina_repo: MemoriaMaquinaRepository,
    reserva_repo: MemoriaReservaRepository,
    turno_repo: MemoriaTurnoRepository,
    clock: FakeClock,
) -> ReservarMaquinaUseCase:
    return ReservarMaquinaUseCase(maquina_repo, reserva_repo, turno_repo, clock)


@pytest.fixture
def setup_escenario_abierto(
    maquina_repo: MemoriaMaquinaRepository,
    turno_repo: MemoriaTurnoRepository,
) -> None:
    # Máquina operativa en LAB-1
    maquina = Maquina(id_="MAQ-01", laboratorio_id="LAB-1", estado=EstadoMaquina.EN_SERVICIO)
    maquina_repo.guardar(maquina)

    # Turno de asistente que cubre de 08:00 a 16:00 (laboratorio abierto)
    turno = Turno(
        id_="turno-lab1",
        laboratorio_id="LAB-1",
        asistente_id="asist-kenni",
        franja=FranjaHoraria(datetime(2026, 11, 24, 8, 0), datetime(2026, 11, 24, 16, 0)),
    )
    turno_repo.guardar(turno)


# ---------------------------------------------------------------------------
# POSCONDICIÓN PRINCIPAL
# ---------------------------------------------------------------------------

def test_reservar_maquina_exitosa(
    use_case: ReservarMaquinaUseCase,
    reserva_repo: MemoriaReservaRepository,
    setup_escenario_abierto: None,
) -> None:
    """Poscondición: Máquina reservada exitosamente dentro del turno del laboratorio."""
    cmd = ReservarMaquinaComando(
        reserva_id="res-001",
        estudiante_id="est-estudiante1",
        maquina_id="MAQ-01",
        laboratorio_id="LAB-1",
        inicio=datetime(2026, 11, 24, 8, 0),
        fin=datetime(2026, 11, 24, 10, 0),  # 2 horas exactas
    )

    respuesta = use_case.ejecutar(cmd)

    assert respuesta.reserva_id == "res-001"
    assert respuesta.duracion_horas == 2.0
    assert respuesta.estado == EstadoReserva.ACTIVA.value

    # Verificar persistencia en el doble de prueba
    reserva_guardada = reserva_repo.obtener_por_id("res-001")
    assert reserva_guardada is not None
    assert reserva_guardada.esta_activa()


# ---------------------------------------------------------------------------
# EXTENSIONES Y REGLAS DE NEGOCIO
# ---------------------------------------------------------------------------

def test_extension_error_cuando_maquina_no_existe(
    use_case: ReservarMaquinaUseCase,
    setup_escenario_abierto: None,
) -> None:
    cmd = ReservarMaquinaComando(
        reserva_id="res-002",
        estudiante_id="est-1",
        maquina_id="MAQ-INEXISTENTE",
        laboratorio_id="LAB-1",
        inicio=datetime(2026, 11, 24, 8, 0),
        fin=datetime(2026, 11, 24, 9, 0),
    )
    with pytest.raises(MaquinaNoEncontradaError):
        use_case.ejecutar(cmd)


def test_extension_error_cuando_maquina_esta_fuera_de_servicio(
    use_case: ReservarMaquinaUseCase,
    maquina_repo: MemoriaMaquinaRepository,
    setup_escenario_abierto: None,
) -> None:
    """Regla: El asistente marca máquina fuera de servicio por avería."""
    maquina_danada = Maquina(id_="MAQ-ROTURA", laboratorio_id="LAB-1", estado=EstadoMaquina.FUERA_DE_SERVICIO)
    maquina_repo.guardar(maquina_danada)

    cmd = ReservarMaquinaComando(
        reserva_id="res-003",
        estudiante_id="est-1",
        maquina_id="MAQ-ROTURA",
        laboratorio_id="LAB-1",
        inicio=datetime(2026, 11, 24, 8, 0),
        fin=datetime(2026, 11, 24, 9, 0),
    )
    with pytest.raises(MaquinaFueraDeServicioError):
        use_case.ejecutar(cmd)


def test_extension_error_cuando_laboratorio_esta_cerrado_sin_asistente(
    use_case: ReservarMaquinaUseCase,
    setup_escenario_abierto: None,
) -> None:
    """Regla: Lab solo está abierto si hay turno de asistente cubriéndolo."""
    # El turno del lab termina a las 16:00. Solicitar a las 17:00 debe fallar
    cmd = ReservarMaquinaComando(
        reserva_id="res-004",
        estudiante_id="est-1",
        maquina_id="MAQ-01",
        laboratorio_id="LAB-1",
        inicio=datetime(2026, 11, 24, 17, 0),
        fin=datetime(2026, 11, 24, 18, 0),
    )
    with pytest.raises(LaboratorioCerradoError):
        use_case.ejecutar(cmd)


def test_extension_error_cuando_duracion_pasa_de_dos_horas(
    use_case: ReservarMaquinaUseCase,
    setup_escenario_abierto: None,
) -> None:
    """Regla: Una reserva no puede pasar de dos horas (3 horas solicitadas)."""
    cmd = ReservarMaquinaComando(
        reserva_id="res-005",
        estudiante_id="est-1",
        maquina_id="MAQ-01",
        laboratorio_id="LAB-1",
        inicio=datetime(2026, 11, 24, 8, 0),
        fin=datetime(2026, 11, 24, 11, 0),  # 3 horas
    )
    with pytest.raises(DuracionReservaExcedidaError):
        use_case.ejecutar(cmd)


def test_extension_error_cuando_estudiante_ya_tiene_reserva_activa(
    use_case: ReservarMaquinaUseCase,
    setup_escenario_abierto: None,
) -> None:
    """Regla: Un estudiante no puede tener más de una reserva activa a la vez."""
    # Primera reserva activa
    cmd1 = ReservarMaquinaComando(
        reserva_id="res-006A",
        estudiante_id="est-activo",
        maquina_id="MAQ-01",
        laboratorio_id="LAB-1",
        inicio=datetime(2026, 11, 24, 8, 0),
        fin=datetime(2026, 11, 24, 9, 0),
    )
    use_case.ejecutar(cmd1)

    # Intento de segunda reserva simultánea
    cmd2 = ReservarMaquinaComando(
        reserva_id="res-006B",
        estudiante_id="est-activo",
        maquina_id="MAQ-01",
        laboratorio_id="LAB-1",
        inicio=datetime(2026, 11, 24, 10, 0),
        fin=datetime(2026, 11, 24, 11, 0),
    )
    with pytest.raises(ReservaActivaDuplicadaError):
        use_case.ejecutar(cmd2)


def test_extension_error_cuando_supera_seis_horas_semanales(
    use_case: ReservarMaquinaUseCase,
    reserva_repo: MemoriaReservaRepository,
    turno_repo: MemoriaTurnoRepository,
    setup_escenario_abierto: None,
) -> None:
    """Regla: No acumular más de seis horas reservadas en una misma semana."""
    estudiante = "est-estudioso"

    # Turno del viernes 27 para que el laboratorio esté abierto ese día
    turno_viernes = Turno(
        id_="turno-lab1-viernes",
        laboratorio_id="LAB-1",
        asistente_id="asist-kenni",
        franja=FranjaHoraria(datetime(2026, 11, 27, 8, 0), datetime(2026, 11, 27, 16, 0)),
    )
    turno_repo.guardar(turno_viernes)

    # Simulamos que ya completó 3 reservas de 2 horas en la misma semana (total 6h)
    for i, dia in enumerate([24, 25, 26]):
        reserva_repo.guardar(
            Reserva(
                id_=f"res-prev-{i}",
                estudiante_id=estudiante,
                maquina_id="MAQ-01",
                laboratorio_id="LAB-1",
                franja=FranjaHoraria(datetime(2026, 11, dia, 8, 0), datetime(2026, 11, dia, 10, 0)),
                estado=EstadoReserva.COMPLETADA,
            )
        )

    # Intento de nueva reserva de 1 hora (total acumularía 7 horas)
    cmd = ReservarMaquinaComando(
        reserva_id="res-exceso-semana",
        estudiante_id=estudiante,
        maquina_id="MAQ-01",
        laboratorio_id="LAB-1",
        inicio=datetime(2026, 11, 27, 8, 0),
        fin=datetime(2026, 11, 27, 9, 0),
    )
    with pytest.raises(TopeHorasReservaSemanalExcedidoError):
        use_case.ejecutar(cmd)


def test_extension_error_cuando_maquina_esta_ocupada_en_mismo_horario(
    use_case: ReservarMaquinaUseCase,
    setup_escenario_abierto: None,
) -> None:
    """Regla: Dos estudiantes no pueden reservar la misma máquina a la misma hora."""
    cmd1 = ReservarMaquinaComando(
        reserva_id="res-est1",
        estudiante_id="est-1",
        maquina_id="MAQ-01",
        laboratorio_id="LAB-1",
        inicio=datetime(2026, 11, 24, 8, 0),
        fin=datetime(2026, 11, 24, 10, 0),
    )
    use_case.ejecutar(cmd1)

    cmd2 = ReservarMaquinaComando(
        reserva_id="res-est2",
        estudiante_id="est-2",
        maquina_id="MAQ-01",
        laboratorio_id="LAB-1",
        inicio=datetime(2026, 11, 24, 9, 0),
        fin=datetime(2026, 11, 24, 11, 0),
    )
    with pytest.raises(MaquinaOcupadaError):
        use_case.ejecutar(cmd2)


# ---------------------------------------------------------------------------
# REGLA DEL RELOJ: AUTO-LIBERACIÓN EN 15 MINUTOS POR NO-SHOW
# ---------------------------------------------------------------------------

def test_auto_liberacion_por_no_show_a_los_15_minutos_libera_la_maquina(
    use_case: ReservarMaquinaUseCase,
    reserva_repo: MemoriaReservaRepository,
    clock: FakeClock,
    setup_escenario_abierto: None,
) -> None:
    """
    Regla clave del enunciado:
    Si no se presenta dentro de los primeros quince minutos, la reserva se libera sola
    y la máquina vuelve a estar disponible para quien llegue.
    """
    # 1. Estudiante A reserva de 08:00 a 10:00
    cmd_est_a = ReservarMaquinaComando(
        reserva_id="res-no-show",
        estudiante_id="est-a",
        maquina_id="MAQ-01",
        laboratorio_id="LAB-1",
        inicio=datetime(2026, 11, 24, 8, 0),
        fin=datetime(2026, 11, 24, 10, 0),
    )
    use_case.ejecutar(cmd_est_a)

    # 2. El reloj avanza a las 08:16 AM (han pasado 16 minutos y el estudiante A no llegó)
    clock.establecer_hora(datetime(2026, 11, 24, 8, 16))

    # 3. El Estudiante B llega a las 08:16 AM y solicita reservar la máquina
    cmd_est_b = ReservarMaquinaComando(
        reserva_id="res-est-b",
        estudiante_id="est-b",
        maquina_id="MAQ-01",
        laboratorio_id="LAB-1",
        inicio=datetime(2026, 11, 24, 8, 16),
        fin=datetime(2026, 11, 24, 10, 0),
    )

    # La reserva de B debe ser exitosa porque la de A se auto-libera
    respuesta_b = use_case.ejecutar(cmd_est_b)
    assert respuesta_b.reserva_id == "res-est-b"
    assert respuesta_b.estado == EstadoReserva.ACTIVA.value

    # Verificar que la reserva del Estudiante A pasó a LIBERADA_POR_NO_SHOW
    reserva_a = reserva_repo.obtener_por_id("res-no-show")
    assert reserva_a is not None
    assert reserva_a.estado == EstadoReserva.LIBERADA_POR_NO_SHOW


def test_estudiante_registra_llegada_antes_de_15_minutos_y_no_se_libera(
    use_case: ReservarMaquinaUseCase,
    reserva_repo: MemoriaReservaRepository,
    clock: FakeClock,
    setup_escenario_abierto: None,
) -> None:
    """Si el estudiante registra su llegada a tiempo (ej: a las 08:10), la reserva no se libera."""
    cmd = ReservarMaquinaComando(
        reserva_id="res-puntual",
        estudiante_id="est-puntual",
        maquina_id="MAQ-01",
        laboratorio_id="LAB-1",
        inicio=datetime(2026, 11, 24, 8, 0),
        fin=datetime(2026, 11, 24, 10, 0),
    )
    use_case.ejecutar(cmd)

    # El estudiante llega a las 08:10 AM (10 minutos después del inicio)
    clock.establecer_hora(datetime(2026, 11, 24, 8, 10))
    use_case.registrar_llegada_estudiante("res-puntual")

    # El tiempo avanza a las 08:30 AM
    clock.establecer_hora(datetime(2026, 11, 24, 8, 30))
    liberadas = use_case.liberar_reservas_vencidas()

    assert liberadas == 0
    reserva = reserva_repo.obtener_por_id("res-puntual")
    assert reserva.estado == EstadoReserva.ACTIVA
    assert reserva.presente is True
