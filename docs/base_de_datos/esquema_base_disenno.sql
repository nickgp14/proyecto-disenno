-- IC-6821, persona 2: diseño físico declarativo para SQL Server 2022 (T-SQL).
-- Destino: esquema vacío de pruebas; no es una migración del código existente.
-- No crea BD, roles, extensiones, funciones, triggers ni datos de ejemplo.
-- Reglas entre filas, autoridad, transiciones e inmutabilidad: modelo_relacional.md.
-- DATETIME2(6) representa fecha y hora sin zona horaria, con precisión de microsegundos.
-- Identificadores: NVARCHAR(200); valores de catálogo: NVARCHAR(32).
-- Los valores numéricos se almacenan como DECIMAL(28,10), con precisión finita.
-- Se usa una intercalación binaria en identificadores y códigos para distinguir mayúsculas.
-- Seleccionar una base de datos con el esquema vacío antes de ejecutar.

-- Opciones requeridas por SQL Server para los índices filtrados.
SET ANSI_NULLS ON;
SET ANSI_PADDING ON;
SET ANSI_WARNINGS ON;
SET ARITHABORT ON;
SET CONCAT_NULL_YIELDS_NULL ON;
SET QUOTED_IDENTIFIER ON;
SET NUMERIC_ROUNDABORT OFF;

-- La categoría se restringe mediante CHECK en cada columna que la utiliza.

CREATE TABLE dbo.persona (
    id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL PRIMARY KEY CHECK (LTRIM(RTRIM(id)) <> N''),
    nombre nvarchar(max) NOT NULL CHECK (LTRIM(RTRIM(nombre)) <> N'')
);

CREATE TABLE dbo.estudiante (
    persona_id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL PRIMARY KEY REFERENCES dbo.persona(id)
);

CREATE TABLE dbo.coordinador_soporte (
    persona_id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL PRIMARY KEY REFERENCES dbo.persona(id)
);

CREATE TABLE dbo.campus (
    id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL PRIMARY KEY CHECK (LTRIM(RTRIM(id)) <> N''),
    nombre nvarchar(max) NOT NULL CHECK (LTRIM(RTRIM(nombre)) <> N'')
);

CREATE TABLE dbo.laboratorio (
    id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL PRIMARY KEY CHECK (LTRIM(RTRIM(id)) <> N''),
    campus_id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.campus(id),
    nombre nvarchar(max) NOT NULL CHECK (LTRIM(RTRIM(nombre)) <> N''),
    coordinador_id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.persona(id)
);

CREATE TABLE dbo.semestre (
    id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL PRIMARY KEY CHECK (LTRIM(RTRIM(id)) <> N''),
    inicio date NOT NULL,
    fin date NOT NULL,
    CHECK (inicio < fin)
);

CREATE TABLE dbo.convocatoria (
    id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL PRIMARY KEY CHECK (LTRIM(RTRIM(id)) <> N''),
    semestre_id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL UNIQUE REFERENCES dbo.semestre(id),
    abierta_en datetime2(6) NOT NULL,
    abierta_por nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.coordinador_soporte(persona_id)
);

CREATE TABLE dbo.postulacion (
    id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL PRIMARY KEY CHECK (LTRIM(RTRIM(id)) <> N''),
    convocatoria_id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.convocatoria(id),
    estudiante_id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.estudiante(persona_id),
    estado nvarchar(32) COLLATE Latin1_General_100_BIN2 NOT NULL CHECK (estado IN (N'PENDIENTE', N'ADMITIDA', N'RECHAZADA')),
    decidida_en datetime2(6) NULL,
    decidida_por nvarchar(200) COLLATE Latin1_General_100_BIN2 NULL REFERENCES dbo.coordinador_soporte(persona_id),
    CHECK ((estado = N'PENDIENTE' AND decidida_en IS NULL AND decidida_por IS NULL)
        OR (estado IN (N'ADMITIDA', N'RECHAZADA') AND decidida_en IS NOT NULL AND decidida_por IS NOT NULL))
);

CREATE TABLE dbo.disponibilidad (
    id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL PRIMARY KEY CHECK (LTRIM(RTRIM(id)) <> N''),
    postulacion_id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.postulacion(id),
    inicio datetime2(6) NOT NULL,
    fin datetime2(6) NOT NULL,
    CHECK (inicio < fin)
);

