from abc import ABC, abstractmethod
from typing import List, Optional
from src.domain.entities.maquina import Maquina


class MaquinaRepository(ABC):
    """Puerto para la persistencia y consulta de máquinas de laboratorio."""

    @abstractmethod
    def guardar(self, maquina: Maquina) -> None:
        """Guarda o actualiza una máquina."""
        pass

    @abstractmethod
    def obtener_por_id(self, maquina_id: str) -> Optional[Maquina]:
        """Recupera una máquina por su identificador único."""
        pass

    @abstractmethod
    def obtener_por_laboratorio(self, laboratorio_id: str) -> List[Maquina]:
        """Obtiene todas las máquinas pertenecientes a un laboratorio."""
        pass
