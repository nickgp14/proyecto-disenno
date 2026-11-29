# A.15 Diseño de Base de Datos

El modelo relacional utiliza PostgreSQL 14 y cubre los cuatro pilares del sistema. Se conserva el diseño de 27 tablas del repositorio, ajustando el DDL al motor exigido. La persistencia corresponde al diseño previsto; el núcleo ejecutable utiliza repositorios en memoria y la interfaz no requiere conexión a la base de datos.

## Organización del modelo

| Área | Entidades principales | Propósito |
| :--- | :--- | :--- |
| Reclutamiento e identidad | persona, estudiante, coordinador_soporte, campus, laboratorio, semestre, convocatoria, postulacion, disponibilidad, preferencia_laboratorio, entrevista, asistente, tope_asistente | Identidad, contexto institucional, selección y vigencia de asistentes y sus topes. |
| Horarios y máquinas | turno, asignacion_turno, oferta_turno, marca_asistencia, maquina, indisponibilidad_maquina, reserva | Asignaciones, cambios, marcas, disponibilidad de máquinas y reservas. |
| Tarifas y cierre mensual | tarifa_categoria, parametro_recargo, cierre_mensual, detalle_cierre, tramo_cierre, aviso_exceso, constancia_error_cierre | Parámetros vigentes, detalle del cálculo histórico, archivo, comunicación de exceso y constancia de errores. |

## Diagrama entidad-relación

**Vista relacional · 28/11/2026.** Se presenta en tres subdiagramas del mismo modelo para facilitar la lectura. PK: clave primaria; FK: clave foránea; UK: clave única. Las relaciones muestran las cardinalidades físicas del esquema; una FK nullable permite cero o un padre. La línea continua indica relación identificadora y la discontinua no identificadora. Las entidades compartidas se repiten con su clave; los atributos mostrados son las llaves y una selección de campos relevantes. El DDL contiene la definición completa.

### Diagrama de vista de la base de datos

![alt text](<Diagrama de base-1.png>)

### Reclutamiento e identidad

```mermaid
erDiagram
    PERSONA {
        varchar id PK
        text nombre
    }
    ESTUDIANTE {
        varchar persona_id PK, FK
    }
    COORDINADOR_SOPORTE {
        varchar persona_id PK, FK
    }
    CAMPUS {
        varchar id PK
        text nombre
    }
    LABORATORIO {
        varchar id PK
        varchar campus_id FK
        text nombre
        varchar coordinador_id FK
    }
    SEMESTRE {
        varchar id PK
        date inicio
        date fin
    }
    CONVOCATORIA {
        varchar id PK
        varchar semestre_id FK, UK
        timestamp abierta_en
        varchar abierta_por FK
    }
    POSTULACION {
        varchar id PK
        varchar convocatoria_id FK
        varchar estudiante_id FK
        varchar estado
        timestamp decidida_en
        varchar decidida_por FK
    }
    DISPONIBILIDAD {
        varchar id PK
        varchar postulacion_id FK
        timestamp inicio
        timestamp fin
    }
    PREFERENCIA_LABORATORIO {
        varchar postulacion_id PK, FK
        varchar laboratorio_id PK, FK
    }
    ENTREVISTA {
        varchar id PK
        varchar postulacion_id FK
        timestamp citada_para
        timestamp realizada_en
        varchar entrevistador_id FK
        text resultado
    }
    ASISTENTE {
        varchar id PK
        varchar postulacion_id FK, UK
        varchar categoria
        timestamp fin_actividad
        varchar motivo_fin
        varchar finalizada_por FK
    }
    TOPE_ASISTENTE {
        varchar id PK
        varchar asistente_id FK
        timestamp vigente_desde
        timestamp vigente_hasta
        decimal horas
        varchar registrado_por FK
    }
    PERSONA ||--o| ESTUDIANTE : "persona_id"
    PERSONA ||--o| COORDINADOR_SOPORTE : "persona_id"
    CAMPUS ||..o{ LABORATORIO : "campus_id"
    PERSONA ||..o{ LABORATORIO : "coordinador_id"
    SEMESTRE ||..o| CONVOCATORIA : "semestre_id"
    COORDINADOR_SOPORTE ||..o{ CONVOCATORIA : "abierta_por"
    CONVOCATORIA ||..o{ POSTULACION : "convocatoria_id"
    ESTUDIANTE ||..o{ POSTULACION : "estudiante_id"
    COORDINADOR_SOPORTE |o..o{ POSTULACION : "decidida_por"
    POSTULACION ||..o{ DISPONIBILIDAD : "postulacion_id"
    POSTULACION ||--o{ PREFERENCIA_LABORATORIO : "postulacion_id"
    LABORATORIO ||--o{ PREFERENCIA_LABORATORIO : "laboratorio_id"
    POSTULACION ||..o{ ENTREVISTA : "postulacion_id"
    PERSONA |o..o{ ENTREVISTA : "entrevistador_id"
    POSTULACION ||..o| ASISTENTE : "postulacion_id"
    PERSONA |o..o{ ASISTENTE : "finalizada_por"
    ASISTENTE ||..o{ TOPE_ASISTENTE : "asistente_id"
    COORDINADOR_SOPORTE ||..o{ TOPE_ASISTENTE : "registrado_por"
```

