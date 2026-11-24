from datetime import datetime
import pytest

from src.application.asignar_turno.asignar_turno_dto import AsignarTurnoComando
from src.application.asignar_turno.asignar_turno_use_case import AsignarTurnoUseCase
from src.domain.entities.asistente import Asistente
from src.domain.entities.turno import Turno
from src.domain.exceptions.exceptions import (
    AsistenteInactivoError,
    AsistenteNoEncontradoError,
    DisponibilidadInvalidaError,
    InvarianteError,
    TopeHorasExcedidoError,
    TraslapeTurnoError,
)
from src.domain.value_objects.categoria import CategoriaAsistente
from src.domain.value_objects.franja_horaria import FranjaHoraria
from src.infrastructure.memory_repos.memoria_asistente_repository import (
    MemoriaAsistenteRepository,
)
from src.infrastructure.memory_repos.memoria_turno_repository import (
    MemoriaTurnoRepository,
)


@pytest.fixture
def asistente_repo() -> MemoriaAsistenteRepository:
    return MemoriaAsistenteRepository()


@pytest.fixture
def turno_repo() -> MemoriaTurnoRepository:
    return MemoriaTurnoRepository()


@pytest.fixture
def use_case(
    asistente_repo: MemoriaAsistenteRepository,
    turno_repo: MemoriaTurnoRepository,
) -> AsignarTurnoUseCase:
    return AsignarTurnoUseCase(asistente_repo, turno_repo)


@pytest.fixture
def asistente_valido() -> Asistente:
    # Lunes 24 Nov 2026 de 07:00 a 19:00 declarado como disponible
    disp_lunes = FranjaHoraria(
        datetime(2026, 11, 24, 7, 0),
        datetime(2026, 11, 24, 19, 0),
    )
    return Asistente(
        id_="asist-01",
        nombre="Kenni Gomez",
        categoria=CategoriaAsistente.CATEGORIA_1,
        tope_horas_semanal=10.0,
        disponibilidad=[disp_lunes],
        activo=True,
    )


# ---------------------------------------------------------------------------
# POSCONDICIÓN PRINCIPAL
# ---------------------------------------------------------------------------

def test_asignar_turno_exitoso_cumple_todas_las_reglas(
    use_case: AsignarTurnoUseCase,
    asistente_repo: MemoriaAsistenteRepository,
    turno_repo: MemoriaTurnoRepository,
    asistente_valido: Asistente,
) -> None:
    """Poscondición: Turno asignado y persistido con exactamente un responsable."""
    asistente_repo.guardar(asistente_valido)

    cmd = AsignarTurnoComando(
        turno_id="turno-100",
        laboratorio_id="LAB-A-CAMPUS-CENTRAL",
        asistente_id="asist-01",
        inicio=datetime(2026, 11, 24, 8, 0),
        fin=datetime(2026, 11, 24, 12, 0),
        consentimiento_asistente=False,
    )

    respuesta = use_case.ejecutar(cmd)

    assert respuesta.turno_id == "turno-100"
    assert respuesta.duracion_horas == 4.0
    assert respuesta.asistente_id == "asist-01"

    # Verificar que el turno quedó guardado en el repositorio (doble de prueba)
    turno_guardado = turno_repo.obtener_por_id("turno-100")
    assert turno_guardado is not None
    assert turno_guardado.asistente_id == "asist-01"
    assert turno_guardado.duracion_en_horas() == 4.0


# ---------------------------------------------------------------------------
# EXTENSIONES Y REGLAS DE NEGOCIO
# ---------------------------------------------------------------------------

def test_extension_error_cuando_asistente_no_existe(
    use_case: AsignarTurnoUseCase,
) -> None:
    cmd = AsignarTurnoComando(
        turno_id="turno-101",
        laboratorio_id="LAB-A",
        asistente_id="id-inexistente",
        inicio=datetime(2026, 11, 24, 8, 0),
        fin=datetime(2026, 11, 24, 10, 0),
    )
    with pytest.raises(AsistenteNoEncontradoError):
        use_case.ejecutar(cmd)


