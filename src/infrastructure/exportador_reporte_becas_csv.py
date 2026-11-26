import io
from src.domain.entities.cierre_mes import CierreMes
from src.domain.ports.exportador_reporte_becas import ExportadorReporteBecas


class ExportadorReporteBecasCSV(ExportadorReporteBecas):
    """
    Adaptador de infraestructura que genera el archivo CSV que Becas/Planilla acepta.
    Formato estructurado con separador por comas.
    """

    def exportar(self, cierre: CierreMes) -> str:
        salida = io.StringIO()
        salida.write(f"# REPORTE MENSUAL DE ASISTENCIAS - PERIODO {cierre.mes:02d}/{cierre.anio}\n")
        salida.write(f"# FECHA DE CIERRE: {cierre.fecha_cierre.strftime('%Y-%m-%d %H:%M:%S')}\n")
        salida.write("ID_ASISTENTE,NOMBRE,CATEGORIA,HORAS_REGULARES,HORAS_RECARGO,HORAS_SOBRE_TOPE_SIN_PAGO,MONTO_TOTAL\n")

        for d in cierre.detalles:
            salida.write(
                f"{d.asistente_id},{d.nombre},{d.categoria.value},"
                f"{d.horas_regulares:.2f},{d.horas_con_recargo:.2f},"
                f"{d.horas_sobre_tope_no_pagadas:.2f},{d.monto_pago_total:.2f}\n"
            )

        salida.write(
            f"# TOTAL PLANILLA: ₡{cierre.monto_total_planilla():.2f} | "
            f"HORAS NO PAGADAS POR EXCESO: {cierre.total_horas_no_pagadas_sobre_tope():.2f}h\n"
        )
        return salida.getvalue()
