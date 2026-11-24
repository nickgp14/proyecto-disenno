from typing import List
from src.domain.exceptions.exceptions import InvarianteError
from src.domain.value_objects.categoria import CategoriaAsistente
from src.domain.value_objects.franja_horaria import FranjaHoraria


class Asistente:
    """
    Entidad Asistente Estudiantil.
    Invariantes:
    - ID y nombre no vacíos.
    - Categoría válida asignada por Coordinación.
    - Tope semanal de horas fijado por Becas > 0.
    Atributos estrictamente privados con invariantes protegidas.
    """

    def __init__(
        self,
        id_: str,
        nombre: str,
        categoria: CategoriaAsistente,
        tope_horas_semanal: float,
        disponibilidad: List[FranjaHoraria],
        activo: bool = True,
    ) -> None:
        if not id_ or not id_.strip():
            raise InvarianteError("El ID del asistente no puede estar vacío.")
        if not nombre or not nombre.strip():
            raise InvarianteError("El nombre del asistente no puede estar vacío.")
        if not isinstance(categoria, CategoriaAsistente):
            raise InvarianteError("La categoría debe ser una instancia de CategoriaAsistente.")
        if tope_horas_semanal <= 0:
            raise InvarianteError("El tope de horas semanal de beca debe ser mayor a 0.")
        if not isinstance(disponibilidad, list):
            raise InvarianteError("La disponibilidad debe ser una lista de FranjaHoraria.")

        self._id: str = id_.strip()
        self._nombre: str = nombre.strip()
        self._categoria: CategoriaAsistente = categoria
        self._tope_horas_semanal: float = float(tope_horas_semanal)
        self._disponibilidad: List[FranjaHoraria] = list(disponibilidad)
        self._activo: bool = bool(activo)

    @property
    def id(self) -> str:
        return self._id

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def categoria(self) -> CategoriaAsistente:
        return self._categoria

    @property
    def tope_horas_semanal(self) -> float:
        return self._tope_horas_semanal

    @property
    def activo(self) -> bool:
        return self._activo

    @property
    def disponibilidad(self) -> List[FranjaHoraria]:
        return list(self._disponibilidad)

    def esta_activo(self) -> bool:
        return self._activo

    def dar_de_baja(self) -> None:
        """Da de baja al asistente (por parte de Coordinación de Soporte)."""
        self._activo = False

    def renunciar(self) -> None:
        """Registra la renuncia voluntaria del asistente."""
        self._activo = False

    def actualizar_tope_horas(self, nuevo_tope: float) -> None:
        """Becas puede corregir el tope semanal."""
        if nuevo_tope <= 0:
            raise InvarianteError("El nuevo tope semanal debe ser mayor a 0.")
        self._tope_horas_semanal = float(nuevo_tope)

    def esta_disponible_en(self, franja: FranjaHoraria) -> bool:
        """
        Regla de negocio: Determina si el bloque solicitado está contenido en alguno
        de los bloques que el estudiante declaró como disponibles al postularse.
        """
        return any(franja.esta_contenida_en(bloque) for bloque in self._disponibilidad)

    def supera_tope_semanal(self, horas_actuales: float, horas_adicionales: float) -> bool:
        """Regla de negocio: Verifica si asignar estas horas excede el tope semanal permitido."""
        return (horas_actuales + horas_adicionales) > self._tope_horas_semanal
