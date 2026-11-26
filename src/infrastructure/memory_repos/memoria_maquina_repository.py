from typing import Dict, List, Optional
from src.domain.entities.maquina import Maquina
from src.domain.ports.maquina_repository import MaquinaRepository


class MemoriaMaquinaRepository(MaquinaRepository):
    """Implementación en memoria (Test Double) para MaquinaRepository."""

    def __init__(self) -> None:
        self._maquinas: Dict[str, Maquina] = {}

    def guardar(self, maquina: Maquina) -> None:
        self._maquinas[maquina.id] = maquina

    def obtener_por_id(self, maquina_id: str) -> Optional[Maquina]:
        return self._maquinas.get(maquina_id)

    def obtener_por_laboratorio(self, laboratorio_id: str) -> List[Maquina]:
        return [m for m in self._maquinas.values() if m.laboratorio_id == laboratorio_id]

    def limpiar(self) -> None:
        self._maquinas.clear()