CREATE TABLE dbo.preferencia_laboratorio (
    postulacion_id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.postulacion(id),
    laboratorio_id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.laboratorio(id),
    PRIMARY KEY (postulacion_id, laboratorio_id)
);

CREATE TABLE dbo.entrevista (
    id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL PRIMARY KEY CHECK (LTRIM(RTRIM(id)) <> N''),
    postulacion_id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.postulacion(id),
    citada_para datetime2(6) NOT NULL,
    realizada_en datetime2(6) NULL,
    entrevistador_id nvarchar(200) COLLATE Latin1_General_100_BIN2 NULL REFERENCES dbo.persona(id),
    resultado nvarchar(max) NULL CHECK (resultado IS NULL OR LTRIM(RTRIM(resultado)) <> N''),
    CHECK ((realizada_en IS NULL AND resultado IS NULL)
        OR (realizada_en IS NOT NULL AND resultado IS NOT NULL AND entrevistador_id IS NOT NULL))
);

CREATE TABLE dbo.asistente (
    id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL PRIMARY KEY CHECK (LTRIM(RTRIM(id)) <> N''),
    postulacion_id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL UNIQUE REFERENCES dbo.postulacion(id),
    categoria nvarchar(32) COLLATE Latin1_General_100_BIN2 NOT NULL CHECK (categoria IN (N'CATEGORIA_1', N'CATEGORIA_2')),
    fin_actividad datetime2(6) NULL,
    motivo_fin nvarchar(32) COLLATE Latin1_General_100_BIN2 NULL CHECK (motivo_fin IN (N'RENUNCIA', N'BAJA')),
    finalizada_por nvarchar(200) COLLATE Latin1_General_100_BIN2 NULL REFERENCES dbo.persona(id),
    CHECK ((fin_actividad IS NULL AND motivo_fin IS NULL AND finalizada_por IS NULL)
        OR (fin_actividad IS NOT NULL AND motivo_fin IS NOT NULL AND finalizada_por IS NOT NULL))
);

CREATE TABLE dbo.tope_asistente (
    id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL PRIMARY KEY CHECK (LTRIM(RTRIM(id)) <> N''),
    asistente_id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.asistente(id),
    vigente_desde datetime2(6) NOT NULL,
    vigente_hasta datetime2(6) NULL,
    horas decimal(28,10) NOT NULL CHECK (horas > 0),
    registrado_por nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.coordinador_soporte(persona_id),
    UNIQUE (asistente_id, vigente_desde),
    CHECK (vigente_hasta IS NULL OR vigente_desde < vigente_hasta)
);

CREATE TABLE dbo.turno (
    id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL PRIMARY KEY CHECK (LTRIM(RTRIM(id)) <> N''),
    laboratorio_id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.laboratorio(id),
    inicio datetime2(6) NOT NULL,
    fin datetime2(6) NOT NULL,
    no_cubierto_detectado_en datetime2(6) NULL,
    no_cubierto_avisado_en datetime2(6) NULL,
    no_cubierto_avisado_a nvarchar(200) COLLATE Latin1_General_100_BIN2 NULL REFERENCES dbo.persona(id),
    CHECK (inicio < fin),
    CHECK (no_cubierto_detectado_en IS NULL OR no_cubierto_detectado_en >= fin),
    CHECK ((no_cubierto_avisado_en IS NULL AND no_cubierto_avisado_a IS NULL)
        OR (no_cubierto_detectado_en IS NOT NULL AND no_cubierto_avisado_en IS NOT NULL
            AND no_cubierto_avisado_en >= no_cubierto_detectado_en
            AND no_cubierto_avisado_a IS NOT NULL))
);