### Horarios y uso de máquinas

```mermaid
erDiagram
    TURNO {
        varchar id PK
        varchar laboratorio_id FK
        timestamp inicio
        timestamp fin
        timestamp no_cubierto_detectado_en
        varchar no_cubierto_avisado_a FK
    }
    ASIGNACION_TURNO {
        varchar id PK
        varchar turno_id FK
        varchar asistente_id FK
        timestamp asignada_en
        timestamp finalizada_en
        varchar motivo_fin
        varchar consentimiento_por FK
        varchar vacante_avisada_a FK
    }
    OFERTA_TURNO {
        varchar id PK
        varchar asignacion_origen_id FK
        timestamp ofrecida_en
        varchar tomada_por FK
        timestamp tomada_en
        varchar estado
        varchar decidida_por FK
    }
    MARCA_ASISTENCIA {
        varchar id PK
        varchar asignacion_id FK
        varchar tipo
        timestamp instante
    }
    MAQUINA {
        varchar id PK
        varchar laboratorio_id FK
        varchar estado
    }
    INDISPONIBILIDAD_MAQUINA {
        varchar id PK
        varchar maquina_id FK
        timestamp inicio
        timestamp fin
        varchar registrada_por FK
        varchar restablecida_por FK
    }
    RESERVA {
        varchar id PK
        varchar estudiante_id FK
        varchar maquina_id FK
        timestamp inicio
        timestamp fin
        varchar estado
    }
    LABORATORIO {
        varchar id PK
    }
    PERSONA {
        varchar id PK
    }
    ASISTENTE {
        varchar id PK
    }
    ESTUDIANTE {
        varchar persona_id PK, FK
    }
    LABORATORIO ||..o{ TURNO : "laboratorio_id"
    PERSONA |o..o{ TURNO : "no_cubierto_avisado_a"
    TURNO ||..o{ ASIGNACION_TURNO : "turno_id"
    ASISTENTE ||..o{ ASIGNACION_TURNO : "asistente_id"
    ESTUDIANTE |o..o{ ASIGNACION_TURNO : "consentimiento_por"
    PERSONA |o..o{ ASIGNACION_TURNO : "vacante_avisada_a"
    ASIGNACION_TURNO ||..o{ OFERTA_TURNO : "asignacion_origen_id"
    ASISTENTE |o..o{ OFERTA_TURNO : "tomada_por"
    PERSONA |o..o{ OFERTA_TURNO : "decidida_por"
    ASIGNACION_TURNO ||..o{ MARCA_ASISTENCIA : "asignacion_id"
    LABORATORIO ||..o{ MAQUINA : "laboratorio_id"
    MAQUINA ||..o{ INDISPONIBILIDAD_MAQUINA : "maquina_id"
    PERSONA ||..o{ INDISPONIBILIDAD_MAQUINA : "registrada_por"
    PERSONA |o..o{ INDISPONIBILIDAD_MAQUINA : "restablecida_por"
    ESTUDIANTE ||..o{ RESERVA : "estudiante_id"
    MAQUINA ||..o{ RESERVA : "maquina_id"
```

### Tarifas y cierre mensual