def test_extension_error_cuando_asistente_esta_inactivo(
    use_case: AsignarTurnoUseCase,
    asistente_repo: MemoriaAsistenteRepository,
    asistente_valido: Asistente,
) -> None:
    asistente_valido.dar_de_baja()
    asistente_repo.guardar(asistente_valido)

    cmd = AsignarTurnoComando(
        turno_id="turno-102",
        laboratorio_id="LAB-A",
        asistente_id=asistente_valido.id,
        inicio=datetime(2026, 11, 24, 8, 0),
        fin=datetime(2026, 11, 24, 10, 0),
    )
    with pytest.raises(AsistenteInactivoError):
        use_case.ejecutar(cmd)


def test_extension_error_cuando_hay_traslape_en_mismo_laboratorio(
    use_case: AsignarTurnoUseCase,
    asistente_repo: MemoriaAsistenteRepository,
    turno_repo: MemoriaTurnoRepository,
    asistente_valido: Asistente,
) -> None:
    asistente_repo.guardar(asistente_valido)

    # Turno existente de 08:00 a 11:00
    turno_existente = Turno(
        id_="turno-previo",
        laboratorio_id="LAB-A",
        asistente_id=asistente_valido.id,
        franja=FranjaHoraria(
            datetime(2026, 11, 24, 8, 0),
            datetime(2026, 11, 24, 11, 0),
        ),
    )
    turno_repo.guardar(turno_existente)

    # Intento de nuevo turno de 10:00 a 12:00 (colisiona de 10 a 11)
    cmd = AsignarTurnoComando(
        turno_id="turno-conflicto",
        laboratorio_id="LAB-A",
        asistente_id=asistente_valido.id,
        inicio=datetime(2026, 11, 24, 10, 0),
        fin=datetime(2026, 11, 24, 12, 0),
    )
    with pytest.raises(TraslapeTurnoError) as exc_info:
        use_case.ejecutar(cmd)
    assert "turno-previo" in str(exc_info.value)


def test_extension_error_cuando_hay_traslape_en_campus_o_lab_distintos(
    use_case: AsignarTurnoUseCase,
    asistente_repo: MemoriaAsistenteRepository,
    turno_repo: MemoriaTurnoRepository,
    asistente_valido: Asistente,
) -> None:
    """Regla explícita: no traslape aunque sean de laboratorios distintos y en campus distintos."""
    asistente_repo.guardar(asistente_valido)

    # Turno existente en Campus San Carlos
    turno_sc = Turno(
        id_="turno-sc",
        laboratorio_id="LAB-CAMPUS-SAN-CARLOS",
        asistente_id=asistente_valido.id,
        franja=FranjaHoraria(
            datetime(2026, 11, 24, 9, 0),
            datetime(2026, 11, 24, 12, 0),
        ),
    )
    turno_repo.guardar(turno_sc)

    # Intento de nuevo turno en Campus Cartago
    cmd = AsignarTurnoComando(
        turno_id="turno-cartago",
        laboratorio_id="LAB-CAMPUS-CARTAGO",
        asistente_id=asistente_valido.id,
        inicio=datetime(2026, 11, 24, 11, 0),
        fin=datetime(2026, 11, 24, 14, 0),
    )
    with pytest.raises(TraslapeTurnoError):
        use_case.ejecutar(cmd)


