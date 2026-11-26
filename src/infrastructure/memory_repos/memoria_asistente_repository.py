from typing import Dict, List, Optional
from src.domain.entities.asistente import Asistente
from src.domain.ports.asistente_repository import AsistenteRepository


class MemoriaAsistenteRepository(AsistenteRepository):
    """Implementación en memoria (Test Double) para AsistenteRepository."""

    def __init__(self) -> None:
        self._asistentes: Dict[str, Asistente] = {}

    def obtener_por_id(self, asistente_id: str) -> Optional[Asistente]:
        return self._asistentes.get(asistente_id)

    def guardar(self, asistente: Asistente) -> None:
        self._asistentes[asistente.id] = asistente

    def obtener_todos(self) -> List[Asistente]:
        return list(self._asistentes.values())

    def limpiar(self) -> None:
        """Helper para reiniciar el estado en pruebas."""
        self._asistentes.clear()
