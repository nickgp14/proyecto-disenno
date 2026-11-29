# A.6 — 0001 · Utilizar Clean Architecture

**Estado:** Propuesto (estilo aplicado en el núcleo).  
**Fecha:** 2026-11-28.

## Contexto

QA-03 y R-05 requieren aislar las reglas de negocio de dependencias externas y facilitar pruebas con dobles y cambios de tarifas. QA-01 y QA-02 requieren controlar el costo y fallos de infraestructura.

## Decisión

Utilizamos Clean Architecture con Ports & Adapters: presentación, aplicación, dominio e infraestructura. Los interactores dependen de puertos y reciben sus implementaciones mediante inyección de dependencias. Las entidades y Value Objects encapsulan invariantes; la política de tarifas recibe parámetros configurables.

## Alternativas descartadas

- Reglas en controladores o SQL: acoplan el negocio a detalles técnicos y dificultan pruebas aisladas.
- Dependencias directas de infraestructura desde el dominio: incumplen R-05 y dificultan sustituir adaptadores.

## Consecuencias

- Facilita pruebas con repositorios en memoria y FakeClock, así como cambios de parámetros de pago.
- Introduce contratos, DTO y mapeo entre capas que se deben mantener coherentes.
- La regla de dependencia se revisa con funciones de aptitud; desempeño y disponibilidad requieren medición aparte.
