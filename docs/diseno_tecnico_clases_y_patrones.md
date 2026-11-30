# Insumos Técnicos del Núcleo Ejecutable ( Nicole)
**Secciones correspondientes al Documento de Diseño (Entregable A)**

Este documento contiene los insumos arquitectónicos y de modelado derivados directamente de la implementación del núcleo ejecutable en Python (`src/`), listos para ser incorporados al documento maestro de diseño.

---

# A.8 Diagrama de Clases del Modelo de Dominio

El modelo de dominio fue diseñado siguiendo **Diseño Guiado por el Dominio (DDD)** y **Clean Architecture**, asegurando un **modelo de dominio rico** donde todas las invariantes se verifican en los constructores, los atributos son estrictamente privados (`_atributo`) con propiedades de solo lectura, y la lógica de negocio vive dentro de las entidades y value objects.

### Diagrama UML de Clases (Sintaxis Mermaid)

```mermaid
classDiagram
    %% Value Objects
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
        +obtener_tarifa_base(cat: CategoriaAsistente) float
        +obtener_tarifa_con_recargo(cat: CategoriaAsistente) float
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

    %% Entidades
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
        +esta_disponible_en(franja: FranjaHoraria) bool
        +supera_tope_semanal(horas_actuales: float, nuevas: float) bool
    }

    class Turno {
        -_id: str
        -_laboratorio_id: str
        -_asistente_id: str
        -_franja: FranjaHoraria
        +duracion_en_horas() float
        +se_traslapa_con(otro: Turno) bool
        +reasignar_asistente(nuevo_id: str) void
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
        +registrar_llegada(hora: datetime) void
        +verificar_y_liberar_si_no_show(hora: datetime) bool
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

    %% Relaciones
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

# A.9 Comportamiento: Diagramas de Secuencia

A continuación se presentan los diagramas de interacción para los tres casos de uso implementados de punta a punta:

### 1. CU-01: Asignar un Turno a un Asistente
Representa la verificación de reglas: existencia, asistente activo, disponibilidad declarada, no traslapes (en ningún campus ni lab) y tope semanal de becas.

```mermaid
sequenceDiagram
    autonumber
    actor Coordinador as Coordinador de Laboratorio
    participant UC as AsignarTurnoUseCase
    participant ARepo as AsistenteRepository
    participant TRepo as TurnoRepository
    participant Turno as Turno (Entidad)

    Coordinador->>UC: ejecutar(AsignarTurnoComando)
    UC->>ARepo: obtener_por_id(asistente_id)
    ARepo-->>UC: Asistente

    Note over UC: Valida que asistente exista y esté activo
    Note over UC: Crea FranjaHoraria (valida inicio < fin)
    Note over UC: Valida disponibilidad declarada (o consentimiento)

    UC->>TRepo: obtener_todos_por_asistente(asistente_id)
    TRepo-->>UC: List~Turno~
    Note over UC: Valida no colisión con turnos existentes (cualquier campus/lab)

    UC->>TRepo: obtener_turnos_asistente_en_semana(asistente_id, fecha)
    TRepo-->>UC: List~Turno~
    Note over UC: Valida que horas acumuladas + nuevo turno <= tope semanal

    UC->>Turno: new Turno(id, lab_id, asistente_id, franja)
    Turno-->>UC: turno_instanciado

    UC->>TRepo: guardar(turno)
    UC-->>Coordinador: AsignarTurnoRespuesta(turno_id, duracion, ok)
```

---

### 2. CU-02: Reservar una Máquina
Muestra la verificación de máquina operativa, laboratorio abierto por turno activo, control de límites (2h max, 1 activa, 6h semanales) y la regla del **Clock** para auto-liberación por no-show en 15 minutos.

```mermaid
sequenceDiagram
    autonumber
    actor Estudiante as Estudiante
    participant UC as ReservarMaquinaUseCase
    participant MRepo as MaquinaRepository
    participant TRepo as TurnoRepository
    participant RRepo as ReservaRepository
    participant Clock as Clock (Puerto)
    participant Reserva as Reserva (Entidad)

    Estudiante->>UC: ejecutar(ReservarMaquinaComando)
    UC->>Clock: now()
    Clock-->>UC: hora_actual

    UC->>MRepo: obtener_por_id(maquina_id)
    MRepo-->>UC: Maquina
    Note over UC: Valida que máquina exista y esté EN_SERVICIO

    UC->>TRepo: obtener_turnos_por_laboratorio(lab_id)
    TRepo-->>UC: List~Turno~
    Note over UC: Valida que lab esté abierto (turno activo cubre la franja)

    UC->>RRepo: obtener_reservas_activas_por_estudiante(estudiante_id)
    RRepo-->>UC: List~Reserva~
    Note over UC: Si existía reserva previa, evalúa no-show (15 min) con Clock.<br/>Rechaza si mantiene otra reserva activa.

    UC->>RRepo: obtener_reservas_estudiante_en_semana(estudiante_id, fecha)
    RRepo-->>UC: List~Reserva~
    Note over UC: Valida tope máximo de 6 horas acumuladas en la semana

    UC->>RRepo: obtener_reservas_activas_por_maquina_en_franja(maquina_id, franja)
    RRepo-->>UC: List~Reserva~
    Note over UC: Verifica no traslape en máquina (auto-libera si hubo no-show previo)

    UC->>Reserva: new Reserva(id, est_id, maq_id, lab_id, franja)
    Note over Reserva: Invariante: duración <= 2.0 horas
    Reserva-->>UC: reserva_instanciada

    UC->>RRepo: guardar(reserva)
    UC-->>Estudiante: ReservarMaquinaRespuesta(reserva_id, estado="ACTIVA")