def test_extension_error_cuando_supera_tope_semanal_de_becas(
    use_case: AsignarTurnoUseCase,
    asistente_repo: MemoriaAsistenteRepository,
    turno_repo: MemoriaTurnoRepository,
    asistente_valido: Asistente,
) -> None:
    """Regla: Tope semanal es de 10h. Ya tiene 8h. Intentar asignar 3h (total 11h) debe fallar."""
    asistente_repo.guardar(asistente_valido)

    # Turno existente de 8 horas el lunes 24
    turno_existente = Turno(
        id_="turno-8h",
        laboratorio_id="LAB-A",
        asistente_id=asistente_valido.id,
        franja=FranjaHoraria(
            datetime(2026, 11, 24, 8, 0),
            datetime(2026, 11, 24, 16, 0),
        ),
    )
    turno_repo.guardar(turno_existente)

    # Intento de turno de 3 horas el mismo día o misma semana
    cmd = AsignarTurnoComando(
        turno_id="turno-exceso",
        laboratorio_id="LAB-A",
        asistente_id=asistente_valido.id,
        inicio=datetime(2026, 11, 24, 16, 0),
        fin=datetime(2026, 11, 24, 19, 0),
        consentimiento_asistente=True,
    )
    with pytest.raises(TopeHorasExcedidoError) as exc_info:
        use_case.ejecutar(cmd)
    assert "superaría el tope semanal" in str(exc_info.value)


def test_extension_error_fuera_de_disponibilidad_sin_consentimiento(
    use_case: AsignarTurnoUseCase,
    asistente_repo: MemoriaAsistenteRepository,
    asistente_valido: Asistente,
) -> None:
    """Regla: Asistente sólo declaró disponible lunes. Intentar martes sin consentimiento falla."""
    asistente_repo.guardar(asistente_valido)

    # Martes 25 de noviembre
    cmd = AsignarTurnoComando(
        turno_id="turno-martes",
        laboratorio_id="LAB-A",
        asistente_id=asistente_valido.id,
        inicio=datetime(2026, 11, 25, 8, 0),
        fin=datetime(2026, 11, 25, 10, 0),
        consentimiento_asistente=False,
    )
    with pytest.raises(DisponibilidadInvalidaError):
        use_case.ejecutar(cmd)


def test_extension_exito_fuera_de_disponibilidad_con_consentimiento_explicito(
    use_case: AsignarTurnoUseCase,
    asistente_repo: MemoriaAsistenteRepository,
    asistente_valido: Asistente,
) -> None:
    """Regla: Salvo que el propio asistente lo acepte (consentimiento_asistente=True)."""
    asistente_repo.guardar(asistente_valido)

    cmd = AsignarTurnoComando(
        turno_id="turno-martes-aceptado",
        laboratorio_id="LAB-A",
        asistente_id=asistente_valido.id,
        inicio=datetime(2026, 11, 25, 8, 0),
        fin=datetime(2026, 11, 25, 10, 0),
        consentimiento_asistente=True,
    )
    respuesta = use_case.ejecutar(cmd)
    assert respuesta.turno_id == "turno-martes-aceptado"
    assert respuesta.duracion_horas == 2.0


# ---------------------------------------------------------------------------
# PRUEBAS DE INVARIANTES EN CONSTRUCTORES (EVITAR MODELO ANÉMICO)
# ---------------------------------------------------------------------------

def test_invariante_turno_no_puede_crearse_sin_asistente() -> None:
    """Regla: No existen turnos sin asistente responsable."""
    franja = FranjaHoraria(datetime(2026, 11, 24, 8, 0), datetime(2026, 11, 24, 10, 0))
    with pytest.raises(InvarianteError) as exc_info:
        Turno(
            id_="t-1",
            laboratorio_id="LAB-A",
            asistente_id="",  # vacío
            franja=franja,
        )
    assert "No existen turnos sin asistente" in str(exc_info.value)


def test_invariante_franja_inicio_debe_ser_anterior_a_fin() -> None:
    with pytest.raises(InvarianteError):
        FranjaHoraria(
            datetime(2026, 11, 24, 10, 0),
            datetime(2026, 11, 24, 8, 0),  # Invertido
        )


def test_invariante_asistente_tope_horas_debe_ser_positivo() -> None:
    with pytest.raises(InvarianteError):
        Asistente(
            id_="asist-invalido",
            nombre="Juan Perez",
            categoria=CategoriaAsistente.CATEGORIA_1,
            tope_horas_semanal=0,  # <= 0
            disponibilidad=[],
        )
