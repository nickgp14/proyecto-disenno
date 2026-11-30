-- A.15 Diseño de base de datos · PostgreSQL 14
-- Ejecutar en una base vacía del proyecto. Fechas y horas locales del TEC (Costa Rica).
-- Los controles entre filas se coordinan mediante transacciones en los adaptadores.

BEGIN;

-- La categoría se restringe mediante CHECK en cada columna que la utiliza.

CREATE TABLE persona (
    id varchar(200) NOT NULL PRIMARY KEY CHECK (btrim(id) <> ''),
    nombre text NOT NULL CHECK (btrim(nombre) <> '')
);

CREATE TABLE estudiante (
    persona_id varchar(200) NOT NULL PRIMARY KEY REFERENCES persona(id)
);

CREATE TABLE coordinador_soporte (
    persona_id varchar(200) NOT NULL PRIMARY KEY REFERENCES persona(id)
);

CREATE TABLE campus (
    id varchar(200) NOT NULL PRIMARY KEY CHECK (btrim(id) <> ''),
    nombre text NOT NULL CHECK (btrim(nombre) <> '')
);

CREATE TABLE laboratorio (
    id varchar(200) NOT NULL PRIMARY KEY CHECK (btrim(id) <> ''),
    campus_id varchar(200) NOT NULL REFERENCES campus(id),
    nombre text NOT NULL CHECK (btrim(nombre) <> ''),
    coordinador_id varchar(200) NOT NULL REFERENCES persona(id)
);

CREATE TABLE semestre (
    id varchar(200) NOT NULL PRIMARY KEY CHECK (btrim(id) <> ''),
    inicio date NOT NULL,
    fin date NOT NULL,
    CHECK (inicio < fin)
);

CREATE TABLE convocatoria (
    id varchar(200) NOT NULL PRIMARY KEY CHECK (btrim(id) <> ''),
    semestre_id varchar(200) NOT NULL UNIQUE REFERENCES semestre(id),
    abierta_en timestamp(6) without time zone NOT NULL,
    abierta_por varchar(200) NOT NULL REFERENCES coordinador_soporte(persona_id)
);

CREATE TABLE postulacion (
    id varchar(200) NOT NULL PRIMARY KEY CHECK (btrim(id) <> ''),
    convocatoria_id varchar(200) NOT NULL REFERENCES convocatoria(id),
    estudiante_id varchar(200) NOT NULL REFERENCES estudiante(persona_id),
    estado varchar(32) NOT NULL CHECK (estado IN ('PENDIENTE', 'ADMITIDA', 'RECHAZADA')),
    decidida_en timestamp(6) without time zone NULL,
    decidida_por varchar(200) NULL REFERENCES coordinador_soporte(persona_id),
    CHECK ((estado = 'PENDIENTE' AND decidida_en IS NULL AND decidida_por IS NULL)
        OR (estado IN ('ADMITIDA', 'RECHAZADA') AND decidida_en IS NOT NULL AND decidida_por IS NOT NULL))
);

CREATE TABLE disponibilidad (
    id varchar(200) NOT NULL PRIMARY KEY CHECK (btrim(id) <> ''),
    postulacion_id varchar(200) NOT NULL REFERENCES postulacion(id),
    inicio timestamp(6) without time zone NOT NULL,
    fin timestamp(6) without time zone NOT NULL,
    CHECK (inicio < fin)
);

CREATE TABLE preferencia_laboratorio (
    postulacion_id varchar(200) NOT NULL REFERENCES postulacion(id),
    laboratorio_id varchar(200) NOT NULL REFERENCES laboratorio(id),
    PRIMARY KEY (postulacion_id, laboratorio_id)
);

CREATE TABLE entrevista (
    id varchar(200) NOT NULL PRIMARY KEY CHECK (btrim(id) <> ''),
    postulacion_id varchar(200) NOT NULL REFERENCES postulacion(id),
    citada_para timestamp(6) without time zone NOT NULL,
    realizada_en timestamp(6) without time zone NULL,
    entrevistador_id varchar(200) NULL REFERENCES persona(id),
    resultado text NULL CHECK (resultado IS NULL OR btrim(resultado) <> ''),
    CHECK ((realizada_en IS NULL AND resultado IS NULL)
        OR (realizada_en IS NOT NULL AND resultado IS NOT NULL AND entrevistador_id IS NOT NULL))
);

