from collections import defaultdict
from typing import Dict, List, Tuple

from src.application.cerrar_mes.cerrar_mes_dto import (
    CerrarMesComando,
    CerrarMesRespuesta,
)
from src.domain.entities.cierre_mes import CierreMes
from src.domain.entities.marca_asistencia import MarcaAsistencia
from src.domain.exceptions.exceptions import (
    MesYaCerradoError,
    PeriodoCierreInvalidoError,
)
from src.domain.ports.asistente_repository import AsistenteRepository
from src.domain.ports.cierre_mes_repository import CierreMesRepository
from src.domain.ports.clock import Clock
from src.domain.ports.exportador_reporte_becas import ExportadorReporteBecas
from src.domain.ports.marca_repository import MarcaRepository
from src.domain.value_objects.detalle_pago_asistente import DetallePagoAsistente


class CerrarMesUseCase:
    """
    Caso de Uso: Cerrar el mes, calculando el pago de cada asistente y generando el archivo para Becas.

    Implementa de punta a punta las reglas de negocio:
    1. Un mes cerrado no se vuelve a calcular ni se corrige (regla de inmutabilidad estricta).
    2. Consolida las horas efectivamente trabajadas según las marcas reales de entrada y salida
       (con el celular), no lo que decía el horario.
    3. La tarifa base depende de la categoría asignada al asistente (Cat 1 o Cat 2).
    4. Horas con recargo: turnos que inician a las 18:00 o después, y las de sábados y domingos.
    5. Horas trabajadas por encima del tope semanal fijado por Becas no se pagan ($0),
       pero quedan registradas e informadas para la Coordinación de Soporte.
    6. Genera el archivo que Becas/Planilla acepta mediante el exportador de reportes.
    """

    def __init__(
        self,
        cierre_repo: CierreMesRepository,
        marca_repo: MarcaRepository,
        asistente_repo: AsistenteRepository,
        exportador_becas: ExportadorReporteBecas,
        clock: Clock,
    ) -> None:
        self._cierre_repo: CierreMesRepository = cierre_repo
        self._marca_repo: MarcaRepository = marca_repo
        self._asistente_repo: AsistenteRepository = asistente_repo
        self._exportador_becas: ExportadorReporteBecas = exportador_becas
        self._clock: Clock = clock

    def ejecutar(self, comando: CerrarMesComando) -> CerrarMesRespuesta:
        # 1. Validar rango de mes y año
        if not (1 <= comando.mes <= 12) or comando.anio < 2020:
            raise PeriodoCierreInvalidoError(
                f"Periodo inválido para cierre: {comando.mes:02d}/{comando.anio}."
            )

        # 2. Regla de Inmutabilidad: Un mes cerrado no se vuelve a calcular ni se corrige
        if self._cierre_repo.existe_cierre_en_periodo(comando.mes, comando.anio):
            raise MesYaCerradoError(
                f"El periodo {comando.mes:02d}/{comando.anio} ya fue cerrado previamente. "
                f"Un mes cerrado no se vuelve a calcular ni se corrige en el sistema."
            )

        # 3. Recuperar todos los asistentes registrados
        asistentes = self._asistente_repo.obtener_todos()
        detalles_pago: List[DetallePagoAsistente] = []

        tarifa_politica = comando.politica_tarifas

        for asistente in asistentes:
            # Obtener marcas reales del mes para el asistente
            marcas = self._marca_repo.obtener_por_asistente_en_periodo(
                asistente_id=asistente.id,
                mes=comando.mes,
                anio=comando.anio,
            )

            # Agrupar marcas por semana calendario ISO (año, semana) para evaluar el tope semanal
            marcas_por_semana: Dict[Tuple[int, int], List[MarcaAsistencia]] = defaultdict(list)
            for m in sorted(marcas, key=lambda x: x.entrada):
                semana_key = m.entrada.isocalendar()[:2]
                marcas_por_semana[semana_key].append(m)

            horas_regulares_totales = 0.0
            horas_recargo_totales = 0.0
            horas_sobre_tope_totales = 0.0

            for semana, marcas_semana in marcas_por_semana.items():
                horas_acumuladas_semana = 0.0

                for marca in marcas_semana:
                    duracion_marca = marca.horas_trabajadas()
                    tope_semanal = asistente.tope_horas_semanal
                    aplica_recargo = marca.aplica_recargo()

                    # Caso A: Toda la marca entra dentro del tope semanal
                    if (horas_acumuladas_semana + duracion_marca) <= tope_semanal:
                        if aplica_recargo:
                            horas_recargo_totales += duracion_marca
                        else:
                            horas_regulares_totales += duracion_marca
                        horas_acumuladas_semana += duracion_marca

                    # Caso B: La marca cruza el tope semanal (parte entra, parte excede)
                    elif horas_acumuladas_semana < tope_semanal:
                        horas_pagables = tope_semanal - horas_acumuladas_semana
                        horas_excedentes = duracion_marca - horas_pagables

                        if aplica_recargo:
                            horas_recargo_totales += horas_pagables
                        else:
                            horas_regulares_totales += horas_pagables

                        # Las horas por encima del tope no se pagan
                        horas_sobre_tope_totales += horas_excedentes
                        horas_acumuladas_semana = tope_semanal

                    # Caso C: Ya se había alcanzado el tope semanal; toda la marca queda sin pagar
                    else:
                        horas_sobre_tope_totales += duracion_marca

            # 4. Calcular montos a pagar según la categoría y la política de tarifas
            tarifa_base = tarifa_politica.obtener_tarifa_base(asistente.categoria)
            tarifa_recargo = tarifa_politica.obtener_tarifa_con_recargo(asistente.categoria)

            monto_pago = (horas_regulares_totales * tarifa_base) + (horas_recargo_totales * tarifa_recargo)

            # Crear detalle del asistente
            detalle = DetallePagoAsistente(
                asistente_id=asistente.id,
                nombre=asistente.nombre,
                categoria=asistente.categoria,
                horas_regulares=horas_regulares_totales,
                horas_con_recargo=horas_recargo_totales,
                horas_sobre_tope_no_pagadas=horas_sobre_tope_totales,
                monto_pago_total=monto_pago,
            )
            detalles_pago.append(detalle)

        # 5. Crear la entidad CierreMes (inmutable)
        cierre = CierreMes(
            id_=comando.cierre_id,
            mes=comando.mes,
            anio=comando.anio,
            fecha_cierre=self._clock.now(),
            detalles=detalles_pago,
        )

        # 6. Persistir el cierre
        self._cierre_repo.guardar(cierre)

        # 7. Generar el archivo estructurado para Becas/Planilla
        contenido_archivo = self._exportador_becas.exportar(cierre)

        # 8. Retornar DTO de respuesta
        return CerrarMesRespuesta(
            cierre_id=cierre.id,
            mes=cierre.mes,
            anio=cierre.anio,
            monto_total_planilla=cierre.monto_total_planilla(),
            total_horas_sobre_tope_no_pagadas=cierre.total_horas_no_pagadas_sobre_tope(),
            detalles=cierre.detalles,
            contenido_archivo_becas=contenido_archivo,
        )
