import ast
from pathlib import Path
from typing import List
import pytest

RUTA_RAIZ = Path(__file__).resolve().parent.parent.parent
RUTA_DOMINIO = RUTA_RAIZ / "src" / "domain"
RUTA_ENTIDADES = RUTA_DOMINIO / "entities"


# ===========================================================================
# FUNCIÓN DE APTITUD 1: REGLA DE DEPENDENCIAS LIMPIAS (CLEAN ARCHITECTURE)
# ===========================================================================

def verificar_dependencias_capa_dominio(ruta_directorio: Path) -> List[str]:
    """
    Función de Aptitud Arquitectónica 1:
    Verifica mediante análisis estático de AST (Abstract Syntax Tree) que ningún
    archivo dentro del paquete 'domain' importe nada de 'application',
    'infrastructure' ni 'presentation'.
    El dominio debe ser 100% puro y no conocer capas externas.
    """
    modulos_prohibidos = [
        "src.application", "application",
        "src.infrastructure", "infrastructure",
        "src.presentation", "presentation"
    ]
    violaciones = []

    for archivo in ruta_directorio.rglob("*.py"):
        if archivo.name == "__init__.py":
            continue
        arbol = ast.parse(archivo.read_text(encoding="utf-8"), filename=str(archivo))
        for nodo in ast.walk(arbol):
            # Analizar imports tipo: import src.infrastructure...
            if isinstance(nodo, ast.Import):
                for alias in nodo.names:
                    if any(alias.name.startswith(p) for p in modulos_prohibidos):
                        violaciones.append(
                            f"Violación en {archivo.name}: import prohibido '{alias.name}' (línea {nodo.lineno})"
                        )
            # Analizar imports tipo: from src.infrastructure import ...
            elif isinstance(nodo, ast.ImportFrom) and nodo.module:
                if any(nodo.module.startswith(p) for p in modulos_prohibidos):
                    violaciones.append(
                        f"Violación en {archivo.name}: import prohibido 'from {nodo.module}' (línea {nodo.lineno})"
                    )
    return violaciones


def test_fitness_regla_dependencia_capas_dominio() -> None:
    """Verifica que el código real del proyecto cumpla estrictamente la regla de Clean Architecture."""
    violaciones = verificar_dependencias_capa_dominio(RUTA_DOMINIO)
    assert (
        len(violaciones) == 0
    ), f"Se encontraron violaciones a la regla de dependencia de Clean Architecture:\n" + "\n".join(violaciones)


def test_fitness_regla_dependencia_detecta_violacion_a_proposito(tmp_path: Path) -> None:
    """
    Prueba trampa intencional exigida por la rúbrica:
    Le planta un archivo con una violación a propósito en el dominio y exige que falle el build.
    """
    archivo_trampa = tmp_path / "entidad_con_violacion.py"
    archivo_trampa.write_text(
        "from src.infrastructure.memory_repos.memoria_turno_repository import MemoriaTurnoRepository\n"
        "class EntidadIlegal:\n"
        "    pass\n",
        encoding="utf-8"
    )

    violaciones = verificar_dependencias_capa_dominio(tmp_path)
    assert len(violaciones) > 0, "La función de aptitud falló en detectar la violación intencional."
    assert "src.infrastructure" in violaciones[0]


# ===========================================================================
# FUNCIÓN DE APTITUD 2: ENCAPSULAMIENTO DEL MODELO DE DOMINIO RICO
# ===========================================================================

def verificar_encapsulamiento_entidades(ruta_directorio: Path) -> List[str]:
    """
    Función de Aptitud Arquitectónica 2:
    Verifica que las entidades del dominio no sean modelos anémicos:
    1. Todos los atributos de instancia en __init__ deben ser privados (iniciar con '_').
    2. No deben exponerse mutadores anémicos tipo 'set_campo'.
    """
    violaciones = []

    for archivo in ruta_directorio.glob("*.py"):
        if archivo.name == "__init__.py":
            continue
        arbol = ast.parse(archivo.read_text(encoding="utf-8"), filename=str(archivo))
        for nodo in ast.walk(arbol):
            if isinstance(nodo, ast.ClassDef):
                for item in nodo.body:
                    # Inspeccionar asignaciones en el constructor __init__
                    if isinstance(item, ast.FunctionDef) and item.name == "__init__":
                        for sub_nodo in ast.walk(item):
                            if isinstance(sub_nodo, ast.Assign):
                                for target in sub_nodo.targets:
                                    if (
                                        isinstance(target, ast.Attribute)
                                        and isinstance(target.value, ast.Name)
                                        and target.value.id == "self"
                                    ):
                                        if not target.attr.startswith("_"):
                                            violaciones.append(
                                                f"Violación en {archivo.name} ({nodo.name}): "
                                                f"atributo público '{target.attr}' en constructor. "
                                                f"Debe ser privado (ej: '_{target.attr}') para evitar modelo anémico."
                                            )
                    # Detectar métodos setter anémicos
                    elif isinstance(item, ast.FunctionDef) and item.name.startswith("set_"):
                        violaciones.append(
                            f"Violación en {archivo.name} ({nodo.name}): método setter anémico '{item.name}'. "
                            f"El dominio rico debe encapsular comportamiento de negocio, no simples setters."
                        )
    return violaciones


def test_fitness_encapsulamiento_entidades_dominio_rico() -> None:
    """Verifica que todas las entidades del proyecto cumplan con el encapsulamiento estricto."""
    violaciones = verificar_encapsulamiento_entidades(RUTA_ENTIDADES)
    assert (
        len(violaciones) == 0
    ), f"Se encontraron violaciones de modelo anémico / falta de encapsulamiento:\n" + "\n".join(violaciones)


def test_fitness_encapsulamiento_detecta_violacion_a_proposito(tmp_path: Path) -> None:
    """
    Prueba trampa intencional exigida por la rúbrica:
    Le planta una clase anémica con atributos públicos y setters mutadores a propósito,
    y exige que la función de aptitud la detecte y falle.
    """
    archivo_trampa = tmp_path / "modelo_anemico.py"
    archivo_trampa.write_text(
        "class ModeloAnemico:\n"
        "    def __init__(self, nombre: str):\n"
        "        self.nombre = nombre  # Violación: atributo público sin guion bajo\n"
        "    def set_nombre(self, nuevo_nombre: str):\n"
        "        self.nombre = nuevo_nombre  # Violación: setter anémico\n",
        encoding="utf-8"
    )

    violaciones = verificar_encapsulamiento_entidades(tmp_path)
    assert len(violaciones) >= 2, "La función de aptitud falló en detectar las violaciones de modelo anémico."
    assert any("atributo público 'nombre'" in v for v in violaciones)
    assert any("método setter anémico 'set_nombre'" in v for v in violaciones)