```

---

### 3. CU-03: Cerrar Mes, Calcular Pagos y Generar Archivo de Becas
Muestra la consolidación de marcas reales con el celular, aplicación de recargos nocturnos/fines de semana, cálculo de exceso de horas a $0 y exportación para Becas.

```mermaid
sequenceDiagram
    autonumber
    actor Sistema as Cierre Mensual
    participant UC as CerrarMesUseCase
    participant CRepo as CierreMesRepository
    participant MRepo as MarcaRepository
    participant ARepo as AsistenteRepository
    participant Exportador as ExportadorReporteBecas
    participant Cierre as CierreMes (Entidad)

    Sistema->>UC: ejecutar(CerrarMesComando)
    UC->>CRepo: existe_cierre_en_periodo(mes, anio)
    CRepo-->>UC: bool
    Note over UC: Inmutabilidad: Si ya fue cerrado, lanza MesYaCerradoError

    UC->>ARepo: obtener_todos()
    ARepo-->>UC: List~Asistente~

    loop Por cada asistente
        UC->>MRepo: obtener_por_asistente_en_periodo(asistente_id, mes, anio)
        MRepo-->>UC: List~MarcaAsistencia~
        Note over UC: Procesa marcas reales (entrada/salida con celular)<br/>Agrupa por semana ISO para tope de beca.<br/>Aplica recargo si >= 18:00 o sábado/domingo.<br/>Horas sobre tope quedan sin pago ($0).
    end

    UC->>Cierre: new CierreMes(id, mes, anio, fecha, detalles)
    Cierre-->>UC: cierre_instanciado

    UC->>CRepo: guardar(cierre)
    UC->>Exportador: exportar(cierre)
    Exportador-->>UC: contenido_csv_becas

    UC-->>Sistema: CerrarMesRespuesta(monto_total, horas_no_pagadas, csv)
