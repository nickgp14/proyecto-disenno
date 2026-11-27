from datetime import datetime
import pytest

from src.application.cerrar_mes.cerrar_mes_dto import CerrarMesComando
from src.application.cerrar_mes.cerrar_mes_use_case import CerrarMesUseCase
from src.domain.entities.asistente import Asistente
from src.domain.entities.cierre_mes import CierreMes
from src.domain.entities.marca_asistencia import MarcaAsistencia
from src.domain.exceptions.exceptions import (
    InvarianteError,
    MesYaCerradoError,
    PeriodoCierreInvalidoError,
)
from src.domain.value_objects.categoria import CategoriaAsistente
from src.domain.value_objects.politica_tarifas import PoliticaTarifas
from src.infrastructure.exportador_reporte_becas_csv import ExportadorReporteBecasCSV
from src.infrastructure.fake_clock import FakeClock
from src.infrastructure.memory_repos.memoria_asistente_repository import (
    MemoriaAsistenteRepository,
)
from src.infrastructure.memory_repos.memoria_cierre_mes_repository import (
    MemoriaCierreMesRepository,
)
from src.infrastructure.memory_repos.memoria_marca_repository import (
    MemoriaMarcaRepository,
)


@pytest.fixture
def clock() -> FakeClock:
    # 1 de Diciembre de 2026, 08:00 AM (primer día del mes para cerrar el mes anterior: Noviembre)
    return FakeClock(datetime(2026, 12, 1, 8, 0))


@pytest.fixture
def cierre_repo() -> MemoriaCierreMesRepository:
    return MemoriaCierreMesRepository()


@pytest.fixture
def marca_repo() -> MemoriaMarcaRepository:
    return MemoriaMarcaRepository()


@pytest.fixture
def asistente_repo() -> MemoriaAsistenteRepository:
    return MemoriaAsistenteRepository()


@pytest.fixture
def exportador_becas() -> ExportadorReporteBecasCSV:
    return ExportadorReporteBecasCSV()


@pytest.fixture
def politica_tarifas_semestre() -> PoliticaTarifas:
    # Cat 1: ₡2.500/h, Cat 2: ₡3.200/h, Recargo nocturno/fin de semana: 20%
    return PoliticaTarifas(tarifa_cat_1=2500.0, tarifa_cat_2=3200.0, porcentaje_recargo=0.20)


@pytest.fixture
def use_case(
    cierre_repo: MemoriaCierreMesRepository,
    marca_repo: MemoriaMarcaRepository,
    asistente_repo: MemoriaAsistenteRepository,
    exportador_becas: ExportadorReporteBecasCSV,
    clock: FakeClock,
) -> CerrarMesUseCase:
    return CerrarMesUseCase(cierre_repo, marca_repo, asistente_repo, exportador_becas, clock)


# ---------------------------------------------------------------------------
# POSCONDICIÓN PRINCIPAL
# ---------------------------------------------------------------------------

