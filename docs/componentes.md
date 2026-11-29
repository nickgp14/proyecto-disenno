# A.7 Componentes

Los componentes colaboran mediante contratos explícitos. El diagrama distingue el núcleo ejecutable existente de las integraciones previstas para el sistema completo.

## Diagrama de componentes

**Vista de componentes · 28/11/2026**

```mermaid
flowchart LR
    subgraph P["Presentación"]
        UI["Frontend web: HTML, CSS, JS"]
    end
    subgraph N["Núcleo Python"]
        APP["Aplicación: interactores y DTO"]
        DOM["Dominio: entidades y Value Objects"]
        PORT["Puertos del dominio: repositorios, Clock, ExportadorReporteBecas"]
        IDPORT["Puerto de identidad (previsto)"]
        APP -->|"ejecuta reglas"| DOM
        APP -. requiere contrato de identidad .-> IDPORT
        APP -->|"requiere contratos"| PORT
    end
    subgraph I["Infraestructura"]
        MEM["Repositorios en memoria"]
        CLK["SystemClock / FakeClock"]
        CSV["ExportadorReporteBecasCSV"]
        PG["Adaptador de persistencia (previsto)"]
        DIR["Adaptador de identidad (previsto)"]
    end
    UI -. invoca casos de uso .-> APP
    MEM -->|"implementa repositorios"| PORT
    CLK -->|"implementa Clock"| PORT
    CSV -->|"implementa exportación"| PORT
    PG -. implementa repositorios .-> PORT
    PG -. consulta y persiste SQL .-> DB[("PostgreSQL 14")]
    DIR -. implementa contrato previsto .-> IDPORT
    DIR -. consulta identidad .-> D["Directorio institucional"]
    CSV -. entrega archivo vía proceso externo .-> B["Becas / Planilla"]
```

## Interfaces provistas y requeridas

| Componente | Interfaz provista | Interfaz requerida | Estado |
| :--- | :--- | :--- | :--- |
| **Presentación** | Pantallas y formularios por rol | Contratos CU-01, CU-02 y CU-03; identidad resuelta | Maqueta existente; integración prevista |
| **Aplicación** | `AsignarTurnoUseCase.ejecutar`, `ReservarMaquinaUseCase.ejecutar`, `CerrarMesUseCase.ejecutar` | Reglas del dominio; puertos de repositorios, `Clock` y `ExportadorReporteBecas` según el CU; identidad prevista | Interactores existentes |
| **Dominio** | Entidades, Value Objects, políticas y contratos de puertos | Ninguna dependencia técnica externa | Existente |
| **Adaptadores de repositorios** | `AsistenteRepository`, `TurnoRepository`, `MaquinaRepository`, `ReservaRepository`, `MarcaRepository`, `CierreMesRepository` | Almacenamiento en memoria o PostgreSQL 14 | En memoria existentes; PostgreSQL previsto |
| **Adaptadores de reloj** | `Clock.now()` | Reloj del sistema o tiempo controlado | Existentes |
| **Adaptador de exportación** | `ExportadorReporteBecas.exportar(cierre)` | Resultados del cierre; especificación del archivo institucional | CSV existente; formato por confirmar |
| **Adaptador de identidad** | Puerto de resolución de identidad institucional (contrato conceptual) | Directorio institucional | Previsto |

## Contratos principales

| Interfaz | Precondición | Resultado / error |
| :--- | :--- | :--- |
| Asignar turno | Identidad y datos de la solicitud disponibles | Devuelve una asignación válida; rechaza conflictos según CU-01. |
| Reservar máquina | Identidad y franja solicitada disponibles | Devuelve una reserva activa; rechaza límites o conflictos según CU-02. |
| Cerrar mes | Fecha institucional y parámetros disponibles | Devuelve cierre definitivo y archivo; rechaza recálculos y no confirma resultados parciales (CU-03). |
| Repositorios | Identificadores y entidades válidos | Recuperan o guardan datos; la persistencia debe garantizar consistencia y coordinar conflictos concurrentes. |
| `Clock` | Reloj disponible | Proporciona fecha y hora para liberaciones y cierres, sin acceso directo al reloj desde el dominio. |
| Exportador | Cierre calculado y formato definido | Genera contenido del archivo; si falla, no debe confirmarse un cierre parcial. |
| Identidad | Solicitud de identificación | Devuelve identidad verificable o informa indisponibilidad; no concede permisos por defecto. |

QA-01 y QA-02 se aplican al recorrido completo de aplicación y persistencia descrito en A.3. Los contratos de negocio se especifican en A.2 y las interacciones del núcleo en A.9.
