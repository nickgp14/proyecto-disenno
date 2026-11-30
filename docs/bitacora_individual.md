# A.13 Bitácoras Individuales de Trabajo

Este documento consolida el registro individual de horas, tareas y aportes realizados por ambos integrantes del equipo para el desarrollo del Sistema de Gestión de Laboratorios de la Escuela de Computación.

---

## 1. Bitácora Individual de Trabajo · Nicole Gamboa

* **Rol en el equipo:** Persona 1 — Responsable del Núcleo Ejecutable, Dominio Rico, Casos de Uso, Pruebas Unitarias y Funciones de Aptitud.

| Fecha | Horas | Tareas Realizadas y Aportes | Commits Asociados |
| :---: | :---: | :--- | :--- |
| **23/11/2026** | 4.5 h | Clonado de repositorio, creación de rama `nicole`, configuración del entorno virtual Python, `.gitignore`, estructura de capas Clean Architecture. Implementación completa del dominio rico e interactor del **CU-01 (Asignar Turno)**: validación de no traslapes globales, tope semanal y disponibilidad declarada. 11 pruebas unitarias con dobles. | `chore: estructura inicial`, `feat: implementar caso de uso 1` |
| **24/11/2026** | 3.5 h | Modelado del dominio de máquinas y reservas (**Paso 2.1**): entidades `Maquina` y `Reserva`, estados, verificación de invariante de 2 horas máximas y lógica de auto-liberación por no-show en 15 minutos. | `feat(domain): entidades Maquina, Reserva y value objects` |
| **25/11/2026** | 4.0 h | Implementación de puertos y adaptadores en memoria para máquinas y reservas (**Paso 2.2**). Orquestación del **CU-02 (Reservar Máquina)** (**Paso 2.3**): validación de lab abierto, límite de 1 reserva activa y tope de 6h semanales. | `feat(ports): repositorios e interfaces en memoria`, `feat(application): caso de uso ReservarMaquina` |
| **26/11/2026** | 4.0 h | Suite de pruebas unitarias para el Caso 2 (**Paso 2.4**) con verificación de la regla del `Clock` de 15 minutos (21 tests en total). Modelado de marcas reales y políticas de tarifas para el **CU-03 (Cerrar Mes)** (**Paso 3.1**). | `test(unit): pruebas para reservas`, `feat(domain): marcas, tarifas y cierre` |
| **27/11/2026** | 4.5 h | Implementación de puertos, repositorios en memoria y exportador de archivo para Becas (**Paso 3.2**). Desarrollo del interactor **CU-03 (Cerrar Mes)** (**Paso 3.3**) y batería de pruebas de liquidación de marcas, recargos nocturnos/fin de semana e inmutabilidad (**Paso 3.4**). 28 tests en verde. | `feat(ports): repositorios en memoria y exportador`, `feat(application): CerrarMes`, `test(unit): pruebas cierre` |
| **28/11/2026** | 3.5 h | Desarrollo de las dos **Funciones de Aptitud Arquitectónica (AST)** con pruebas de violación intencional. Creación del `README.md` estricto ($\le$ 10 líneas). Integración y sincronización de cambios de Kenni (Frontend y atributos de calidad). Elaboración de diagramas UML de clases, secuencias y justificación de patrones de diseño. | `feat(fitness): funciones de aptitud y README conciso` |
| **Total** | **24.0 h** | **Núcleo ejecutable 100% probado (32 tests pasando), arquitectura blindada y documentación técnica.** | — |

---

## 2. Bitácora Individual de Trabajo · Kenni González Blandón

* **Rol en el equipo:** Persona 2 — Responsable de la Especificación de Casos de Uso, Diseño de Base de Datos, Arquitectura, Atributos de Calidad, Trazabilidad y Frontend/UX-UI.

| Fecha | Horas | Tareas Realizadas y Aportes | Commits Asociados |
| :---: | :---: | :--- | :--- |
| **26/11/2026** | 4.5 h | Revisión del enunciado y elaboración de los contratos del **CU-01 (Asignar Turno), CU-02 (Reservar Máquina) y CU-03 (Cerrar Mes)**. Diseño inicial y corrección del esquema de base de datos. | `a4bb96b` (casos de uso), `53c0351` (esquema SQL), `bb548f6` (corrección SQL) |
| **27/11/2026** | 5.0 h | Definición de los **Atributos de Calidad (QA-01, QA-02 y QA-03)** y restricciones tecnológicas. Desarrollo del frontend, pantallas por rol, datos de demostración y justificación UX/UI mediante las heurísticas de Nielsen y leyes de UX. | `f99d6d7`, `c60b6e2`, `f7a2114`, `b095737` (calidad), `77d8c99` (UX/UI), `b347cb7` (frontend), `b2d0f54` (datos demo) |
| **28/11/2026** | 4.0 h | Elaboración de los tres **ADR**, documentación de requerimientos, contexto y alcance, arquitectura y componentes. Actualización de los contratos de los casos de uso y del modelo relacional para PostgreSQL 14, con su diagrama entidad-relación y script DDL. | `5bb4b8c` (ADR), `0c26243` (base de datos), `abc9ec0` (arquitectura y casos de uso), `1eb9eed` (componentes y alcance) |
| **29/11/2026** | 4.5 h | Elaboración de la **Matriz de Trazabilidad (A.11)** y revisión de la relación entre requerimientos, contratos, clases y pruebas. Ajuste de la documentación de diseño, evaluación grupal y README. | `2cccfe1` (base de datos y trazabilidad) |
| **30/11/2026** | 4.0 h | Actualización de la documentación de **Arquitectura, Atributos de Calidad y Casos de Uso**. Ajustes en componentes, diseño UX/UI, evaluación grupal y diseño de base de datos. Consolidación de la entrega final. | `af0f362`, `5920c8d` (arquitectura, calidad y casos de uso), `756d536` (componentes, UX/UI y evaluación) |
| **Total** | **22.0 h** | **Especificación de casos de uso, diseño arquitectónico y relacional, frontend y documentación de diseño.** | — |