def test_cerrar_mes_exitoso_calcula_horas_recargos_y_genera_archivo(
    use_case: CerrarMesUseCase,
    asistente_repo: MemoriaAsistenteRepository,
    marca_repo: MemoriaMarcaRepository,
    cierre_repo: MemoriaCierreMesRepository,
    politica_tarifas_semestre: PoliticaTarifas,
) -> None:
    """
    Poscondición:
    - Se consolida el mes anterior (Noviembre 2026).
    - Asistente Cat 1:
      * 4 horas regulares (lunes 08:00 a 12:00) -> 4h * 2500 = ₡10.000
      * 2 horas con recargo nocturno (lunes 18:00 a 20:00) -> 2h * (2500 * 1.20 = 3000) = ₡6.000
      * 3 horas con recargo fin de semana (sábado 09:00 a 12:00) -> 3h * 3000 = ₡9.000
      * Total esperado = ₡25.000
    - Se genera el archivo CSV que Becas acepta.
    - Se persiste el cierre inmutable.
    """
    asistente = Asistente(
        id_="asist-01",
        nombre="Kenni Gomez",
        categoria=CategoriaAsistente.CATEGORIA_1,
        tope_horas_semanal=20.0,
        disponibilidad=[],
    )
    asistente_repo.guardar(asistente)

    # Marca 1: Lunes 23 Nov 2026 de 08:00 a 12:00 (4h regulares)
    marca_repo.guardar(
        MarcaAsistencia("m-1", "asist-01", "t-1", datetime(2026, 11, 23, 8, 0), datetime(2026, 11, 23, 12, 0))
    )
    # Marca 2: Lunes 23 Nov 2026 de 18:00 a 20:00 (2h nocturnas >= 18:00)
    marca_repo.guardar(
        MarcaAsistencia("m-2", "asist-01", "t-2", datetime(2026, 11, 23, 18, 0), datetime(2026, 11, 23, 20, 0))
    )
    # Marca 3: Sábado 28 Nov 2026 de 09:00 a 12:00 (3h fin de semana)
    marca_repo.guardar(
        MarcaAsistencia("m-3", "asist-01", "t-3", datetime(2026, 11, 28, 9, 0), datetime(2026, 11, 28, 12, 0))
    )

    cmd = CerrarMesComando(
        cierre_id="cierre-2026-11",
        mes=11,
        anio=2026,
        politica_tarifas=politica_tarifas_semestre,
    )

    respuesta = use_case.ejecutar(cmd)

    assert respuesta.cierre_id == "cierre-2026-11"
    assert respuesta.mes == 11
    assert respuesta.anio == 2026
    assert respuesta.monto_total_planilla == 25000.0
    assert respuesta.total_horas_sobre_tope_no_pagadas == 0.0

    detalle = respuesta.detalles[0]
    assert detalle.horas_regulares == 4.0
    assert detalle.horas_con_recargo == 5.0  # 2h nocturnas + 3h sábado
    assert detalle.monto_pago_total == 25000.0

    # Verificar generación del archivo para Becas
    assert "# REPORTE MENSUAL DE ASISTENCIAS - PERIODO 11/2026" in respuesta.contenido_archivo_becas
    assert "asist-01,Kenni Gomez,CATEGORIA_1,4.00,5.00,0.00,25000.00" in respuesta.contenido_archivo_becas

    # Verificar persistencia en el repositorio (doble de prueba)
    cierre_guardado = cierre_repo.obtener_por_periodo(11, 2026)
    assert cierre_guardado is not None
    assert cierre_guardado.monto_total_planilla() == 25000.0


# ---------------------------------------------------------------------------
# EXTENSIONES Y REGLAS DE NEGOCIO
# ---------------------------------------------------------------------------

def test_extension_horas_sobre_tope_semanal_no_se_pagan_pero_quedan_registradas(
    use_case: CerrarMesUseCase,
    asistente_repo: MemoriaAsistenteRepository,
    marca_repo: MemoriaMarcaRepository,
    politica_tarifas_semestre: PoliticaTarifas,
) -> None:
    """
    Regla estricta del enunciado:
    Las horas trabajadas por encima del tope semanal no se pagan:
    quedan registradas y sin pagar ($0), y el coordinador de soporte tiene que saberlo.
    """
    # Asistente con tope de 10 horas semanales
    asistente = Asistente(
        id_="asist-tope",
        nombre="Nicole Perez",
        categoria=CategoriaAsistente.CATEGORIA_1,
        tope_horas_semanal=10.0,
        disponibilidad=[],
    )
    asistente_repo.guardar(asistente)

    # Marca de 8 horas regulares el lunes (acumula 8h / 10h)
    marca_repo.guardar(
        MarcaAsistencia("m-tope-1", "asist-tope", "t-1", datetime(2026, 11, 23, 8, 0), datetime(2026, 11, 23, 16, 0))
    )
    # Marca de 6 horas el martes en la misma semana (total trabajado en semana = 14h -> 4h de exceso)
    marca_repo.guardar(
        MarcaAsistencia("m-tope-2", "asist-tope", "t-2", datetime(2026, 11, 24, 8, 0), datetime(2026, 11, 24, 14, 0))
    )

    cmd = CerrarMesComando(
        cierre_id="cierre-tope-test",
        mes=11,
        anio=2026,
        politica_tarifas=politica_tarifas_semestre,
    )

    respuesta = use_case.ejecutar(cmd)

    # Se pagan solo 10 horas regulares (10h * ₡2500 = ₡25.000)
    assert respuesta.monto_total_planilla == 25000.0

    # Las 4 horas en exceso deben figurar como no pagadas
    assert respuesta.total_horas_sobre_tope_no_pagadas == 4.0

    detalle = respuesta.detalles[0]
    assert detalle.horas_regulares == 10.0
    assert detalle.horas_sobre_tope_no_pagadas == 4.0
    assert detalle.monto_pago_total == 25000.0


