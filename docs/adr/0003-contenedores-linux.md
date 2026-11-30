# A.6 — 0003 · Desplegar en contenedores Linux del TEC

**Estado:** Aceptado como restricción del enunciado; despliegue previsto.  
**Fecha:** 2026-11-28.

## Contexto

R-02, R-03 y R-04 establecen contenedores Linux, infraestructura del TEC y herramientas de código abierto sin licencias de pago ni nube externa. QA-01 y QA-02 requieren rapidez y disponibilidad durante matrícula y finales.

## Decisión

El sistema se desplegará en los contenedores Linux administrados por el TEC, con PostgreSQL 14 como persistencia institucional. Se separará la configuración y los datos persistentes del proceso de aplicación; las dependencias externas se integrarán por sus contratos.

## Alternativas descartadas

- Nube externa o servicios de pago: contradicen restricciones presupuestarias e institucionales.
- Despliegue fuera de contenedores Linux: no se ajusta al entorno exigido.

## Consecuencias

- Facilita reproducir el entorno de ejecución y administrar reinicios y configuración.
- Exige coordinar recursos, persistencia, respaldos y recuperación con el TEC.
- Los contenedores no garantizan disponibilidad por sí solos. QA-01 y QA-02 se verificarán mediante el piloto de carga y las pruebas de fallos de A.3.
