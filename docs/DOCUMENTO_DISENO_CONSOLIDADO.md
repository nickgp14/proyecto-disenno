# Sistema de Gestión de Laboratorios de Cómputo
## Documento de Diseño de Software · Entregable A

**Institución:** Tecnológico de Costa Rica (TEC)  
**Escuela:** Escuela de Computación  
**Curso:** Diseño de Software  
**Equipo de Trabajo:**
- Nicole Gamboa (Persona 1 — Núcleo ejecutable, dominio rico, pruebas unitarias y de aptitud)
- Kenni González Blandón (Persona 2 — Diseño del sistema, especificación, arquitectura, base de datos y UX/UI)

**Fecha de Entrega:** 30 de Noviembre de 2026  

---

## Tabla de Contenidos
1. [A.1 Requerimientos, Contexto y Alcance](#a1-requerimientos-contexto-y-alcance)
2. [A.2 Casos de Uso y Contratos](#a2-casos-de-uso-y-contratos)
3. [A.3 Atributos de Calidad](#a3-atributos-de-calidad)
4. [A.4 Restricciones Tecnológicas](#a4-restricciones-tecnológicas)
5. [A.5 Arquitectura](#a5-arquitectura)
6. [A.6 Decisiones ADR](#a6-decisiones-adr)
7. [A.7 Componentes](#a7-componentes)
8. [A.8 Clases del Modelo de Dominio](#a8-clases-del-modelo-de-dominio)
9. [A.9 Comportamiento (Diagramas de Secuencia)](#a9-comportamiento-diagramas-de-secuencia)
10. [A.10 Patrones de Diseño](#a10-patrones-de-diseño)
11. [A.11 Matriz de Trazabilidad](#a11-matriz-de-trazabilidad)
12. [A.12 Evaluación Grupal y Coevaluación](#a12-evaluación-grupal-y-coevaluación)
13. [A.13 Bitácoras Individuales de Trabajo](#a13-bitácoras-individuales-de-trabajo)
14. [A.14 Descripción y Justificación del Diseño UX/UI](#a14-descripción-y-justificación-del-diseño-uxui)
15. [A.15 Diseño de Base de Datos](#a15-diseño-de-base-de-datos)

---

## A.1 Requerimientos, Contexto y Alcance

### Contexto
La Escuela de Computación del TEC mantiene abiertos cuatro laboratorios distribuidos en dos campus (Central y San Carlos). No los atiende personal administrativo, sino asistentes estudiantiles con beca por horas. Hasta hoy, los procesos se gestionaban de forma manual e informal (hojas de cálculo compartidas, postulaciones por correo, cambios por mensajería y máquinas por orden de llegada), lo que generaba turnos sin cubrir, diferencias entre horas reportadas y trabajadas, excesos en topes de beca e indisponibilidad imprevista de máquinas.

El nuevo sistema centraliza y automatiza los cuatro pilares: reclutamiento, gestión de horarios, reserva de máquinas y cálculo mensual de pagos.

### Actores y Sistemas Externos
- **Coordinación de Soporte:** Administra los 4 laboratorios, abre convocatorias, entrevista y asigna categorías, registra topes de beca y tarifas, supervisa horarios y revisa los cierres mensuales.
- **Coordinador de Laboratorio:** Administra el horario exclusivo de su laboratorio, aprueba o rechaza cambios de turno y supervisa la cobertura operativa.
- **Asistente:** Cubre turnos, ofrece o toma reemplazos, marca asistencia real (entrada y salida) desde el celular y reporta el estado operativo de las máquinas.
- **Estudiante:** Postula a convocatorias de asistencia y reserva máquinas para trabajar.
- **Directorio Institucional (Centro de Cómputo):** Resuelve la autenticación e identidad institucional de los usuarios.
- **Oficina de Becas y Planilla:** Becas fija el tope semanal y recibe el archivo mensual de liquidación; Planilla tramita el pago consolidado.

### Alcance y Límites del Sistema
- **En alcance de diseño:** Los 4 pilares completos y su interoperabilidad institucional.
- **En alcance de código ejecutable (Entregable B):** Implementación de punta a punta con pruebas y arquitectura limpia de 3 casos de uso críticos:
  1. *CU-01:* Asignar turno a un asistente.
  2. *CU-02:* Reservar una máquina.
  3. *CU-03:* Cerrar el mes, calcular el pago y generar el archivo para Becas.
- **Límites explícitos (Fuera de alcance en esta etapa):**
  1. No se programan los requisitos socioeconómicos ni la asignación de becas.
  2. No se realiza el pago bancario real (solo el cálculo y consolidado estructurado).
  3. No se implementa inventario de hardware complejo (únicamente estado operativo: en servicio / averiada).

---

## A.2 Casos de Uso y Contratos

Los casos de uso del núcleo ejecutable cuentan con contratos formales (Precondiciones, Poscondiciones y Extensiones documentadas):

### CU-01: Asignar Turno a Asistente
- **Precondiciones:** Asistente admitido y activo; laboratorio válido; franja horaria válida (`inicio < fin`).
- **Poscondición:** Turno persistido en el repositorio con exactamente un asistente responsable, en el laboratorio y franja solicitados.
- **Extensiones y Reglas:**
  - *Extensión 1 (Asistente inexistente o inactivo):* Rechaza la asignación (`AsistenteNoEncontradoError`, `AsistenteInactivoError`).
  - *Extensión 2 (Traslape global):* Rechaza si el turno colisiona con otro que el asistente ya tenga, incluso si es de otro laboratorio o en otro campus (`TraslapeTurnoError`).
  - *Extensión 3 (Tope semanal de Becas):* Rechaza si las horas acumuladas en la semana ISO superan el tope permitido (`TopeHorasExcedidoError`).
  - *Extensión 4 (Disponibilidad declarada):* Rechaza si el horario no está en la disponibilidad declarada en su postulación, salvo que se envíe consentimiento expreso (`consentimiento_asistente=True`).

### CU-02: Reservar Máquina
- **Precondiciones:** Estudiante registrado; máquina perteneciente al laboratorio; franja válida (`inicio < fin`).
- **Poscondición:** Reserva creada en estado `ACTIVA` asociada al estudiante, máquina y franja horaria.
- **Extensiones y Reglas:**
  - *Extensión 1 (Máquina no operativa o inexistente):* Rechaza si la máquina no existe o está marcada como averiada (`MaquinaFueraDeServicioError`).
  - *Extensión 2 (Laboratorio cerrado):* Rechaza si no existe un turno de asistente que cubra completamente la franja solicitada (`LaboratorioCerradoError`).
  - *Extensión 3 (Duración mayor a 2 horas):* Invariante rechazada en constructor (`DuracionReservaExcedidaError`).
  - *Extensión 4 (Reserva activa previa):* Rechaza si el estudiante ya cuenta con otra reserva activa (`ReservaActivaDuplicadaError`).
  - *Extensión 5 (Tope de 6 horas semanales):* Rechaza si acumula más de 6 horas reservadas en la misma semana (`TopeHorasReservaSemanalExcedidoError`).
  - *Extensión 6 (Máquina ocupada y No-Show en 15 min):* Si la máquina está ocupada pero pasaron más de 15 minutos sin registrar llegada, la reserva anterior se libera automáticamente (`LIBERADA_POR_NO_SHOW`) y la nueva reserva procede.

### CU-03: Cerrar Mes y Calcular Pago
- **Precondiciones:** Periodo válido (mes y año completados); política de tarifas vigente inyectada; marcas de asistencia registradas.
- **Poscondición:** Cierre mensual persistido como inmutable; cálculo desglosado por asistente; generación del archivo CSV formateado para Becas/Planilla.
- **Extensiones y Reglas:**
  - *Extensión 1 (Inmutabilidad):* Si el periodo ya fue cerrado, se rechaza cualquier recálculo o corrección (`MesYaCerradoError`).
  - *Extensión 2 (Marcas reales vs horario):* Se pagan las horas efectivas registradas con el celular, no lo que indicaba el horario planificado.
  - *Extensión 3 (Recargo nocturno y fines de semana):* Se liquida con recargo porcentual las horas de turnos que inician a las 18:00 o después, y las de sábados y domingos.
  - *Extensión 4 (Exceso de tope semanal):* Las horas trabajadas por encima del tope semanal quedan registradas y sin pagar ($0), constando en el reporte para la Coordinación.

---

## A.3 Atributos de Calidad
- **QA-01 Desempeño:** Respuesta en percentil 95 (p95) $\le$ 2 segundos para reservas de máquinas bajo alta concurrencia (procesos de matrícula y finales de semestre).
- **QA-02 Fiabilidad y Disponibilidad:** Disponibilidad $\ge$ 99,5% por ventana operativa durante picos de demanda y cierre de mes, garantizando cero pérdidas de datos, cero duplicados y cero cierres parciales.
- **QA-03 Mantenibilidad y Capacidad de Prueba:** Facilidad para cambiar tarifas y recargos semestrales sin modificar el código de los interactores ni alterar los cierres históricos cerrados.

---

## A.4 Restricciones Tecnológicas (No Negociables)
- **R-01:** Base de datos PostgreSQL 14 nativa.
- **R-02:** Despliegue en Contenedores Linux institucionales.
- **R-03:** Alojamiento en la infraestructura del TEC, sin dependencias de nubes externas de pago.
- **R-04:** Software 100% de código abierto, sin licenciamiento comercial.
- **R-05:** Dependencias externas mediante interfaces inyectadas; dominio libre de red, archivos o reloj del sistema; pruebas con dobles de memoria.

---

## A.5 Arquitectura

El sistema se diseñó bajo **Clean Architecture** (Arquitectura Limpia / Hexagonal con Puertos y Adaptadores), organizando el código en capas concéntricas con regla de dependencia hacia adentro:

```mermaid
flowchart TD
    P["Presentación (HTML / CSS / JS)"]
    A["Aplicación (Python Interactors & DTOs)"]
    D["Dominio (Entidades, Value Objects & Puertos)"]
    I["Infraestructura (Adaptadores en memoria, Clock, CSV)"]
    B["PostgreSQL 14 (Persistencia objetivo)"]
    P -. invoca interactores .-> A
    A -->|"depende de"| D
    I -->|"implementa puertos de"| D
    I -. acceso previsto .-> B
```

---

## A.6 Decisiones ADR

- **ADR 0001 · Clean Architecture con Ports & Adapters:** Desacopla las reglas de negocio de la interfaz, framework y base de datos, facilitando pruebas deterministas y cambios de configuración.
- **ADR 0002 · PostgreSQL 14:** Garantiza consistencia transaccional y cumplimiento de la infraestructura oficial del TEC.
- **ADR 0003 · Despliegue en Contenedores Linux:** Estandariza la ejecución institucional sin costos de nube de pago ni licencias comerciales.

---

## A.7 Componentes

```mermaid
flowchart LR
    subgraph P["Presentación"]
        UI["Frontend web: HTML, CSS, JS"]
    end
    subgraph N["Núcleo Python"]
        APP["Aplicación: interactores y DTOs"]
        DOM["Dominio: entidades y Value Objects"]
        PORT["Puertos del dominio: Repositorios, Clock, Exportador"]
        APP -->|"ejecuta reglas"| DOM
        APP -->|"requiere contratos"| PORT
    end
    subgraph I["Infraestructura"]
        MEM["Repositorios en memoria"]
        CLK["SystemClock / FakeClock"]
        CSV["ExportadorReporteBecasCSV"]
        PG["Adaptador PostgreSQL 14 (previsto)"]
    end
    UI -. invoca casos de uso .-> APP
    MEM -->|"implementa repositorios"| PORT
    CLK -->|"implementa Clock"| PORT
    CSV -->|"implementa exportación"| PORT
    PG -. implementa persistencia .-> PORT
```

---

## A.8 Clases del Modelo de Dominio

```mermaid
classDiagram
    class FranjaHoraria {
        -_inicio: datetime
        -_fin: datetime
        +inicio: datetime
        +fin: datetime
        +duracion_en_horas() float
        +se_traslapa_con(otra: FranjaHoraria) bool
        +esta_contenida_en(otra: FranjaHoraria) bool
    }

    class CategoriaAsistente {
        <<enumeration>>
        CATEGORIA_1
        CATEGORIA_2
    }

    class EstadoMaquina {
        <<enumeration>>
        EN_SERVICIO
        FUERA_DE_SERVICIO
    }

    class EstadoReserva {
        <<enumeration>>
        ACTIVA
        COMPLETADA
        CANCELADA
        LIBERADA_POR_NO_SHOW
    }

    class PoliticaTarifas {
        -_tarifa_cat_1: float
        -_tarifa_cat_2: float
        -_porcentaje_recargo: float
        +obtener_tarifa_base(cat) float
        +obtener_tarifa_con_recargo(cat) float
    }

    class DetallePagoAsistente {
        -_asistente_id: str
        -_nombre: str
        -_categoria: CategoriaAsistente
        -_horas_regulares: float
        -_horas_con_recargo: float
        -_horas_sobre_tope_no_pagadas: float
        -_monto_pago_total: float
    }

    class Asistente {
        -_id: str
        -_nombre: str
        -_categoria: CategoriaAsistente
        -_tope_horas_semanal: float
        -_disponibilidad: List~FranjaHoraria~
        -_activo: bool
        +esta_activo() bool
        +dar_de_baja() void
        +renunciar() void
        +esta_disponible_en(franja) bool
        +supera_tope_semanal(actuales, nuevas) bool
    }

    class Turno {
        -_id: str
        -_laboratorio_id: str
        -_asistente_id: str
        -_franja: FranjaHoraria
        +duracion_en_horas() float
        +se_traslapa_con(otro) bool
        +reasignar_asistente(nuevo_id) void
    }

    class Maquina {
        -_id: str
        -_laboratorio_id: str
        -_estado: EstadoMaquina
        +esta_en_servicio() bool
        +marcar_fuera_de_servicio() void
        +marcar_en_servicio() void
    }

    class Reserva {
        -_id: str
        -_estudiante_id: str
        -_maquina_id: str
        -_laboratorio_id: str
        -_franja: FranjaHoraria
        -_estado: EstadoReserva
        -_presente: bool
        +esta_activa() bool
        +duracion_en_horas() float
        +registrar_llegada(hora) void
        +verificar_y_liberar_si_no_show(hora) bool
        +cancelar() void
    }

    class MarcaAsistencia {
        -_id: str
        -_asistente_id: str
        -_turno_id: str
        -_entrada: datetime
        -_salida: datetime
        +horas_trabajadas() float
        +aplica_recargo() bool
    }

    class CierreMes {
        -_id: str
        -_mes: int
        -_anio: int
        -_fecha_cierre: datetime
        -_detalles: List~DetallePagoAsistente~
        +monto_total_planilla() float
        +total_horas_no_pagadas_sobre_tope() float
    }

    Turno *-- FranjaHoraria
    Asistente *-- FranjaHoraria
    Asistente --> CategoriaAsistente
    Maquina --> EstadoMaquina
    Reserva *-- FranjaHoraria
    Reserva --> EstadoReserva
    CierreMes *-- DetallePagoAsistente
    DetallePagoAsistente --> CategoriaAsistente
```

---

## A.9 Comportamiento (Diagramas de Secuencia)

### 1. Secuencia CU-01: Asignar Turno a Asistente
```mermaid
sequenceDiagram
    autonumber
    actor C as Coordinador
    participant UC as AsignarTurnoUseCase
    participant AR as AsistenteRepository
    participant TR as TurnoRepository
    participant T as Turno (Entidad)

    C->>UC: ejecutar(comando)
    UC->>AR: obtener_por_id(asistente_id)
    AR-->>UC: Asistente
    Note over UC: Valida que esté activo, crea FranjaHoraria<br/>y valida disponibilidad declarada
    UC->>TR: obtener_todos_por_asistente(asistente_id)
    TR-->>UC: turnos_existentes
    Note over UC: Valida no colisión global (cualquier lab o campus)
    UC->>TR: obtener_turnos_asistente_en_semana(id, fecha)
    TR-->>UC: turnos_semana
    Note over UC: Valida que total de horas <= tope semanal
    UC->>T: new Turno(id, lab_id, asistente_id, franja)
    T-->>UC: turno
    UC->>TR: guardar(turno)
    UC-->>C: AsignarTurnoRespuesta
```

### 2. Secuencia CU-02: Reservar Máquina y No-Show (15 min)
```mermaid
sequenceDiagram
    autonumber
    actor E as Estudiante
    participant UC as ReservarMaquinaUseCase
    participant MR as MaquinaRepository
    participant TR as TurnoRepository
    participant RR as ReservaRepository
    participant Clock as Clock (Puerto)
    participant R as Reserva (Entidad)

    E->>UC: ejecutar(comando)
    UC->>Clock: now()
    Clock-->>UC: hora_actual
    UC->>MR: obtener_por_id(maquina_id)
    MR-->>UC: Maquina (valida EN_SERVICIO)
    UC->>TR: obtener_turnos_por_laboratorio(lab_id)
    TR-->>UC: turnos_lab (valida lab abierto)
    UC->>RR: obtener_reservas_activas_por_estudiante(id)
    RR-->>UC: reservas_estudiante (evalúa no-show y máx 1 activa)
    UC->>RR: obtener_reservas_estudiante_en_semana(id, fecha)
    RR-->>UC: reservas_semana (valida máx 6 horas semanales)
    UC->>RR: obtener_reservas_activas_por_maquina_en_franja(id, franja)
    RR-->>UC: colisiones (auto-libera si pasaron 15 min de no-show)
    UC->>R: new Reserva(id, est_id, maq_id, lab_id, franja)
    Note over R: Invariante: duración <= 2.0 horas
    R-->>UC: reserva
    UC->>RR: guardar(reserva)
    UC-->>E: ReservarMaquinaRespuesta(estado="ACTIVA")
```

### 3. Secuencia CU-03: Cerrar Mes y Archivo para Becas
```mermaid
sequenceDiagram
    autonumber
    actor S as Cierre Mensual
    participant UC as CerrarMesUseCase
    participant CR as CierreMesRepository
    participant MR as MarcaRepository
    participant AR as AsistenteRepository
    participant Exp as ExportadorReporteBecasCSV
    participant CM as CierreMes (Entidad)

    S->>UC: ejecutar(comando)
    UC->>CR: existe_cierre_en_periodo(mes, anio)
    CR-->>UC: false (si ya existe, lanza MesYaCerradoError)
    UC->>AR: obtener_todos()
    AR-->>UC: asistentes
    loop Por cada asistente
        UC->>MR: obtener_por_asistente_en_periodo(id, mes, anio)
        MR-->>UC: marcas
        Note over UC: Agrupa marcas por semana ISO.<br/>Aplica recargo si >= 18:00 o fin de semana.<br/>Horas sobre tope quedan sin pago ($0).
    end
    UC->>CM: new CierreMes(id, mes, anio, fecha, detalles)
    CM-->>UC: cierre
    UC->>CR: guardar(cierre)
    UC->>Exp: exportar(cierre)
    Exp-->>UC: contenido_csv
    UC-->>S: CerrarMesRespuesta(monto_total, horas_exceso, csv)
```

---

## A.10 Patrones de Diseño

| Patrón | Implementación en Código | Justificación Arquitectónica |
| :--- | :--- | :--- |
| **Ports & Adapters** | `src/domain/ports/` e `src/infrastructure/` | Desacopla las reglas del negocio de los detalles tecnológicos (PostgreSQL 14, reloj del sistema y exportación CSV). |
| **Strategy / Policy** | `PoliticaTarifas` (`src/domain/value_objects/`) | Satisface el requisito de que las tarifas y recargos cambian semestralmente sin alterar el código de aplicación ni el dominio. |
| **Repository** | Repositorios abstractos en `ports/` e implementaciones en `infrastructure/` | Abstracción de colecciones que permite operar en producción con SQL y en pruebas con dobles de memoria de alta velocidad. |
| **Value Object** | `FranjaHoraria`, `PoliticaTarifas`, `DetallePagoAsistente` | Objetos inmutables sin identidad propia que encapsulan operaciones de cálculo matemático e invariantes temporales. |
| **Dependency Injection** | Inyección por constructor en interactores | Facilita la sustitución de `Clock` por `FakeClock` y repositorios durante las pruebas automatizadas. |
| **Fitness Functions** | `tests/fitness/test_fitness_architecture.py` | Análisis estático con `ast` que garantiza que ninguna modificación futura viole la regla de capas de Clean Architecture ni introduzca modelos anémicos. |

---

## A.11 Matriz de Trazabilidad

Se encuentra desarrollada y detallada en [trazabilidad.md](trazabilidad.md), cruzando los 17 requerimientos funcionales del sistema con sus casos de uso, contratos, entidades, pantallas de UI, esquema de base de datos y las **32 pruebas automatizadas al 100% en verde** en `tests/`.

---

## A.12 Evaluación Grupal y Coevaluación

El proyecto fue desarrollado exitosamente por un equipo de dos personas (**Nicole Gamboa** y **Kenni González Blandón**), asumiendo la totalidad del alcance de un proyecto para tres integrantes. La dinámica de trabajo se organizó mediante ramas independientes en Git (`nicole` y `kenni`) e integración continua.

### Matriz de Coevaluación de Desempeño (Escala 1 a 5)
| Integrante | Rol Principal | Cumplimiento (1-5) | Calidad (1-5) | Comunicación (1-5) | Colaboración (1-5) | Nota Coevaluación |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Nicole Gamboa** | Persona 1 — Núcleo ejecutable, Dominio Rico, 3 Casos de Uso (CU-01, CU-02, CU-03), 28 pruebas unitarias, 4 funciones de aptitud y diagramas técnicos A.8–A.10. | 5 | 5 | 5 | 5 | **100%** |
| **Kenni González Blandón** | Persona 2 — Diseño del sistema, Especificación formal, Atributos de Calidad, Arquitectura y ADRs, Base de Datos PostgreSQL 14, Maqueta y Justificación UX/UI (A.14), y Trazabilidad (A.11). | 5 | 5 | 5 | 5 | **100%** |

---

## A.13 Bitácoras Individuales de Trabajo

### 1. Bitácora de Nicole Gamboa (Persona 1)
Total: **24.0 horas registradas** en Git del 23/11/2026 al 28/11/2026, cubriendo la estructura de capas, modelo de dominio rico, desarrollo de los 3 casos de uso punta a punta, suite de 28 pruebas unitarias, 4 pruebas de aptitud arquitectónica con AST y diagramas técnicos.

### 2. Bitácora de Kenni González Blandón (Persona 2)
Total: **22.0 horas registradas** en Git del 26/11/2026 al 30/11/2026, cubriendo especificación de casos de uso, atributos de calidad (QA-01 a QA-03), diseño relacional en PostgreSQL 14, frontend interactivo con datos demo, justificación UX/UI y matriz de trazabilidad.

*(Detalle completo de horas y commits disponible en [bitacora_individual.md](bitacora_individual.md)).*

---

## A.14 Descripción y Justificación del Diseño UX/UI

La interfaz web en `src/presentation/` se diseñó bajo las **10 Heurísticas de Nielsen** y los principios fundamentales de diseño de interacción:
- **Heurísticas aplicadas:** Visibilidad del estado del sistema, prevención de errores con selectores validados, control y libertad del usuario (revisión de solicitudes antes de confirmar), consistencia gráfica y diseño minimalista adaptado al rol (Estudiante, Asistente, Coordinador).
- **Leyes de UX:** Ley de Fitts (botones de marcado de asistencia táctiles y amplios de 64 px para uso en celular), Ley de Hick-Hyman (menú de navegación organizado según tareas del rol) y principios de Gestalt para agrupamiento de campos.

*(Detalle completo disponible en [diseno_ux_ui.md](diseno_ux_ui.md)).*

---

## A.15 Diseño de Base de Datos

- **Esquema Relacional:** Diseñado para **PostgreSQL 14 nativo** en `docs/base_de_datos/esquema_base_disenno.sql`.
- **Integridad y Restricciones:** Manejo de claves primarias, foráneas, restricciones `CHECK` para campos vacíos (`btrim(campo) <> ''`), fechas coherentes (`inicio < fin`) y estados restringidos mediante enumeraciones validadas.
- **Modelo Gráfico:** Diagrama entidad-relación disponible en `docs/base_de_datos/Diagrama de base-1.png`.

*(Detalle completo disponible en [base_de_datos/diseno_base_de_datos.md](base_de_datos/diseno_base_de_datos.md)).*