CREATE TABLE dbo.asignacion_turno (
    id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL PRIMARY KEY CHECK (LTRIM(RTRIM(id)) <> N''),
    turno_id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.turno(id),
    asistente_id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.asistente(id),
    asignada_en datetime2(6) NOT NULL,
    finalizada_en datetime2(6) NULL,
    motivo_fin nvarchar(32) COLLATE Latin1_General_100_BIN2 NULL CHECK (motivo_fin IN (N'CAMBIO', N'RENUNCIA', N'BAJA')),
    consentimiento_en datetime2(6) NULL,
    consentimiento_por nvarchar(200) COLLATE Latin1_General_100_BIN2 NULL REFERENCES dbo.estudiante(persona_id),
    vacante_avisada_en datetime2(6) NULL,
    vacante_avisada_a nvarchar(200) COLLATE Latin1_General_100_BIN2 NULL REFERENCES dbo.persona(id),
    CHECK ((finalizada_en IS NULL AND motivo_fin IS NULL)
        OR (finalizada_en IS NOT NULL AND finalizada_en >= asignada_en AND motivo_fin IS NOT NULL)),
    CHECK ((consentimiento_en IS NULL AND consentimiento_por IS NULL)
        OR (consentimiento_en IS NOT NULL AND consentimiento_por IS NOT NULL)),
    CHECK ((vacante_avisada_en IS NULL AND vacante_avisada_a IS NULL)
        OR (finalizada_en IS NOT NULL AND motivo_fin IN (N'RENUNCIA', N'BAJA') AND vacante_avisada_en IS NOT NULL
            AND vacante_avisada_en >= finalizada_en AND vacante_avisada_a IS NOT NULL))
);

-- Máximo una responsabilidad vigente; la existencia de una al asignar es una regla cruzada.
CREATE UNIQUE INDEX uq_asignacion_vigente ON dbo.asignacion_turno (turno_id)
    WHERE finalizada_en IS NULL;

CREATE TABLE dbo.oferta_turno (
    id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL PRIMARY KEY CHECK (LTRIM(RTRIM(id)) <> N''),
    asignacion_origen_id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.asignacion_turno(id),
    ofrecida_en datetime2(6) NOT NULL,
    tomada_por nvarchar(200) COLLATE Latin1_General_100_BIN2 NULL REFERENCES dbo.asistente(id),
    tomada_en datetime2(6) NULL,
    estado nvarchar(32) COLLATE Latin1_General_100_BIN2 NOT NULL CHECK (estado IN (N'ABIERTA', N'TOMADA', N'APROBADA', N'RECHAZADA', N'VENCIDA', N'RETIRADA')),
    decidida_por nvarchar(200) COLLATE Latin1_General_100_BIN2 NULL REFERENCES dbo.persona(id),
    decidida_en datetime2(6) NULL,
    CHECK ((estado IN (N'ABIERTA', N'VENCIDA', N'RETIRADA') AND tomada_por IS NULL AND tomada_en IS NULL)
        OR (estado IN (N'TOMADA', N'APROBADA', N'RECHAZADA') AND tomada_por IS NOT NULL AND tomada_en IS NOT NULL)),
    CHECK ((estado IN (N'APROBADA', N'RECHAZADA') AND decidida_por IS NOT NULL AND decidida_en IS NOT NULL)
        OR (estado NOT IN (N'APROBADA', N'RECHAZADA') AND decidida_por IS NULL AND decidida_en IS NULL)),
    CHECK (tomada_en IS NULL OR tomada_en >= ofrecida_en),
    CHECK (decidida_en IS NULL OR decidida_en >= tomada_en)
);

CREATE UNIQUE INDEX uq_oferta_vigente ON dbo.oferta_turno (asignacion_origen_id)
    WHERE estado IN (N'ABIERTA', N'TOMADA');

CREATE TABLE dbo.marca_asistencia (
    id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL PRIMARY KEY CHECK (LTRIM(RTRIM(id)) <> N''),
    asignacion_id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.asignacion_turno(id),
    tipo nvarchar(32) COLLATE Latin1_General_100_BIN2 NOT NULL CHECK (tipo IN (N'ENTRADA', N'SALIDA')),
    instante datetime2(6) NOT NULL
);

CREATE TABLE dbo.maquina (
    id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL PRIMARY KEY CHECK (LTRIM(RTRIM(id)) <> N''),
    laboratorio_id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.laboratorio(id),
    estado nvarchar(32) COLLATE Latin1_General_100_BIN2 NOT NULL CHECK (estado IN (N'EN_SERVICIO', N'FUERA_DE_SERVICIO'))
);

CREATE TABLE dbo.indisponibilidad_maquina (
    id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL PRIMARY KEY CHECK (LTRIM(RTRIM(id)) <> N''),
    maquina_id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.maquina(id),
    inicio datetime2(6) NOT NULL,
    fin datetime2(6) NULL,
    registrada_por nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.persona(id),
    restablecida_por nvarchar(200) COLLATE Latin1_General_100_BIN2 NULL REFERENCES dbo.persona(id),
    CHECK ((fin IS NULL AND restablecida_por IS NULL)
        OR (fin IS NOT NULL AND inicio < fin AND restablecida_por IS NOT NULL))
);