CREATE TABLE asistente (
    id varchar(200) NOT NULL PRIMARY KEY CHECK (btrim(id) <> ''),
    postulacion_id varchar(200) NOT NULL UNIQUE REFERENCES postulacion(id),
    categoria varchar(32) NOT NULL CHECK (categoria IN ('CATEGORIA_1', 'CATEGORIA_2')),
    fin_actividad timestamp(6) without time zone NULL,
    motivo_fin varchar(32) NULL CHECK (motivo_fin IN ('RENUNCIA', 'BAJA')),
    finalizada_por varchar(200) NULL REFERENCES persona(id),
    CHECK ((fin_actividad IS NULL AND motivo_fin IS NULL AND finalizada_por IS NULL)
        OR (fin_actividad IS NOT NULL AND motivo_fin IS NOT NULL AND finalizada_por IS NOT NULL))
);

CREATE TABLE tope_asistente (
    id varchar(200) NOT NULL PRIMARY KEY CHECK (btrim(id) <> ''),
    asistente_id varchar(200) NOT NULL REFERENCES asistente(id),
    vigente_desde timestamp(6) without time zone NOT NULL,
    vigente_hasta timestamp(6) without time zone NULL,
    horas decimal(28,10) NOT NULL CHECK (horas > 0),
    registrado_por varchar(200) NOT NULL REFERENCES coordinador_soporte(persona_id),
    UNIQUE (asistente_id, vigente_desde),
    CHECK (vigente_hasta IS NULL OR vigente_desde < vigente_hasta)
);

CREATE TABLE turno (
    id varchar(200) NOT NULL PRIMARY KEY CHECK (btrim(id) <> ''),
    laboratorio_id varchar(200) NOT NULL REFERENCES laboratorio(id),
    inicio timestamp(6) without time zone NOT NULL,
    fin timestamp(6) without time zone NOT NULL,
    no_cubierto_detectado_en timestamp(6) without time zone NULL,
    no_cubierto_avisado_en timestamp(6) without time zone NULL,
    no_cubierto_avisado_a varchar(200) NULL REFERENCES persona(id),
    CHECK (inicio < fin),
    CHECK (no_cubierto_detectado_en IS NULL OR no_cubierto_detectado_en >= fin),
    CHECK ((no_cubierto_avisado_en IS NULL AND no_cubierto_avisado_a IS NULL)
        OR (no_cubierto_detectado_en IS NOT NULL AND no_cubierto_avisado_en IS NOT NULL
            AND no_cubierto_avisado_en >= no_cubierto_detectado_en
            AND no_cubierto_avisado_a IS NOT NULL))
);

CREATE TABLE asignacion_turno (
    id varchar(200) NOT NULL PRIMARY KEY CHECK (btrim(id) <> ''),
    turno_id varchar(200) NOT NULL REFERENCES turno(id),
    asistente_id varchar(200) NOT NULL REFERENCES asistente(id),
    asignada_en timestamp(6) without time zone NOT NULL,
    finalizada_en timestamp(6) without time zone NULL,
    motivo_fin varchar(32) NULL CHECK (motivo_fin IN ('CAMBIO', 'RENUNCIA', 'BAJA')),
    consentimiento_en timestamp(6) without time zone NULL,
    consentimiento_por varchar(200) NULL REFERENCES estudiante(persona_id),
    vacante_avisada_en timestamp(6) without time zone NULL,
    vacante_avisada_a varchar(200) NULL REFERENCES persona(id),
    CHECK ((finalizada_en IS NULL AND motivo_fin IS NULL)
        OR (finalizada_en IS NOT NULL AND finalizada_en >= asignada_en AND motivo_fin IS NOT NULL)),
    CHECK ((consentimiento_en IS NULL AND consentimiento_por IS NULL)
        OR (consentimiento_en IS NOT NULL AND consentimiento_por IS NOT NULL)),
    CHECK ((vacante_avisada_en IS NULL AND vacante_avisada_a IS NULL)
        OR (finalizada_en IS NOT NULL AND motivo_fin IN ('RENUNCIA', 'BAJA') AND vacante_avisada_en IS NOT NULL
            AND vacante_avisada_en >= finalizada_en AND vacante_avisada_a IS NOT NULL))
);

