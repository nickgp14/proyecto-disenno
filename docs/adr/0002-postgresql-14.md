# A.6 — 0002 · Utilizar PostgreSQL 14

**Estado:** Aceptado como restricción del enunciado; integración prevista.  
**Fecha:** 2026-11-28.

## Contexto

R-01, R-03 y R-04 obligan a utilizar PostgreSQL 14 en infraestructura institucional con software libre. QA-01 y QA-02 requieren consultas eficientes y consistencia ante operaciones concurrentes.

## Decisión

Utilizamos PostgreSQL 14 como persistencia relacional. Los adaptadores implementarán los puertos de repositorios sin introducir dependencias del motor en el dominio. Se definen PK, FK, restricciones, índices y transacciones para conservar integridad de turnos, reservas y cierres.

## Alternativas descartadas

- SQL Server u otro motor: no cumple la restricción institucional.
- Almacenamiento en memoria como persistencia final: no conserva los registros ante reinicios; se utiliza como doble de prueba.

## Consecuencias

- Permite asegurar integridad referencial, unicidad y consistencia transaccional.
- Deben diseñarse transacciones y tratamiento de conflictos para reglas que involucran varias filas.
- Requiere administración, respaldos y medición de carga en el TEC; no se exige conectar la maqueta al motor en esta entrega.
