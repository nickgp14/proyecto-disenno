from typing import Any
from src.domain.exceptions.exceptions import InvarianteError
from src.domain.value_objects.categoria import CategoriaAsistente


class PoliticaTarifas:
    """
    Value Object inmutable que modela las tarifas por categoría y recargos.
    Permite absorber los cambios semestrales que realiza Coordinación de Soporte.
    Atributos estrictamente privados con invariantes protegidas.
    """

    def __init__(
        self,
        tarifa_cat_1: float,
        tarifa_cat_2: float,
        porcentaje_recargo: float,
    ) -> None:
        if tarifa_cat_1 <= 0:
            raise InvarianteError("La tarifa para Categoría 1 debe ser mayor a 0.")
        if tarifa_cat_2 <= 0:
            raise InvarianteError("La tarifa para Categoría 2 debe ser mayor a 0.")
        if porcentaje_recargo < 0:
            raise InvarianteError("El porcentaje de recargo no puede ser negativo.")

        self._tarifa_cat_1: float = float(tarifa_cat_1)
        self._tarifa_cat_2: float = float(tarifa_cat_2)
        self._porcentaje_recargo: float = float(porcentaje_recargo)

    @property
    def tarifa_cat_1(self) -> float:
        return self._tarifa_cat_1

    @property
    def tarifa_cat_2(self) -> float:
        return self._tarifa_cat_2

    @property
    def porcentaje_recargo(self) -> float:
        return self._porcentaje_recargo

    def obtener_tarifa_base(self, categoria: CategoriaAsistente) -> float:
        if categoria == CategoriaAsistente.CATEGORIA_1:
            return self._tarifa_cat_1
        elif categoria == CategoriaAsistente.CATEGORIA_2:
            return self._tarifa_cat_2
        raise InvarianteError(f"Categoría de asistente desconocida: {categoria}")

    def obtener_tarifa_con_recargo(self, categoria: CategoriaAsistente) -> float:
        base = self.obtener_tarifa_base(categoria)
        return base * (1.0 + self._porcentaje_recargo)

    def __eq__(self, other: Any) -> bool:
        if not isinstance(other, PoliticaTarifas):
            return False
        return (
            self._tarifa_cat_1 == other.tarifa_cat_1
            and self._tarifa_cat_2 == other.tarifa_cat_2
            and self._porcentaje_recargo == other.porcentaje_recargo
        )

    def __repr__(self) -> str:
        return (
            f"PoliticaTarifas(Cat1={self._tarifa_cat_1}, "
            f"Cat2={self._tarifa_cat_2}, Recargo={self._porcentaje_recargo * 100:.1f}%)"
        )