-- Máximo una responsabilidad vigente; la existencia de una al asignar es una regla cruzada.
CREATE UNIQUE INDEX uq_asignacion_vigente ON asignacion_turno (turno_id)
    WHERE finalizada_en IS NULL;

CREATE TABLE oferta_turno (
    id varchar(200) NOT NULL PRIMARY KEY CHECK (btrim(id) <> ''),
    asignacion_origen_id varchar(200) NOT NULL REFERENCES asignacion_turno(id),
    ofrecida_en timestamp(6) without time zone NOT NULL,
    tomada_por varchar(200) NULL REFERENCES asistente(id),
    tomada_en timestamp(6) without time zone NULL,
    estado varchar(32) NOT NULL CHECK (estado IN ('ABIERTA', 'TOMADA', 'APROBADA', 'RECHAZADA', 'VENCIDA', 'RETIRADA')),
    decidida_por varchar(200) NULL REFERENCES persona(id),
    decidida_en timestamp(6) without time zone NULL,
    CHECK ((estado IN ('ABIERTA', 'VENCIDA', 'RETIRADA') AND tomada_por IS NULL AND tomada_en IS NULL)
        OR (estado IN ('TOMADA', 'APROBADA', 'RECHAZADA') AND tomada_por IS NOT NULL AND tomada_en IS NOT NULL)),
    CHECK ((estado IN ('APROBADA', 'RECHAZADA') AND decidida_por IS NOT NULL AND decidida_en IS NOT NULL)
        OR (estado NOT IN ('APROBADA', 'RECHAZADA') AND decidida_por IS NULL AND decidida_en IS NULL)),
    CHECK (tomada_en IS NULL OR tomada_en >= ofrecida_en),
    CHECK (decidida_en IS NULL OR decidida_en >= tomada_en)
);

CREATE UNIQUE INDEX uq_oferta_vigente ON oferta_turno (asignacion_origen_id)
    WHERE estado IN ('ABIERTA', 'TOMADA');

CREATE TABLE marca_asistencia (
    id varchar(200) NOT NULL PRIMARY KEY CHECK (btrim(id) <> ''),
    asignacion_id varchar(200) NOT NULL REFERENCES asignacion_turno(id),
    tipo varchar(32) NOT NULL CHECK (tipo IN ('ENTRADA', 'SALIDA')),
    instante timestamp(6) without time zone NOT NULL
);

CREATE TABLE maquina (
    id varchar(200) NOT NULL PRIMARY KEY CHECK (btrim(id) <> ''),
    laboratorio_id varchar(200) NOT NULL REFERENCES laboratorio(id),
    estado varchar(32) NOT NULL CHECK (estado IN ('EN_SERVICIO', 'FUERA_DE_SERVICIO'))
);

CREATE TABLE indisponibilidad_maquina (
    id varchar(200) NOT NULL PRIMARY KEY CHECK (btrim(id) <> ''),
    maquina_id varchar(200) NOT NULL REFERENCES maquina(id),
    inicio timestamp(6) without time zone NOT NULL,
    fin timestamp(6) without time zone NULL,
    registrada_por varchar(200) NOT NULL REFERENCES persona(id),
    restablecida_por varchar(200) NULL REFERENCES persona(id),
    CHECK ((fin IS NULL AND restablecida_por IS NULL)
        OR (fin IS NOT NULL AND inicio < fin AND restablecida_por IS NOT NULL))
);

CREATE UNIQUE INDEX uq_indisponibilidad_abierta ON indisponibilidad_maquina (maquina_id)
    WHERE fin IS NULL;