CREATE UNIQUE INDEX uq_indisponibilidad_abierta ON dbo.indisponibilidad_maquina (maquina_id)
    WHERE fin IS NULL;

CREATE TABLE dbo.reserva (
    id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL PRIMARY KEY CHECK (LTRIM(RTRIM(id)) <> N''),
    estudiante_id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.estudiante(persona_id),
    maquina_id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.maquina(id),
    inicio datetime2(6) NOT NULL,
    fin datetime2(6) NOT NULL,
    estado nvarchar(32) COLLATE Latin1_General_100_BIN2 NOT NULL CHECK (estado IN (N'ACTIVA', N'COMPLETADA', N'CANCELADA', N'LIBERADA_POR_NO_SHOW')),
    llegada_en datetime2(6) NULL,
    fin_uso_en datetime2(6) NULL,
    cancelada_en datetime2(6) NULL,
    motivo_cancelacion nvarchar(32) COLLATE Latin1_General_100_BIN2 NULL CHECK (motivo_cancelacion IN (N'DANIO_MAQUINA', N'CAIDA_TURNO')),
    liberada_en datetime2(6) NULL,
    avisado_en datetime2(6) NULL,
    CHECK (inicio < fin),
    CHECK (DATEDIFF_BIG(MICROSECOND, inicio, fin) <= 7200000000),
    CHECK (fin_uso_en IS NULL OR (llegada_en IS NOT NULL AND llegada_en < fin_uso_en)),
    CHECK (estado <> N'COMPLETADA' OR (llegada_en IS NOT NULL AND fin_uso_en IS NOT NULL)),
    CHECK ((estado = N'CANCELADA' AND cancelada_en IS NOT NULL AND motivo_cancelacion IS NOT NULL)
        OR (estado <> N'CANCELADA' AND cancelada_en IS NULL AND motivo_cancelacion IS NULL)),
    CHECK ((estado = N'LIBERADA_POR_NO_SHOW' AND liberada_en IS NOT NULL AND llegada_en IS NULL)
        OR (estado <> N'LIBERADA_POR_NO_SHOW' AND liberada_en IS NULL))
);

CREATE UNIQUE INDEX uq_reserva_activa_estudiante ON dbo.reserva (estudiante_id)
    WHERE estado = N'ACTIVA';

CREATE TABLE dbo.tarifa_categoria (
    id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL PRIMARY KEY CHECK (LTRIM(RTRIM(id)) <> N''),
    categoria nvarchar(32) COLLATE Latin1_General_100_BIN2 NOT NULL CHECK (categoria IN (N'CATEGORIA_1', N'CATEGORIA_2')),
    vigente_desde datetime2(6) NOT NULL,
    vigente_hasta datetime2(6) NULL,
    tarifa_hora decimal(28,10) NOT NULL CHECK (tarifa_hora >= 0),
    registrada_por nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.coordinador_soporte(persona_id),
    UNIQUE (categoria, vigente_desde),
    CHECK (vigente_hasta IS NULL OR vigente_desde < vigente_hasta)
);

CREATE TABLE dbo.parametro_recargo (
    id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL PRIMARY KEY CHECK (LTRIM(RTRIM(id)) <> N''),
    vigente_desde datetime2(6) NOT NULL UNIQUE,
    vigente_hasta datetime2(6) NULL,
    porcentaje decimal(28,10) NOT NULL CHECK (porcentaje >= 0),
    registrado_por nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.coordinador_soporte(persona_id),
    CHECK (vigente_hasta IS NULL OR vigente_desde < vigente_hasta)
);

CREATE TABLE dbo.cierre_mensual (
    id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL PRIMARY KEY CHECK (LTRIM(RTRIM(id)) <> N''),
    periodo date NOT NULL UNIQUE,
    cerrado_en datetime2(6) NOT NULL,
    archivo varbinary(max) NOT NULL,
    formato_archivo nvarchar(max) NOT NULL CHECK (LTRIM(RTRIM(formato_archivo)) <> N''),
    CHECK (DAY(periodo) = 1)
);

