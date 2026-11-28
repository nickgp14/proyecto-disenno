# A.3 Atributos de calidad

Sistema de laboratorios de la Escuela de Computación.

Los escenarios de calidad responden a la necesidad de mantener un servicio rápido y disponible durante matrícula y finales de semestre, así como facilitar cambios en las tarifas sin afectar los cierres históricos.

## Restricciones relacionadas

- **R-01:** PostgreSQL 14.
- **R-02:** Contenedores Linux.
- **R-03:** Infraestructura del TEC, sin nube externa.
- **R-04:** Software de código abierto, sin licencias de pago.
- **R-05:** Dependencias externas mediante interfaces inyectadas; dominio independiente de la red, archivos y reloj. Pruebas unitarias con dobles, sin base de datos real.

Las medidas cuantitativas y condiciones de ensayo son metas propuestas de diseño, pendientes de validación. El enunciado no establece valores numéricos de rendimiento o disponibilidad.

## QA-01 Desempeño

**Prioridad:** importancia alta, dificultad alta.

| Componente | Escenario |
| --- | --- |
| Fuente | Estudiantes de la Escuela de Computación. |
| Estímulo | Solicitan reservar una máquina (CU-02) bajo demanda concurrente. |
| Artefacto | Flujo completo de reserva, desde la interfaz hasta la persistencia. |
| Entorno | Matrícula o finales de semestre, reproducidos mediante el piloto de carga. |
| Respuesta | Confirma una reserva válida o comunica el rechazo correspondiente, sin omitir validaciones. |
| Medida de respuesta | Percentil 95 (p95) ≤ 2 s para CU-02, desde el envío del cliente hasta la respuesta completa. Registrar los errores y solicitudes sin respuesta al vencer 5 s como fallos, sin contarlos como respuestas rápidas. |

**Verificación:** medir las latencias, los resultados y los fallos del CU-02; cotejar las reservas confirmadas. CU-01 aporta carga y se registra por separado.

## QA-02 Fiabilidad y disponibilidad

**Prioridad:** importancia alta, dificultad alta.

| Componente | Escenario |
| --- | --- |
| Fuente | Estudiantes y coordinadores. |
| Estímulo | Solicitan operaciones durante alta demanda o el cierre mensual. |
| Artefacto | Aplicación desplegada, PostgreSQL y dependencias institucionales. |
| Entorno | Piloto de carga; repetir iniciando CU-03 al minuto 10. |
| Respuesta | Atiende solicitudes sin perder ni duplicar registros confirmados. Informa fallos sin omitir identificación, validaciones ni confirmar cierres parciales. |
| Medida de respuesta | Disponibilidad ≥ 99,5 % por ventana: 100 × respuestas correctas dentro de 5 s / solicitudes emitidas. Las aceptaciones válidas y rechazos legítimos cuentan como correctos; los errores técnicos, vencimientos y respuestas incorrectas son fallos. Cero pérdidas, duplicados o cierres parciales confirmados. |

**Verificación:** registrar resultados por caso de uso, comprobar integridad y medir recuperación tras fallos de dependencias.

## QA-03 Mantenibilidad y capacidad de prueba

**Prioridad:** importancia alta, dificultad media.

| Componente | Escenario |
| --- | --- |
| Fuente | Coordinación de Soporte. |
| Estímulo | Cambia una tarifa por categoría o el porcentaje de recargo, sin cambiar la fórmula. |
| Artefacto | PoliticaTarifas, CerrarMesUseCase, CierreMes y puertos externos. |
| Entorno | Pruebas con dobles, sin BD ni red, con un mes cerrado y datos de un mes posterior. |
| Respuesta | Aplica los nuevos valores al cierre futuro y conserva los resultados y el archivo histórico. |
| Medida de respuesta | Cero cambios en el código del interactor o entidades al variar los valores; pruebas pertinentes correctas; cálculo nuevo conforme al esperado y cero diferencias en el cierre anterior y su archivo. |

**Verificación:** modificar parámetros, ejecutar CU-03 con dobles y comparar los resultados nuevos con el cálculo esperado y una copia del cierre anterior.

## Piloto de carga QA-01 y QA-02

- Entorno objetivo: contenedores Linux y PostgreSQL 14.
- Duración: 5 min de calentamiento y 30 min de medición.
- Carga: 20 reservas y 5 asignaciones por minuto, con ráfagas de hasta 10 solicitudes concurrentes, sin reintentos.
- Datos sintéticos con solicitudes válidas y conflictos; repetir con carga compartida representativa acordada con el TEC.
- Ensayos adicionales: duplicar la carga durante 5 min e interrumpir cada dependencia necesaria durante 60 s, una a la vez. Medir recuperación e integridad; no exigir el 99,5 % durante la caída forzada.

## Relación con la arquitectura

- **ADR 0001 — Clean Architecture:** separación de responsabilidades, parámetros y dependencias inyectadas; facilita QA-03.
- **ADR 0002 — PostgreSQL 14:** persistencia y consistencia transaccional, necesarias para QA-01 y QA-02.
- **ADR 0003 — Contenedores Linux del TEC:** entorno de ejecución institucional para verificar QA-01 y QA-02.

La concurrencia y las dependencias externas deben verificarse en el despliegue. Los contenedores y las pruebas con dobles no acreditan rendimiento ni disponibilidad operativos. Ninguna meta se declara cumplida sin medición o prueba correspondiente.

## Referencias

- Enunciado del proyecto, entregables A.3 y B; contratos CU-01, CU-02 y CU-03.
- Apuntes de IC-6821: `Revision_Diseno_Software_Parte_II.pdf` (pp. 31–36, escenarios de calidad y prioridad); `02_De_requerimientos_al_disenno.pdf` (pp. 11–16, dependencias y separación de responsabilidades).
