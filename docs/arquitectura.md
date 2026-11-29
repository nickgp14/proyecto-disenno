# A.5 Arquitectura

El sistema utiliza **Clean Architecture**, con el enfoque de **Ports & Adapters (arquitectura hexagonal)** para aislar las reglas de negocio de la interfaz, persistencia, reloj y sistemas institucionales.

## Organización de las capas

| Capa | Ubicación | Responsabilidad |
| :--- | :--- | :--- |
| **Presentación** | `src/presentation/` | Interfaz HTML/CSS/JavaScript por rol. En esta entrega es una maqueta interactiva con datos de demostración. |
| **Aplicación** | `src/application/` | Orquesta CU-01, CU-02 y CU-03 mediante interactores y DTO de entrada y respuesta. |
| **Dominio** | `src/domain/` | Entidades, Value Objects, invariantes, políticas, excepciones y puertos. |
| **Infraestructura** | `src/infrastructure/` | Implementa puertos mediante repositorios en memoria, reloj y exportador CSV. El adaptador PostgreSQL y la integración institucional corresponden al diseño previsto. |

## Regla de dependencia

Las dependencias de código apuntan hacia el dominio. Los casos de uso dependen de las abstracciones declaradas en los puertos, no de adaptadores concretos. La presentación invoca los casos de uso a través de sus contratos de entrada y salida en el diseño objetivo; no accede directamente a los repositorios.

Las dependencias externas se inyectan mediante los constructores. Así, `Clock` puede implementarse con `SystemClock` o `FakeClock` y los repositorios pueden reemplazarse sin modificar los interactores.

### Diagrama de dependencias entre capas

```mermaid
flowchart TD
    P["Presentación (HTML / CSS / JS)"]
    A["Aplicación (Python)"]
    D["Dominio (entidades y políticas)"]
    I["Infraestructura (adaptadores Python)"]
    B["PostgreSQL 14 (previsto)"]
    P -. invoca contratos previstos .-> A
    A -->|"depende de"| D
    I -->|"implementa puertos de"| D
    I -. acceso previsto .-> B
```

## Relación con los atributos de calidad

| Atributo | Decisión de diseño |
| :--- | :--- |
| QA-01 Desempeño | Consultas e índices orientados a franjas, reservas y turnos en PostgreSQL; medir con el piloto de carga de A.3. |
| QA-02 Fiabilidad y disponibilidad | Operaciones transaccionales en persistencia para evitar confirmaciones parciales y conflictos concurrentes; controlar errores de dependencias institucionales. |
| QA-03 Mantenibilidad y capacidad de prueba | Puertos, adaptadores, `PoliticaTarifas` configurable y dependencias inyectadas; verificar con dobles y funciones de aptitud. |

La arquitectura no garantiza por sí sola las metas de desempeño y disponibilidad; deben validarse en el entorno del TEC.

## Verificación arquitectónica

En `tests/fitness/test_fitness_architecture.py` se definen dos funciones de aptitud: prohibir dependencias del dominio hacia capas externas y revisar el encapsulamiento de las entidades (atributos públicos y setters convencionales). Cada una incluye una prueba con una violación intencional. Estas comprobaciones apoyan, pero no sustituyen, la revisión del dominio rico y los contratos.