CREATE TABLE dbo.detalle_cierre (
    id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL PRIMARY KEY CHECK (LTRIM(RTRIM(id)) <> N''),
    cierre_id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.cierre_mensual(id),
    asistente_id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.asistente(id),
    horas_reales decimal(28,10) NOT NULL CHECK (horas_reales >= 0),
    horas_pagables decimal(28,10) NOT NULL CHECK (horas_pagables >= 0),
    horas_excedentes decimal(28,10) NOT NULL CHECK (horas_excedentes >= 0),
    monto_total decimal(28,10) NOT NULL CHECK (monto_total >= 0),
    UNIQUE (cierre_id, asistente_id),
    CHECK (horas_reales = horas_pagables + horas_excedentes)
);

-- Instantánea del cálculo: explica el cierre sin depender de parámetros actuales.
CREATE TABLE dbo.tramo_cierre (
    id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL PRIMARY KEY CHECK (LTRIM(RTRIM(id)) <> N''),
    detalle_id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.detalle_cierre(id),
    marca_entrada_id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.marca_asistencia(id),
    marca_salida_id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.marca_asistencia(id),
    inicio datetime2(6) NOT NULL,
    fin datetime2(6) NOT NULL,
    semana_inicio date NOT NULL,
    inicio_turno_aplicado datetime2(6) NOT NULL,
    categoria_aplicada nvarchar(32) COLLATE Latin1_General_100_BIN2 NOT NULL CHECK (categoria_aplicada IN (N'CATEGORIA_1', N'CATEGORIA_2')),
    tope_aplicado decimal(28,10) NOT NULL CHECK (tope_aplicado > 0),
    tarifa_aplicada decimal(28,10) NOT NULL CHECK (tarifa_aplicada >= 0),
    porcentaje_aplicado decimal(28,10) NOT NULL CHECK (porcentaje_aplicado >= 0),
    es_nocturno bit NOT NULL,
    es_fin_semana bit NOT NULL,
    horas_reales decimal(28,10) NOT NULL CHECK (horas_reales > 0),
    horas_pagables decimal(28,10) NOT NULL CHECK (horas_pagables >= 0),
    horas_excedentes decimal(28,10) NOT NULL CHECK (horas_excedentes >= 0),
    monto decimal(28,10) NOT NULL CHECK (monto >= 0),
    CHECK (inicio < fin),
    CHECK (marca_entrada_id <> marca_salida_id),
    CHECK (horas_reales = horas_pagables + horas_excedentes)
);

-- Aviso específico del exceso; mutable hasta informar, separado del cierre inmutable.
CREATE TABLE dbo.aviso_exceso (
    detalle_id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL PRIMARY KEY REFERENCES dbo.detalle_cierre(id),
    destinatario_id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.coordinador_soporte(persona_id),
    informado_en datetime2(6) NULL
);

CREATE TABLE dbo.constancia_error_cierre (
    id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL PRIMARY KEY CHECK (LTRIM(RTRIM(id)) <> N''),
    cierre_id nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.cierre_mensual(id),
    registrada_en datetime2(6) NOT NULL,
    registrada_por nvarchar(200) COLLATE Latin1_General_100_BIN2 NOT NULL REFERENCES dbo.persona(id),
    descripcion nvarchar(max) NOT NULL CHECK (LTRIM(RTRIM(descripcion)) <> N'')
);

-- Índices de consulta; PK/UNIQUE ya tienen sus propios índices.
CREATE INDEX ix_turno_laboratorio_franja ON dbo.turno (laboratorio_id, inicio, fin);
CREATE INDEX ix_asignacion_asistente_turno ON dbo.asignacion_turno (asistente_id, turno_id);
CREATE INDEX ix_oferta_estado_fecha ON dbo.oferta_turno (estado, ofrecida_en);
CREATE INDEX ix_marca_asignacion_instante ON dbo.marca_asistencia (asignacion_id, instante);
CREATE INDEX ix_reserva_estudiante_franja ON dbo.reserva (estudiante_id, inicio, fin);
CREATE INDEX ix_reserva_maquina_franja ON dbo.reserva (maquina_id, inicio, fin);
CREATE INDEX ix_indisponibilidad_maquina_franja ON dbo.indisponibilidad_maquina (maquina_id, inicio, fin);
CREATE INDEX ix_detalle_asistente_cierre ON dbo.detalle_cierre (asistente_id, cierre_id);
CREATE INDEX ix_tramo_detalle_semana ON dbo.tramo_cierre (detalle_id, semana_inicio);
CREATE INDEX ix_tramo_semana ON dbo.tramo_cierre (semana_inicio);