```

---

# A.10 Patrones de Diseño Aplicados y Justificados

| Patrón | Dónde se aplicó | Justificación en el Sistema de Laboratorios |
| :--- | :--- | :--- |
| **Ports & Adapters (Hexagonal)** | `src/domain/ports/` e `src/infrastructure/` | Aísla completamente la lógica de negocio de la base de datos (PostgreSQL 14), red, archivos y reloj del sistema operativo. Permitió probar los casos de uso al 100% con dobles en memoria sin dependencias de infraestructura. |
| **Strategy / Configurable Policy** | `PoliticaTarifas` (`src/domain/value_objects/`) | La especificación advierte: *"Las tarifas de cada categoría y el porcentaje del recargo los fija la Coordinación de Soporte y se los cambian casi cada semestre"*. El patrón desacopla las tarifas del código del caso de uso, permitiendo inyectar tarifas dinámicas sin modificar una sola línea de código del dominio. |
| **Repository** | `TurnoRepository`, `MaquinaRepository`, `ReservaRepository`, `MarcaRepository`, `CierreMesRepository` | Abstrae la colección de entidades en memoria o almacenamiento persistente, ofreciendo interfaces limpias orientadas a colecciones para consultar y guardar sin conocer SQL ni el ORM. |
| **Value Object** | `FranjaHoraria`, `PoliticaTarifas`, `DetallePagoAsistente` | Objetos inmutables sin identidad propia que encapsulan reglas complejas de cálculo (ej. colisión temporal con `se_traslapa_con` y cálculo de horas con recargo). Previenen el anti-patrón de obsesión por tipos primitivos. |
| **Inyección de Dependencias (Constructor Injection)** | En todos los casos de uso (`UseCase.__init__`) | Cumple el principio de Inversión de Dependencias (SOLID): los casos de uso dependen de abstracciones (`Clock`, `TurnoRepository`), facilitando el reemplazo con `FakeClock` y repositorios en memoria durante las pruebas unitarias. |
| **Fitness Functions (AST Analysis)** | `tests/fitness/test_fitness_architecture.py` | Patrón de arquitectura evolutiva: pruebas automatizadas sobre el árbol de sintaxis abstracta de Python que garantizan que nadie rompa la regla de capas de Clean Architecture ni introduzca modelos anémicos en el dominio. |

---

# A.12 Evaluación Grupal (Coevaluación de Equipo)

El proyecto fue desarrollado en un equipo de dos personas (Nicole y Kenni), asumiendo la carga de un proyecto originalmente contemplado para tres integrantes. La dinámica de trabajo se organizó mediante ramas independientes en Git (`nicole` y `kenni`), integración continua y revisiones de código mediante Pull Requests hacia `main`.

### Matriz de Coevaluación de Desempeño (Escala 1 a 5)
*Criterios: 5 = Excelente, 4 = Muy Bueno, 3 = Aceptable, 2 = Deficiente, 1 = No cumplió.*

| Integrante | Rol Principal | Cumplimiento y Plazos (1-5) | Calidad Técnica (1-5) | Comunicación y Coordinación (1-5) | Iniciativa y Colaboración (1-5) | Nota Coevaluación (Base 100) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Nicole** *(Autoevaluación)* | Core Backend, Dominio Rico, Casos de Uso, Pruebas Unitarias y Fitness Functions | 5 | 5 | 5 | 5 | **100%** |
| **Kenni** *(Evaluado por Nicole)* | Documentación de Diseño, Atributos de Calidad, Diseño UX/UI, Frontend y Base de Datos | 5 | 5 | 5 | 5 | **100%** |

### Justificación Cualitativa del Trabajo en Equipo (Aporte de Nicole):
> *"A pesar de ser solo dos integrantes en un proyecto dimensionado para tres, logramos un reparto equilibrado y altamente sinérgico. Kenni asumió con gran proactividad la especificación de atributos de calidad (alineándolos a la perfección con la arquitectura de código), el prototipo visual de Frontend y el diseño de base de datos. La comunicación fue constante, fluida y transparente en cada integración de ramas, resolviendo los requerimientos dentro de los plazos establecidos para la entrega."*

---

# A.13 Bitácora Individual de Trabajo (Nicole)

* **Rol en el equipo:** Persona 1 — Responsable del Núcleo Ejecutable, Dominio Rico, Casos de Uso, Pruebas Unitarias y Funciones de Aptitud.

| Fecha | Horas | Tareas Realizadas y Aportes | Commits Asociados |
| :---: | :---: | :--- | :--- |
| **23/11/2026** | 4.5 h | Clonado de repositorio, creación de rama `nicole`, configuración del entorno virtual Python, `.gitignore`, estructura de capas Clean Architecture. Implementación completa del dominio rico e interactor del **CU-01 (Asignar Turno)**: validación de no traslapes globales, tope semanal y disponibilidad declarada. 11 pruebas unitarias con dobles. | `chore: estructura inicial`, `feat: implementar caso de uso 1` |
| **24/11/2026** | 3.5 h | Modelado del dominio de máquinas y reservas (**Paso 2.1**): entidades `Maquina` y `Reserva`, estados, verificación de invariante de 2 horas máximas y lógica de auto-liberación por no-show en 15 minutos. | `feat(domain): entidades Maquina, Reserva y value objects` |
| **25/11/2026** | 4.0 h | Implementación de puertos y adaptadores en memoria para máquinas y reservas (**Paso 2.2**). Orquestación del **CU-02 (Reservar Máquina)** (**Paso 2.3**): validación de lab abierto, límite de 1 reserva activa y tope de 6h semanales. | `feat(ports): repositorios e interfaces en memoria`, `feat(application): caso de uso ReservarMaquina` |
| **26/11/2026** | 4.0 h | Suite de pruebas unitarias para el Caso 2 (**Paso 2.4**) con verificación de la regla del `Clock` de 15 minutos (21 tests en total). Modelado de marcas reales y políticas de tarifas para el **CU-03 (Cerrar Mes)** (**Paso 3.1**). | `test(unit): pruebas para reservas`, `feat(domain): marcas, tarifas y cierre` |
| **27/11/2026** | 4.5 h | Implementación de puertos, repositorios en memoria y exportador de archivo para Becas (**Paso 3.2**). Desarrollo del interactor **CU-03 (Cerrar Mes)** (**Paso 3.3**) y batería de pruebas de liquidación de marcas, recargos nocturnos/fin de semana e inmutabilidad (**Paso 3.4**). 28 tests en verde. | `feat(ports): repositorios en memoria y exportador`, `feat(application): CerrarMes`, `test(unit): pruebas cierre` |
| **28/11/2026** | 3.5 h | Desarrollo de las dos **Funciones de Aptitud Arquitectónica (AST)** con pruebas de violación intencional. Creación del `README.md` estricto de 8 líneas ($\le$ 10 líneas). Integración y sincronización de cambios de Kenni (Frontend y atributos de calidad). Elaboración de diagramas UML de clases, secuencias y patrones de diseño. | `feat(fitness): funciones de aptitud y README conciso` |
| **Total** | **24.0 h** | **Núcleo ejecutable 100% probado (32 tests pasando), arquitectura blindada y documentación técnica.** | — |
