
# Sistema de laboratorios — Escuela de Computación
Requiere Python 3.10+; ejecutar desde la raíz del repositorio.
Crear entorno: `python -m venv .venv` (si corresponde, usar `python3` o `py`).
Activar en PowerShell: `.\.venv\Scripts\Activate.ps1`; en Linux/macOS: `source .venv/bin/activate`.
Instalar dependencias: `python -m pip install -r requirements.txt`.
Ejecutar pruebas: `python -B -m pytest -v -p no:cacheprovider`.
Solo unitarias: añadir `tests/unit`; solo aptitud: añadir `tests/fitness` al comando anterior.
Maqueta sin servidor: abrir `src/presentation/index.html` en el navegador.
Estado de contratos, pruebas y pendientes de integración: [A.11 Trazabilidad](docs/trazabilidad.md).
