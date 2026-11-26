from abc import ABC, abstractmethod
from src.domain.entities.cierre_mes import CierreMes


class ExportadorReporteBecas(ABC):
    """
    Puerto para generar el archivo estructurado que la oficina de Becas/Planilla acepta.
    Desacopla el formato de exportación (CSV, TXT, etc.) del dominio del sistema.
    """

    @abstractmethod
    def exportar(self, cierre: CierreMes) -> str:
        """Genera el contenido del archivo aceptado por Becas."""
        pass