def test_extension_error_inmutabilidad_no_permite_recalcular_mes_cerrado(
    use_case: CerrarMesUseCase,
    politica_tarifas_semestre: PoliticaTarifas,
) -> None:
    """
    Regla estricta del enunciado:
    Un mes cerrado no se vuelve a calcular ni se corrige.
    """
    cmd = CerrarMesComando("cierre-primera-vez", 11, 2026, politica_tarifas_semestre)
    use_case.ejecutar(cmd)

    # Intento de volver a cerrar o recalcular el mismo mes
    cmd_duplicado = CerrarMesComando("cierre-segunda-vez", 11, 2026, politica_tarifas_semestre)
    with pytest.raises(MesYaCerradoError) as exc_info:
        use_case.ejecutar(cmd_duplicado)
    assert "ya fue cerrado previamente" in str(exc_info.value)


def test_extension_se_pagan_marcas_reales_no_el_horario_planificado(
    use_case: CerrarMesUseCase,
    asistente_repo: MemoriaAsistenteRepository,
    marca_repo: MemoriaMarcaRepository,
    politica_tarifas_semestre: PoliticaTarifas,
) -> None:
    """
    Regla: Lo que se registra para efectos de pago es lo que estuvo de verdad, no lo que decía el horario.
    El turno en horario decía 4 horas, pero el asistente marcó solo 2.5 horas reales con el celular.
    """
    asistente = Asistente(
        id_="asist-marcas",
        nombre="Estudiante Real",
        categoria=CategoriaAsistente.CATEGORIA_2,  # Cat 2: ₡3.200/h
        tope_horas_semanal=15.0,
        disponibilidad=[],
    )
    asistente_repo.guardar(asistente)

    # Marca real: de 08:00 a 10:30 (2.5 horas)
    marca_repo.guardar(
        MarcaAsistencia(
            "m-real",
            "asist-marcas",
            "turno-planificado-de-4h",
            datetime(2026, 11, 23, 8, 0),
            datetime(2026, 11, 23, 10, 30),
        )
    )

    cmd = CerrarMesComando("cierre-marcas-reales", 11, 2026, politica_tarifas_semestre)
    respuesta = use_case.ejecutar(cmd)

    # 2.5 horas * ₡3200 = ₡8.000 (y no 4h * ₡3200 = ₡12.800)
    assert respuesta.monto_total_planilla == 8000.0
    detalle = respuesta.detalles[0]
    assert detalle.horas_regulares == 2.5
    assert detalle.monto_pago_total == 8000.0


def test_extension_error_periodo_invalido(
    use_case: CerrarMesUseCase,
    politica_tarifas_semestre: PoliticaTarifas,
) -> None:
    # Mes 13 es inválido
    cmd = CerrarMesComando("cierre-invalido", 13, 2026, politica_tarifas_semestre)
    with pytest.raises(PeriodoCierreInvalidoError):
        use_case.ejecutar(cmd)


# ---------------------------------------------------------------------------
# PRUEBAS DE INVARIANTES EN CONSTRUCTORES
# ---------------------------------------------------------------------------

def test_invariante_marca_entrada_debe_ser_anterior_a_salida() -> None:
    with pytest.raises(InvarianteError):
        MarcaAsistencia(
            id_="m-err",
            asistente_id="asist-1",
            turno_id="t-1",
            entrada=datetime(2026, 11, 23, 10, 0),
            salida=datetime(2026, 11, 23, 8, 0),  # Invertido
        )


def test_invariante_politica_tarifas_debe_ser_positiva() -> None:
    with pytest.raises(InvarianteError):
        PoliticaTarifas(tarifa_cat_1=0, tarifa_cat_2=3000, porcentaje_recargo=0.2)
