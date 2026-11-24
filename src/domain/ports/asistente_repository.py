from abc import ABC, abstractmethod
from typing import Optional
from src.domain.entities.asistente import Asistente


class AsistenteRepository(ABC):
    """Puerto para la persistencia y consulta de asistentes estudiantiles."""

    @abstractmethod
    def obtener_por_id(self, asistente_id: str) -> Optional[Asistente]:
        """Recupera un asistente por su identificador único."""
        pass

    @abstractmethod
    def guardar(self, asistente: Asistente) -> None:
        """Persiste o actualiza el estado de un asistente."""
        pass