CREATE TABLE reserva (
    id varchar(200) NOT NULL PRIMARY KEY CHECK (btrim(id) <> ''),
    estudiante_id varchar(200) NOT NULL REFERENCES estudiante(persona_id),
    maquina_id varchar(200) NOT NULL REFERENCES maquina(id),
    inicio timestamp(6) without time zone NOT NULL,
    fin timestamp(6) without time zone NOT NULL,
    estado varchar(32) NOT NULL CHECK (estado IN ('ACTIVA', 'COMPLETADA', 'CANCELADA', 'LIBERADA_POR_NO_SHOW')),
    llegada_en timestamp(6) without time zone NULL,
    fin_uso_en timestamp(6) without time zone NULL,
    cancelada_en timestamp(6) without time zone NULL,
    motivo_cancelacion varchar(32) NULL CHECK (motivo_cancelacion IN ('DANIO_MAQUINA', 'CAIDA_TURNO')),
    liberada_en timestamp(6) without time zone NULL,
    avisado_en timestamp(6) without time zone NULL,
    CHECK (inicio < fin),
    CHECK (fin - inicio <= INTERVAL '2 hours'),
    CHECK (fin_uso_en IS NULL OR (llegada_en IS NOT NULL AND llegada_en < fin_uso_en)),
    CHECK (estado <> 'COMPLETADA' OR (llegada_en IS NOT NULL AND fin_uso_en IS NOT NULL)),
    CHECK ((estado = 'CANCELADA' AND cancelada_en IS NOT NULL AND motivo_cancelacion IS NOT NULL)
        OR (estado <> 'CANCELADA' AND cancelada_en IS NULL AND motivo_cancelacion IS NULL)),
    CHECK ((estado = 'LIBERADA_POR_NO_SHOW' AND liberada_en IS NOT NULL AND liberada_en >= inicio + INTERVAL '15 minutes' AND llegada_en IS NULL)
        OR (estado <> 'LIBERADA_POR_NO_SHOW' AND liberada_en IS NULL))
);

CREATE UNIQUE INDEX uq_reserva_activa_estudiante ON reserva (estudiante_id)
    WHERE estado = 'ACTIVA';

CREATE TABLE tarifa_categoria (
    id varchar(200) NOT NULL PRIMARY KEY CHECK (btrim(id) <> ''),
    categoria varchar(32) NOT NULL CHECK (categoria IN ('CATEGORIA_1', 'CATEGORIA_2')),
    vigente_desde timestamp(6) without time zone NOT NULL,
    vigente_hasta timestamp(6) without time zone NULL,
    tarifa_hora decimal(28,10) NOT NULL CHECK (tarifa_hora >= 0),
    registrada_por varchar(200) NOT NULL REFERENCES coordinador_soporte(persona_id),
    UNIQUE (categoria, vigente_desde),
    CHECK (vigente_hasta IS NULL OR vigente_desde < vigente_hasta)
);

CREATE TABLE parametro_recargo (
    id varchar(200) NOT NULL PRIMARY KEY CHECK (btrim(id) <> ''),
    vigente_desde timestamp(6) without time zone NOT NULL UNIQUE,
    vigente_hasta timestamp(6) without time zone NULL,
    -- Fracción: 0.20 representa un recargo del 20 %.
    porcentaje decimal(28,10) NOT NULL CHECK (porcentaje >= 0),
    registrado_por varchar(200) NOT NULL REFERENCES coordinador_soporte(persona_id),
    CHECK (vigente_hasta IS NULL OR vigente_desde < vigente_hasta)
);

CREATE TABLE cierre_mensual (
    id varchar(200) NOT NULL PRIMARY KEY CHECK (btrim(id) <> ''),
    periodo date NOT NULL UNIQUE,
    cerrado_en timestamp(6) without time zone NOT NULL,
    archivo bytea NOT NULL,
    formato_archivo text NOT NULL CHECK (btrim(formato_archivo) <> ''),
    CHECK (EXTRACT(DAY FROM periodo) = 1)
);

CREATE TABLE detalle_cierre (
    id varchar(200) NOT NULL PRIMARY KEY CHECK (btrim(id) <> ''),
    cierre_id varchar(200) NOT NULL REFERENCES cierre_mensual(id),
    asistente_id varchar(200) NOT NULL REFERENCES asistente(id),
    horas_reales decimal(28,10) NOT NULL CHECK (horas_reales >= 0),
    horas_pagables decimal(28,10) NOT NULL CHECK (horas_pagables >= 0),
    horas_excedentes decimal(28,10) NOT NULL CHECK (horas_excedentes >= 0),
    monto_total decimal(28,10) NOT NULL CHECK (monto_total >= 0),
    UNIQUE (cierre_id, asistente_id),
    CHECK (horas_reales = horas_pagables + horas_excedentes)
);