```mermaid
erDiagram
    TARIFA_CATEGORIA {
        varchar id PK
        varchar categoria
        timestamp vigente_desde
        timestamp vigente_hasta
        varchar registrada_por FK
    }
    PARAMETRO_RECARGO {
        varchar id PK
        timestamp vigente_desde UK
        timestamp vigente_hasta
        decimal porcentaje
        varchar registrado_por FK
    }
    CIERRE_MENSUAL {
        varchar id PK
        date periodo UK
        timestamp cerrado_en
        bytea archivo
    }
    DETALLE_CIERRE {
        varchar id PK
        varchar cierre_id FK
        varchar asistente_id FK
        decimal horas_reales
        decimal horas_pagables
        decimal horas_excedentes
    }
    TRAMO_CIERRE {
        varchar id PK
        varchar detalle_id FK
        varchar marca_entrada_id FK
        varchar marca_salida_id FK
        timestamp inicio
        timestamp fin
        date semana_inicio
    }
    AVISO_EXCESO {
        varchar detalle_id PK, FK
        varchar destinatario_id FK
        timestamp informado_en
    }
    CONSTANCIA_ERROR_CIERRE {
        varchar id PK
        varchar cierre_id FK
        timestamp registrada_en
        varchar registrada_por FK
        text descripcion
    }
    COORDINADOR_SOPORTE {
        varchar persona_id PK, FK
    }
    ASISTENTE {
        varchar id PK
    }
    MARCA_ASISTENCIA {
        varchar id PK
    }
    PERSONA {
        varchar id PK
    }
    COORDINADOR_SOPORTE ||..o{ TARIFA_CATEGORIA : "registrada_por"
    COORDINADOR_SOPORTE ||..o{ PARAMETRO_RECARGO : "registrado_por"
    CIERRE_MENSUAL ||..o{ DETALLE_CIERRE : "cierre_id"
    ASISTENTE ||..o{ DETALLE_CIERRE : "asistente_id"
    DETALLE_CIERRE ||..o{ TRAMO_CIERRE : "detalle_id"
    MARCA_ASISTENCIA ||..o{ TRAMO_CIERRE : "marca_entrada_id"
    MARCA_ASISTENCIA ||..o{ TRAMO_CIERRE : "marca_salida_id"
    DETALLE_CIERRE ||--o| AVISO_EXCESO : "detalle_id"
    COORDINADOR_SOPORTE ||..o{ AVISO_EXCESO : "destinatario_id"
    CIERRE_MENSUAL ||..o{ CONSTANCIA_ERROR_CIERRE : "cierre_id"
    PERSONA ||..o{ CONSTANCIA_ERROR_CIERRE : "registrada_por"
```

## Restricciones e integridad

| Regla | Diseño de persistencia |
| :--- | :--- |
| Integridad referencial | PK y FK para asociar personas, laboratorios, asistentes, máquinas, turnos y cierres. |
| Turnos y ofertas | Intervalos válidos; índice único parcial para una asignación vigente por turno y una oferta vigente por asignación. El turno recién asignado requiere un responsable; puede quedar vacante después de una renuncia o baja. |
| Reservas | Duración máxima de 2 h mediante CHECK de intervalo; índice único parcial para una reserva activa por estudiante; estados y fechas coherentes, incluida la liberación a partir de los 15 minutos. |
| Tarifas y topes | Valores no negativos de tarifas/recargo, tope positivo y períodos de vigencia válidos. El recargo se guarda como fracción (0.20 = 20 %). |
| Cierre | Período único, detalle único por asistente, horas reales = horas pagables + excedentes, parámetros y marcas de origen conservados en tramos; archivo asociado al cierre. Los avisos y constancias se registran por separado del resultado inmutable. |

Las reglas que involucran varias filas (traslapes, acumulados semanales, cobertura, permisos, vigencias sin solapamiento, coherencia entre marcas y asignaciones, inmutabilidad de cierres y notificaciones) requieren validación mediante el dominio y las transacciones de los adaptadores de persistencia. No están garantizadas únicamente por las restricciones del DDL. En concurrencia, la verificación y escritura deben formar parte de una misma operación consistente; ante conflicto, no se confirma una asignación, reserva o cierre inválido. Los índices de consulta apoyan QA-01 y las transacciones apoyan QA-02; las metas se evalúan por separado.

## Correspondencia con el núcleo ejecutable

| Modelo de dominio | Persistencia prevista |
| :--- | :--- |
| Asistente | asistente, tope_asistente, disponibilidad |
| Turno | turno + asignacion_turno vigente |
| Maquina | maquina; historial en indisponibilidad_maquina |
| Reserva | reserva; el laboratorio se obtiene mediante maquina |
| MarcaAsistencia | marcas de ENTRADA y SALIDA vinculadas a una asignación; el adaptador las reúne en un intervalo real. |
| PoliticaTarifas | tarifa_categoria, parametro_recargo |
| CierreMes y DetallePagoAsistente | cierre_mensual, detalle_cierre y tramo_cierre |

FranjaHoraria y los estados se representan mediante columnas y restricciones; los puertos del dominio no dependen de estos nombres ni de SQL. El archivo de cierre conserva el resultado histórico y la comunicación externa está sujeta al formato institucional.