-- Instantánea del cálculo: explica el cierre sin depender de parámetros actuales.
CREATE TABLE tramo_cierre (
    id varchar(200) NOT NULL PRIMARY KEY CHECK (btrim(id) <> ''),
    detalle_id varchar(200) NOT NULL REFERENCES detalle_cierre(id),
    marca_entrada_id varchar(200) NOT NULL REFERENCES marca_asistencia(id),
    marca_salida_id varchar(200) NOT NULL REFERENCES marca_asistencia(id),
    inicio timestamp(6) without time zone NOT NULL,
    fin timestamp(6) without time zone NOT NULL,
    semana_inicio date NOT NULL,
    inicio_turno_aplicado timestamp(6) without time zone NOT NULL,
    categoria_aplicada varchar(32) NOT NULL CHECK (categoria_aplicada IN ('CATEGORIA_1', 'CATEGORIA_2')),
    tope_aplicado decimal(28,10) NOT NULL CHECK (tope_aplicado > 0),
    tarifa_aplicada decimal(28,10) NOT NULL CHECK (tarifa_aplicada >= 0),
    porcentaje_aplicado decimal(28,10) NOT NULL CHECK (porcentaje_aplicado >= 0),
    es_nocturno boolean NOT NULL,
    es_fin_semana boolean NOT NULL,
    horas_reales decimal(28,10) NOT NULL CHECK (horas_reales > 0),
    horas_pagables decimal(28,10) NOT NULL CHECK (horas_pagables >= 0),
    horas_excedentes decimal(28,10) NOT NULL CHECK (horas_excedentes >= 0),
    monto decimal(28,10) NOT NULL CHECK (monto >= 0),
    CHECK (inicio < fin),
    CHECK (marca_entrada_id <> marca_salida_id),
    CHECK (horas_reales = horas_pagables + horas_excedentes)
);

-- Aviso específico del exceso; mutable hasta informar, separado del cierre inmutable.
CREATE TABLE aviso_exceso (
    detalle_id varchar(200) NOT NULL PRIMARY KEY REFERENCES detalle_cierre(id),
    destinatario_id varchar(200) NOT NULL REFERENCES coordinador_soporte(persona_id),
    informado_en timestamp(6) without time zone NULL
);

CREATE TABLE constancia_error_cierre (
    id varchar(200) NOT NULL PRIMARY KEY CHECK (btrim(id) <> ''),
    cierre_id varchar(200) NOT NULL REFERENCES cierre_mensual(id),
    registrada_en timestamp(6) without time zone NOT NULL,
    registrada_por varchar(200) NOT NULL REFERENCES persona(id),
    descripcion text NOT NULL CHECK (btrim(descripcion) <> '')
);

-- Índices de consulta; PK/UNIQUE ya tienen sus propios índices.
CREATE INDEX ix_turno_laboratorio_franja ON turno (laboratorio_id, inicio, fin);
CREATE INDEX ix_asignacion_asistente_turno ON asignacion_turno (asistente_id, turno_id);
CREATE INDEX ix_oferta_estado_fecha ON oferta_turno (estado, ofrecida_en);
CREATE INDEX ix_marca_asignacion_instante ON marca_asistencia (asignacion_id, instante);
CREATE INDEX ix_reserva_estudiante_franja ON reserva (estudiante_id, inicio, fin);
CREATE INDEX ix_reserva_maquina_franja ON reserva (maquina_id, inicio, fin);
CREATE INDEX ix_indisponibilidad_maquina_franja ON indisponibilidad_maquina (maquina_id, inicio, fin);
CREATE INDEX ix_detalle_asistente_cierre ON detalle_cierre (asistente_id, cierre_id);
CREATE INDEX ix_tramo_detalle_semana ON tramo_cierre (detalle_id, semana_inicio);
CREATE INDEX ix_tramo_semana ON tramo_cierre (semana_inicio);

COMMIT;
