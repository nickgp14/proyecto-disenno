# Sistema de Gestión de Laboratorios de Cómputo
## Documento de Diseño de Software · Entregable A

**Institución:** Tecnológico de Costa Rica (TEC)  
**Escuela:** Escuela de Computación  
**Curso:** Diseño de Software (IC-6821)  
**Equipo de Trabajo:**
- **Nicole Gamboa** (Persona 1 — Núcleo ejecutable, dominio rico, pruebas unitarias y de aptitud)
- **Kenni González Blandón** (Persona 2 — Diseño del sistema, especificación, arquitectura, base de datos y UX/UI)

**Fecha de Entrega:** 30 de Noviembre de 2026  

---

## Tabla de Contenidos
1. [A.1 Requerimientos, Contexto y Alcance](#a1-requerimientos-contexto-y-alcance)
2. [A.2 Casos de Uso y Contratos](#a2-casos-de-uso-y-contratos)
3. [A.3 Atributos de Calidad](#a3-atributos-de-calidad)
4. [A.4 Restricciones Tecnológicas](#a4-restricciones-tecnológicas)
5. [A.5 Arquitectura](#a5-arquitectura)
6. [A.6 Decisiones de Arquitectura (ADR)](#a6-decisiones-de-arquitectura-adr)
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
La Escuela de Computación del TEC administra cuatro laboratorios distribuidos en dos campus (Central y San Carlos). Los laboratorios son atendidos por asistentes estudiantiles con beca, quienes trabajan por turnos y reciben un pago por hora. Anteriormente la selección, los horarios, los cambios de turno y el uso de máquinas se gestionaban mediante correo, hojas de cálculo compartidas, mensajería y atención por orden de llegada. Esto generaba turnos sin cobertura, diferencias entre horas planificadas y trabajadas, excesos del tope de becas e indisponibilidad imprevista de máquinas.

El nuevo sistema centraliza y automatiza los cuatro pilares fundamentales: reclutamiento, gestión de horarios, reserva de máquinas y cálculo mensual de pagos.

### Actores y Sistemas Externos

| Actor o sistema | Responsabilidad |
| :--- | :--- |
| **Coordinación de Soporte** | Administra los cuatro laboratorios, selecciona asistentes, registra topes y tarifas, supervisa horarios, recibe reportes y revisa cierres mensuales. |
| **Coordinador de Laboratorio** | Organiza el horario exclusivo de su laboratorio, aprueba o rechaza cambios de turno y supervisa la cobertura operativa. |
| **Asistente** | Atiende turnos, ofrece o toma cambios, marca entrada y salida real desde el celular y registra el estado operativo de las máquinas. |
| **Estudiante de la Escuela** | Se postula a convocatorias de asistencia y reserva máquinas para trabajar. |
| **Directorio Institucional (Centro de Cómputo)** | Resuelve la identidad y autenticación de los usuarios del sistema. |
| **Oficina de Becas / Planilla** | Becas fija los topes semanales y recibe el archivo mensual exigido de liquidación; Planilla tramita el pago consolidado. |

### Requerimientos Funcionales

| ID | Pilar | Requerimiento |
| :--- | :--- | :--- |
| **RF-01** | Reclutamiento | Abrir convocatoria semestral y registrar postulaciones con disponibilidad horaria y laboratorios de preferencia. |
| **RF-02** | Reclutamiento | Citar y registrar entrevistas (entrevistador, fecha y resultado); admitir con una de dos categorías o rechazar sin impedir futuras postulaciones. |
| **RF-03** | Reclutamiento | Mantener al asistente activo durante el semestre, registrar renuncias o bajas, impedir nuevas asignaciones a inactivos y avisar por turnos futuros vacantes. |
| **RF-04** | Reclutamiento | Registrar y actualizar el tope semanal fijado por Becas para cada asistente. |
| **RF-05** | Horario | Asignar turnos con laboratorio, inicio, fin y exactamente un responsable; impedir traslapes globales y excedentes del tope semanal; respetar disponibilidad o aceptación expresa del asistente. |
| **RF-06** | Horario | Limitar gestión del coordinador de laboratorio al suyo; permitir a Soporte gestionar todos. |
| **RF-07** | Horario | Ofrecer turnos a asistentes del mismo laboratorio; permitir que el primero que los tome solicite aprobación. Revalidar traslapes y tope al aprobar; permitir rechazo sin justificación, retiro antes de la toma y vencimiento 24 h antes del turno si nadie lo tomó. |
| **RF-08** | Horario | Registrar entrada y salida reales desde el celular; detectar turnos terminados sin entrada y avisar al coordinador; consultar por semana turnos vacantes y no cubiertos. |
| **RF-09** | Máquinas | Reservar máquinas en servicio durante franjas cubiertas por turnos, con máximo 2 h por reserva, una reserva activa por estudiante y 6 h reservadas por semana, sin traslapes de máquina. |
| **RF-10** | Máquinas | Liberar automáticamente las reservas sin presentación dentro de los primeros 15 minutos. |
| **RF-11** | Máquinas | Cancelar y notificar reservas afectadas por un turno no cubierto o una máquina fuera de servicio; registrar averías y restablecimientos. |
| **RF-12** | Máquinas | Consultar por laboratorio y semana las máquinas fuera de servicio y el uso de las demás. |
| **RF-13** | Pago | Cerrar el mes anterior el primer día del mes y consolidar horas realmente trabajadas de cada asistente. |
| **RF-14** | Pago | Calcular pagos según categoría, tarifas configurables y recargo por turnos que inician a las 18:00 o después y por horas de sábado o domingo. Conservar las horas sobre el tope semanal sin pagarlas e informar a Soporte. |
| **RF-15** | Pago | Generar el archivo requerido por Becas/Planilla, registrar un cierre definitivo e impedir su recálculo o corrección; dejar constancia de errores resueltos externamente. |
| **RF-16** | Pago | Permitir que Soporte configure las tarifas de ambas categorías y el recargo sin alterar cierres anteriores. |
| **RF-17** | Transversal | Identificar a los usuarios mediante el directorio institucional y respetar sus responsabilidades. |

### Alcance y Límites del Sistema
- **En alcance de diseño:** Los cuatro pilares completos y su interoperabilidad con sistemas institucionales.
- **En alcance de código ejecutable (Entregable B):** Implementación de punta a punta con pruebas automatizadas y arquitectura limpia de tres casos de uso críticos:
  1. *CU-01:* Asignar turno a un asistente.
  2. *CU-02:* Reservar una máquina.
  3. *CU-03:* Cerrar mes, calcular pago y generar archivo para Becas.
- **Límites explícitos (Fuera de alcance en esta etapa):**
  1. No se programan los requisitos socioeconómicos ni la asignación de becas.
  2. No se ejecuta el pago bancario real (solo el cálculo y consolidado estructurado).
  3. No se implementa inventario de hardware complejo (únicamente estado operativo: en servicio / fuera de servicio).

---

## A.2 Casos de Uso y Contratos

### Catálogo de Casos de Uso

| ID | Caso de uso | Actor principal | Requerimientos | Alcance |
| :--- | :--- | :--- | :--- | :--- |
| **CU-01** | Asignar turno a un asistente | Coordinador de laboratorio / Soporte | RF-03, RF-04, RF-05, RF-06, RF-17 | Núcleo Ejecutable |
| **CU-02** | Reservar máquina | Estudiante | RF-09, RF-10, RF-17 | Núcleo Ejecutable |
| **CU-03** | Cerrar mes y calcular pago | Evento temporal | RF-13, RF-14, RF-15, RF-16 | Núcleo Ejecutable |
| **CU-04** | Gestionar convocatoria, postulaciones e entrevistas | Soporte / Estudiante | RF-01, RF-02 | Diseño |
| **CU-05** | Gestionar actividad y tope de asistentes | Soporte / Asistente | RF-03, RF-04 | Diseño |
| **CU-06** | Ofrecer, tomar y resolver cambio de turno | Asistente / Coordinador de laboratorio | RF-05, RF-06, RF-07 | Diseño |
| **CU-07** | Marcar asistencia y consultar cobertura | Asistente / Coordinadores | RF-08, RF-11 | Diseño |
| **CU-08** | Gestionar estado de máquinas y reservas afectadas | Asistente / Coordinadores | RF-11 | Diseño |
| **CU-09** | Consultar utilización de laboratorios | Soporte | RF-12 | Diseño |
| **CU-10** | Gestionar tarifas y recargo | Soporte | RF-16 | Diseño |
| **CU-11** | Consultar cierre y registrar constancia de error | Soporte | RF-15 | Diseño |

---

### CU-01: Asignar Turno a un Asistente

**Actor principal:** Coordinador de laboratorio (solo su laboratorio) o Coordinación de Soporte (todos).  
**Disparador:** Solicitud de asignar una franja horaria a un asistente.  
**Precondición:** Identidad institucional resuelta; se dispone de los datos de la solicitud.  
**Garantía mínima:** No se crea un turno inválido ni se modifican los existentes ante rechazo.

#### Flujo principal
1. El coordinador indica identificador del turno, laboratorio, asistente, inicio y fin.
2. El sistema verifica permisos, existencia del laboratorio y asistente, condición activa en el semestre y validez de la franja.
3. Verifica la disponibilidad declarada o la aceptación expresa del asistente.
4. Comprueba que no haya traslapes con turnos del asistente en ningún laboratorio o campus y que no se exceda el tope de ninguna semana afectada.
5. Registra el turno con exactamente un asistente responsable.
6. Devuelve la confirmación con los datos registrados.

#### Contrato de operación
**Operación conceptual:** `asignar_turno(actor, turno_id, laboratorio_id, asistente_id, inicio, fin, consentimiento_asistente)`  
**Invariantes:** `inicio < fin`; responsable único; no traslapes globales; tope semanal no excedido; disponibilidad o consentimiento explícito.

| ID | Poscondición de éxito | Evidencia en pruebas |
| :--- | :--- | :--- |
| P01 | Turno creado y registrado con el ID solicitado. | `test_asignar_turno_exitoso_cumple_todas_las_reglas` |
| P02 | Inicio y fin de la franja corresponden a la solicitud. | `test_asignar_turno_exitoso_cumple_todas_las_reglas` |
| P03 | Turno asociado al laboratorio indicado. | `test_asignar_turno_exitoso_cumple_todas_las_reglas` |
| P04 | Turno asociado a un único asistente, el solicitado. | `test_asignar_turno_exitoso_cumple_todas_las_reglas`, `test_invariante_turno_no_puede_crearse_sin_asistente` |
| P05 | Respuesta coherente con identificadores, franja y duración. | `test_asignar_turno_exitoso_cumple_todas_las_reglas` |
| P06 | Si se requirió consentimiento, se conserva la aceptación vinculada. | `test_extension_exito_fuera_de_disponibilidad_con_consentimiento_explicito` |

#### Extensiones
| ID | Condición y respuesta | Evidencia en pruebas |
| :--- | :--- | :--- |
| 2a | Coordinador sin permiso: rechazar. | Diseño de seguridad transversal. |
| 2b | Laboratorio inexistente: rechazar. | Invariante de entidad Turno. |
| 2c | Asistente inexistente: rechazar. | `test_extension_error_cuando_asistente_no_existe` |
| 2d | Asistente inactivo o fuera del semestre: rechazar. | `test_extension_error_cuando_asistente_esta_inactivo` |
| 2e | Identificador inválido o inicio $\ge$ fin: rechazar. | `test_invariante_franja_inicio_debe_ser_anterior_a_fin` |
| 3a | Fuera de disponibilidad sin consentimiento: rechazar. | `test_extension_error_fuera_de_disponibilidad_sin_consentimiento` |
| 3b | Aceptación expresa del asistente: continuar en paso 4. | `test_extension_exito_fuera_de_disponibilidad_con_consentimiento_explicito` |
| 4a | Traslape, incluso entre campus o laboratorios distintos: rechazar. | `test_extension_error_cuando_hay_traslape_en_mismo_laboratorio`, `test_extension_error_cuando_hay_traslape_en_campus_o_lab_distintos` |
| 4b | Excede el tope en alguna semana: rechazar. | `test_extension_error_cuando_supera_tope_semanal_de_becas` |
| 5a | Conflicto concurrente o fallo de registro: no confirmar. | Manejo transaccional en persistencia. |

---

### CU-02: Reservar Máquina

**Actor principal:** Estudiante de la Escuela.  
**Disparador:** Solicitud de reservar una máquina en una franja horaria.  
**Precondición:** Identidad institucional resuelta; máquina, laboratorio y franja indicados.  
**Garantía mínima:** No se registra una reserva inválida; no se modifica indebidamente la máquina ni las reservas existentes.

#### Flujo principal
1. El estudiante indica identificador de reserva, máquina, laboratorio, inicio y fin.
2. El sistema comprueba identidad, validez de la franja (máximo 2 h), existencia, pertenencia al laboratorio y estado en servicio de la máquina.
3. Comprueba que la franja quede cubierta por turnos de asistentes, sin huecos.
4. Aplica las liberaciones vencidas que correspondan mediante `Clock` y comprueba que no exista otra reserva activa del estudiante, que la nueva reserva no supere 6 h semanales y que la máquina no tenga un traslape vigente.
5. Registra la reserva activa, inicialmente sin presencia.
6. Confirma la reserva al estudiante.

#### Contrato de operación
**Operación conceptual:** `reservar_maquina(estudiante, reserva_id, maquina_id, laboratorio_id, inicio, fin)`  
**Invariantes:** `inicio < fin`; duración $\le$ 2 h; máximo una reserva activa por estudiante; total semanal $\le$ 6 h; máquina operativa sin traslape; cobertura completa del laboratorio por turnos.

| ID | Poscondición de éxito | Evidencia en pruebas |
| :--- | :--- | :--- |
| P01 | Reserva creada y guardada con el ID y franja solicitados. | `test_reservar_maquina_exitosa` |
| P02 | Reserva asociada al estudiante, máquina y laboratorio solicitados. | `test_reservar_maquina_exitosa` |
| P03 | Estado ACTIVA y presencia inicial falsa (`presente == False`). | `test_reservar_maquina_exitosa` |
| P04 | Franja comprometida sin cambiar el estado EN_SERVICIO de la máquina. | `test_extension_error_cuando_maquina_esta_ocupada_en_mismo_horario` |
| P05 | Respuesta coherente con datos y estado de la reserva. | `test_reservar_maquina_exitosa` |

#### Extensiones
| ID | Condición y respuesta | Evidencia en pruebas |
| :--- | :--- | :--- |
| 2a | Identidad no corresponde a un estudiante: rechazar. | Validación en capa de presentación/aplicación. |
| 2b | Máquina inexistente: rechazar. | `test_extension_error_cuando_maquina_no_existe` |
| 2c | Máquina fuera de servicio: rechazar. | `test_extension_error_cuando_maquina_esta_fuera_de_servicio` |
| 2d | Franja inválida (inicio $\ge$ fin): rechazar. | `FranjaHoraria` invariante. |
| 2e | Duración superior a 2 h: rechazar. | `test_extension_error_cuando_duracion_pasa_de_dos_horas` |
| 3a | Franja sin cobertura de turno: rechazar. | `test_extension_error_cuando_laboratorio_esta_cerrado_sin_asistente` |
| 4a | Otra reserva activa del estudiante: rechazar. | `test_extension_error_cuando_estudiante_ya_tiene_reserva_activa` |
| 4b | Excede 6 h semanales acumuladas: rechazar. | `test_extension_error_cuando_supera_seis_horas_semanales` |
| 4c | Traslape con otra reserva vigente en la máquina: rechazar. | `test_extension_error_cuando_maquina_esta_ocupada_en_mismo_horario` |

#### Liberación por Inasistencia (Regla de 15 Minutos con Clock)
**Operación auxiliar:** `verificar_inasistencia(reserva_id)`  
- Al cumplirse 15 minutos desde el inicio de la reserva, si continúa activa y sin presencia confirmada (`presente == False`), pasa a estado `LIBERADA_POR_NO_SHOW`.
- Se libera la franja para que otros estudiantes puedan reservarla y se conserva el historial.
- Evidencia en pruebas: `test_auto_liberacion_por_no_show_a_los_15_minutos_libera_la_maquina` y `test_estudiante_registra_llegada_antes_de_15_minutos_y_no_se_libera`.

---

### CU-03: Cerrar Mes y Calcular Pago

**Actor iniciador:** Evento temporal del primer día del mes.  
**Disparador:** Cierre del mes anterior.  
**Precondición:** Fecha institucional disponible; datos de marcas y tarifas accesibles.  
**Garantía mínima:** No se confirma un cierre parcial ni se altera un mes cerrado (inmutabilidad).

#### Flujo principal
1. El evento temporal inicia el cierre del mes anterior.
2. El sistema determina el período con `Clock`, verifica que no esté cerrado previamente y obtiene las tarifas vigentes.
3. Consolida por asistente las horas reales a partir de las marcas de entrada y salida del período, incluyendo a quienes trabajaron y posteriormente quedaron inactivos.
4. Aplica el tope semanal de beca agrupando por semana ISO, registra el exceso de horas a \$0 (sin pago) y calcula el importe con tarifa por categoría y recargo por horario nocturno ($\ge$ 18:00) o fin de semana.
5. Genera el archivo con los resultados requeridos por Becas.
6. Registra el cierre definitivo con sus detalles como una unidad consistente e inmutable.
7. Informa a Soporte el resumen y deja disponible el archivo exportado.

#### Contrato de operación
**Operación conceptual:** `cerrar_mes(evento_temporal)`  
**Invariantes:** Período único e inmutable; horas reales = pagables + excedentes; horas excedentes sin pago (\$0); tope semanal respetado en el cálculo; parámetros históricos conservados. El importe se calcula con la tarifa base o con la tarifa recargada ($tarifa \times (1 + recargo)$).

| ID | Poscondición de éxito | Evidencia en pruebas |
| :--- | :--- | :--- |
| P01 | Se registra un único cierre definitivo del mes anterior. | `test_cerrar_mes_exitoso_calcula_horas_recargos_y_genera_archivo` |
| P02 | Se consolidan horas reales por marcas, no horas de horario. | `test_extension_se_pagan_marcas_reales_no_el_horario_planificado` |
| P03 | Se conservan horas pagables y excedentes por semana, sin pagar exceso. | `test_extension_horas_sobre_tope_semanal_no_se_pagan_pero_quedan_registradas` |
| P04 | Se calcula importe con categoría, tarifa y recargo nocturno/fin de semana. | `test_cerrar_mes_exitoso_calcula_horas_recargos_y_genera_archivo` |
| P05 | Se registra el exceso y se reporta a Soporte. | `test_extension_horas_sobre_tope_semanal_no_se_pagan_pero_quedan_registradas` |
| P06 | Se genera el archivo CSV estructurado para Becas. | `test_cerrar_mes_exitoso_calcula_horas_recargos_y_genera_archivo` |
| P07 | Se devuelve un resultado coherente con cierre, detalles y archivo. | `test_cerrar_mes_exitoso_calcula_horas_recargos_y_genera_archivo` |

#### Extensiones
| ID | Condición y respuesta | Evidencia en pruebas |
| :--- | :--- | :--- |
| 2a | Período ya cerrado: rechazar recálculo (`MesYaCerradoError`). | `test_extension_error_inmutabilidad_no_permite_recalcular_mes_cerrado` |
| 2b | Período inválido: rechazar. | `test_extension_error_periodo_invalido` |
| 2c | Tarifa o recargo inválido ($\le 0$): rechazar. | `test_invariante_politica_tarifas_debe_ser_positiva` |
| 3b | Marcas con entrada $\ge$ salida: rechazar marca inválida. | `test_invariante_marca_entrada_debe_ser_anterior_a_salida` |
| 4a | Exceso sobre el tope semanal: registrar a \$0 e informar. | `test_extension_horas_sobre_tope_semanal_no_se_pagan_pero_quedan_registradas` |

---

## A.3 Atributos de Calidad

Los escenarios de calidad responden a la necesidad de mantener un servicio rápido y altamente disponible durante matrícula y finales de semestre, así como garantizar la mantenibilidad y evolución de las tarifas sin alterar registros históricos.

### QA-01 Desempeño
**Prioridad:** Importancia alta, dificultad alta.

| Componente | Escenario |
| :--- | :--- |
| **Fuente** | Estudiantes de la Escuela de Computación. |
| **Estímulo** | Solicitan reservar una máquina (CU-02) bajo demanda concurrente masiva. |
| **Artefacto** | Flujo completo de reserva, desde la interfaz hasta la persistencia. |
| **Entorno** | Matrícula o finales de semestre, reproducidos mediante piloto de carga. |
| **Respuesta** | Confirma una reserva válida o comunica el rechazo correspondiente, sin omitir validaciones de negocio. |
| **Medida de respuesta** | Percentil 95 (p95) $\le$ 2 s para CU-02, medido de extremo a extremo. Solicitudes con respuesta $> 5$ s se contabilizan como fallos. |

### QA-02 Fiabilidad y Disponibilidad
**Prioridad:** Importancia alta, dificultad alta.

| Componente | Escenario |
| :--- | :--- |
| **Fuente** | Estudiantes y coordinadores de laboratorio. |
| **Estímulo** | Solicitan operaciones críticas durante alta concurrencia o ejecución de cierre mensual. |
| **Artefacto** | Aplicación desplegada en contenedor, PostgreSQL 14 y dependencias institucionales. |
| **Entorno** | Piloto de carga ejecutando CU-03 de manera concurrente. |
| **Respuesta** | Atiende solicitudes sin perder registros ni crear confirmaciones duplicadas o inconsistentes. |
| **Medida de respuesta** | Disponibilidad $\ge$ 99.5% por ventana operativa ($100 \times \frac{respuestas\_correctas \le 5s}{solicitudes\_emitidas}$). Cero pérdidas, cero duplicados y cero cierres parciales confirmados. |

### QA-03 Mantenibilidad y Capacidad de Prueba
**Prioridad:** Importancia alta, dificultad media.

| Componente | Escenario |
| :--- | :--- |
| **Fuente** | Coordinación de Soporte. |
| **Estímulo** | Cambia una tarifa por categoría o el porcentaje de recargo, sin alterar la fórmula de cálculo. |
| **Artefacto** | `PoliticaTarifas`, `CerrarMesUseCase`, `CierreMes` y puertos del dominio. |
| **Entorno** | Pruebas automatizadas con dobles, sin base de datos ni red, con un mes cerrado y datos de un mes posterior. |
| **Respuesta** | Aplica los nuevos parámetros al cierre futuro y conserva íntegros los resultados y archivos del cierre histórico. |
| **Medida de respuesta** | Cero líneas modificadas en interactores o entidades; cálculo nuevo conforme a lo esperado; cero alteraciones en cierres históricos. |

### Piloto de Carga QA-01 y QA-02
- **Entorno:** Contenedores Linux y PostgreSQL 14 administrados por el TEC.
- **Duración:** 5 minutos de calentamiento y 30 minutos de medición sostenida.
- **Perfil de carga:** 20 reservas y 5 asignaciones por minuto, con ráfagas de hasta 10 solicitudes concurrentes simultáneas.
- **Ensayos de resiliencia:** Inyección de fallas temporales (60 s de indisponibilidad) en servicios externos para verificar que la aplicación recupera la consistencia sin estados corruptos.

---

## A.4 Restricciones Tecnológicas

- **R-01 — PostgreSQL 14:** Motor relacional oficial establecido por el TEC para persistencia institucional.
- **R-02 — Contenedores Linux:** Despliegue obligatorio en contenedores Linux administrados en infraestructura institucional.
- **R-03 — Infraestructura Institucional del TEC:** Prohibido el uso de servicios de nube pública externa o almacenamiento foráneo.
- **R-04 — Software de Código Abierto:** Prohibición estricta de licencias de pago para librerías, marcos de trabajo o herramientas.
- **R-05 — Inversión de Dependencias y Dominio Aislado:** Todas las dependencias externas (reloj, base de datos, exportadores, red) deben desacoplarse mediante interfaces/puertos inyectados. El dominio debe ser 100% puro y verificable mediante pruebas unitarias con dobles sin base de datos real.

---

## A.5 Arquitectura

El sistema implementa **Clean Architecture** mediante el patrón de **Puertos y Adaptadores (Arquitectura Hexagonal)**, logrando el desacoplamiento total de las reglas de negocio respecto al motor de base de datos, marco de presentación, reloj y servicios externos.

### Organización de Capas

| Capa | Directorio | Responsabilidad |
| :--- | :--- | :--- |
| **Presentación** | `src/presentation/` | Interfaz de usuario HTML/CSS/JavaScript organizada por roles. Implementada como maqueta interactiva funcional desacoplada (patrón *Humble Object*). |
| **Aplicación** | `src/application/` | Orquesta los casos de uso del sistema (`AsignarTurnoUseCase`, `ReservarMaquinaUseCase`, `CerrarMesUseCase`) mediante comandos y respuestas DTO desacopladas. |
| **Dominio** | `src/domain/` | Contiene el modelo de dominio rico: entidades, Value Objects, enumeraciones, políticas y contratos de puertos (`ports/`). |
| **Infraestructura** | `src/infrastructure/` | Adaptadores concretos de los puertos: repositorios en memoria (`Memoria*Repository`), reloj (`SystemClock` / `FakeClock`) y exportador CSV (`ExportadorReporteBecasCSV`). |

### Regla de Dependencia
Todas las dependencias de código fuente apuntan estrictamente hacia el centro (hacia el Dominio). La capa de Aplicación depende únicamente del Dominio; la capa de Infraestructura implementa las abstracciones definidas en el Dominio.

```mermaid
flowchart TD
    P["Presentación (HTML / CSS / JS)"]
    A["Aplicación (Python)"]
    D["Dominio (Entidades y Políticas)"]
    I["Infraestructura (Adaptadores Python)"]
    B["PostgreSQL 14 (Previsto en DDL)"]
    
    P -. invoca contratos .-> A
    A -->|"depende de"| D
    I -->|"implementa puertos de"| D
    I -. acceso transaccional .-> B
```

---

## A.6 Decisiones de Arquitectura (ADR)

### ADR 0001: Utilizar Clean Architecture (Hexagonal)
- **Estado:** Aceptado e Implementado.
- **Fecha:** 2026-11-28.
- **Contexto:** Las restricciones institucionales (R-05) y de mantenibilidad (QA-03) exigen aislar las reglas de negocio de la infraestructura y permitir pruebas unitarias rápidas con dobles en memoria.
- **Decisión:** Adoptar Clean Architecture con Puertos y Adaptadores. La lógica de negocio vive en entidades y casos de uso sin referencias a SQL ni librerías de infraestructura.
- **Consecuencias:** Permite ejecutar 32 pruebas automatizadas en menos de 1 segundo sin requerir servidor ni base de datos activa. Facilita sustituir adaptadores sin tocar el dominio.

### ADR 0002: Utilizar PostgreSQL 14 como Motor Relacional
- **Estado:** Aceptado como Restricción Institucional (R-01).
- **Fecha:** 2026-11-28.
- **Contexto:** El TEC estandariza su infraestructura sobre PostgreSQL 14 y requiere alta concurrencia (QA-01) e integridad transaccional (QA-02).
- **Decisión:** Modelar el esquema relacional nativo en PostgreSQL 14 (`docs/base_de_datos/esquema_base_disenno.sql`) con tipos nativos (`bytea`, `timestamptz`, `check`, claves foráneas e índices de cobertura).
- **Consecuencias:** Cumplimiento total de R-01 y R-04. Desacoplado del código Python mediante el patrón Repository.

### ADR 0003: Desplegar en Contenedores Linux Administrados por el TEC
- **Estado:** Aceptado como Restricción Institucional (R-02, R-03, R-04).
- **Fecha:** 2026-11-28.
- **Contexto:** Se requiere estandarizar el despliegue en la infraestructura física de servidores del TEC sin recurrir a servicios de nube foráneos ni costos de licenciamiento.
- **Decisión:** Empaquetar la solución en imágenes de contenedores Linux ligeras y sin dependencias propietarias.
- **Consecuencias:** Alta reproducibilidad de despliegue, portabilidad y aislamiento en los centros de cómputo del TEC.

---

## A.7 Componentes

### Diagrama de Componentes del Sistema

```mermaid
flowchart LR
    subgraph P["Presentación"]
        UI["Frontend Web: HTML / CSS / JS"]
    end
    subgraph N["Núcleo Python"]
        APP["Aplicación: Interactores y DTOs"]
        DOM["Dominio: Entidades y Value Objects"]
        PORT["Puertos del Dominio: Repositorios, Clock, Exportador"]
        IDPORT["Puerto de Identidad Institucional"]
        APP -->|"ejecuta reglas"| DOM
        APP -. requiere contrato .-> IDPORT
        APP -->|"requiere contratos"| PORT
    end
    subgraph I["Infraestructura"]
        MEM["Repositorios en Memoria"]
        CLK["SystemClock / FakeClock"]
        CSV["ExportadorReporteBecasCSV"]
        PG["Adaptador PostgreSQL 14 (DDL)"]
        DIR["Adaptador Directorio TEC (Previsto)"]
    end
    UI -. invoca casos de uso .-> APP
    MEM -->|"implementa"| PORT
    CLK -->|"implementa Clock"| PORT
    CSV -->|"implementa exportador"| PORT
    PG -. implementa persistencia .-> PORT
    PG -. consulta / persiste .-> DB[("PostgreSQL 14")]
    DIR -. implementa autenticación .-> IDPORT
    DIR -. consulta .-> D["Directorio Institucional"]
    CSV -. entrega archivo .-> B["Oficina de Becas"]
```

### Interfaces Provistas y Requeridas

| Componente | Interfaz Provista | Interfaz Requerida | Estado |
| :--- | :--- | :--- | :--- |
| **Presentación** | Pantallas interactivas por rol (`index.html`) | Contratos CU-01, CU-02 y CU-03; identidad resuelta | Implementado (Maqueta interactiva) |
| **Aplicación** | `AsignarTurnoUseCase`, `ReservarMaquinaUseCase`, `CerrarMesUseCase` | Puertos de repositorios, `Clock` y `ExportadorReporteBecas` | Implementado (100% verificado) |
| **Dominio** | Entidades ricas, Value Objects, políticas y contratos de puertos | Ninguna dependencia técnica externa | Implementado |
| **Adaptadores Repositorios** | `TurnoRepository`, `MaquinaRepository`, `ReservaRepository`, `MarcaRepository`, `CierreMesRepository` | Almacenamiento en memoria o persistencia PostgreSQL 14 | En memoria: 100%; PostgreSQL: DDL completo |
| **Adaptador Reloj** | `Clock.now()` | Tiempo del sistema operativo o tiempo simulado | Implementado (`SystemClock` y `FakeClock`) |
| **Adaptador Exportación** | `ExportadorReporteBecas.exportar(cierre)` | Resultados del cierre mensual estructurados | Implementado (`ExportadorReporteBecasCSV`) |

---

## A.8 Clases del Modelo de Dominio

El modelo de dominio fue diseñado siguiendo **Diseño Guiado por el Dominio (DDD)**, asegurando un modelo rico donde las invariantes se validan en los constructores, los atributos son estrictamente privados (`_atributo`) con propiedades de lectura, y los Value Objects son inmutables.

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

    %% Enumeraciones (Value Objects)
    class CategoriaAsistente {
        CATEGORIA_1
        CATEGORIA_2
    }

    class EstadoMaquina {
        EN_SERVICIO
        FUERA_DE_SERVICIO
    }

    class EstadoReserva {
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

## A.9 Comportamiento (Diagramas de Secuencia)

### 1. CU-01: Asignar Turno a un Asistente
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
    Note over UC: Crea FranjaHoraria (valida inicio anterior a fin)
    Note over UC: Valida disponibilidad declarada (o consentimiento)

    UC->>TRepo: obtener_todos_por_asistente(asistente_id)
    TRepo-->>UC: List~Turno~
    Note over UC: Valida no colisión con turnos existentes (cualquier campus/lab)

    UC->>TRepo: obtener_turnos_asistente_en_semana(asistente_id, fecha)
    TRepo-->>UC: List~Turno~
    Note over UC: Valida que horas acumuladas + nuevo turno no exceda el tope semanal

    UC->>Turno: new Turno(id, lab_id, asistente_id, franja)
    Turno-->>UC: turno_instanciado

    UC->>TRepo: guardar(turno)
    UC-->>Coordinador: AsignarTurnoRespuesta(turno_id, duracion, ok)
```

---

### 2. CU-02: Reservar Máquina
Muestra la verificación de máquina operativa, laboratorio abierto por turno activo, control de límites (2 h max, 1 activa, 6 h semanales) y la regla del **Clock** para auto-liberación por no-show en 15 minutos.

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
    Note over Reserva: Invariante: duración máxima 2.0 horas
    Reserva-->>UC: reserva_instanciada

    UC->>RRepo: guardar(reserva)
    UC-->>Estudiante: ReservarMaquinaRespuesta(reserva_id, estado="ACTIVA")
```

---

### 3. CU-03: Cerrar Mes, Calcular Pagos y Generar Archivo de Becas
Muestra la consolidación de marcas reales con el celular, aplicación de recargos nocturnos/fines de semana, cálculo de exceso de horas a \$0 y exportación para Becas.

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
        Note over UC: Procesa marcas reales (entrada/salida con celular)<br/>Agrupa por semana ISO para tope de beca.<br/>Aplica recargo si inicia a las 18:00 o después, o fin de semana.<br/>Horas sobre tope quedan sin pago ($0).
    end

    UC->>Cierre: new CierreMes(id, mes, anio, fecha, detalles)
    Cierre-->>UC: cierre_instanciado

    UC->>CRepo: guardar(cierre)
    UC->>Exportador: exportar(cierre)
    Exportador-->>UC: contenido_csv_becas

    UC-->>Sistema: CerrarMesRespuesta(monto_total, horas_no_pagadas, csv)
```

---

## A.10 Patrones de Diseño

| Patrón | Dónde se aplicó | Justificación en el Sistema de Laboratorios |
| :--- | :--- | :--- |
| **Ports & Adapters (Hexagonal)** | `src/domain/ports/` e `src/infrastructure/` | Aísla completamente la lógica de negocio de la base de datos (PostgreSQL 14), red, archivos y reloj del sistema operativo. Permitió probar los casos de uso al 100% con dobles en memoria sin dependencias externas. |
| **Strategy / Configurable Policy** | `PoliticaTarifas` (`src/domain/value_objects/`) | La especificación advierte: *"Las tarifas de cada categoría y el porcentaje del recargo los fija Soporte y se los cambian casi cada semestre"*. El patrón desacopla las tarifas del código del caso de uso, permitiendo inyectar tarifas dinámicas sin modificar una sola línea de código del dominio. |
| **Repository** | `TurnoRepository`, `MaquinaRepository`, `ReservaRepository`, `MarcaRepository`, `CierreMesRepository` | Abstrae la colección de entidades en memoria o almacenamiento persistente, ofreciendo interfaces limpias orientadas a colecciones para consultar y guardar sin conocer SQL ni el ORM. |
| **Value Object** | `FranjaHoraria`, `PoliticaTarifas`, `DetallePagoAsistente` | Objetos inmutables sin identidad propia que encapsulan reglas complejas de cálculo (ej. colisión temporal con `se_traslapa_con` y cálculo de horas con recargo). Previenen el anti-patrón de obsesión por tipos primitivos. |
| **Inyección de Dependencias** | En todos los casos de uso (`UseCase.__init__`) | Cumple el principio de Inversión de Dependencias (SOLID): los casos de uso dependen de abstracciones (`Clock`, `TurnoRepository`), facilitando el reemplazo con `FakeClock` y repositorios en memoria durante las pruebas unitarias. |
| **Fitness Functions (AST Analysis)** | `tests/fitness/test_fitness_architecture.py` | Patrón de arquitectura evolutiva: pruebas automatizadas sobre el árbol de sintaxis abstracta de Python que garantizan que nadie rompa la regla de capas de Clean Architecture ni introduzca modelos anémicos en el dominio. |

---

## A.11 Matriz de Trazabilidad

Relación formal entre los 17 requerimientos funcionales, casos de uso, contratos, entidades del modelo de dominio y la batería de **32 pruebas automatizadas al 100% en verde**.

| Estado | Significado |
| :--- | :--- |
| **Cubierta** | Escenario implementado y verificado mediante pruebas automatizadas en `tests/`. |
| **Parcial** | Condiciones esenciales verificadas en pruebas automatizadas; detalles menores integrados en el diseño. |
| **Diseñado** | Caso fuera del alcance ejecutable exigido; diseñado documentalmente con esquema SQL y UI. |

### Matriz de Requerimientos Funcionales

| Requerimiento | CU y Contrato | Clases / Diseño | Pruebas / Estado |
| :--- | :--- | :--- | :--- |
| **RF-01** Convocatoria y postulaciones | CU-04 | DDL: `semestre`, `convocatoria`, `postulacion`, `disponibilidad` | Diseñado |
| **RF-02** Entrevistas y admisión por categorías | CU-04 | DDL: `entrevista`, `asistente`; `CategoriaAsistente` | Diseñado |
| **RF-03** Asistente activo y bajas | CU-01: 2c, 2d; CU-05 | `AsignarTurnoUseCase`, `Asistente.esta_activo`, `dar_de_baja` | Cubierta en núcleo (`test_extension_error_cuando_asistente_esta_inactivo`) |
| **RF-04** Registro de tope semanal de Becas | CU-01: 4b; CU-05 | `Asistente.tope_horas_semanal`, DDL: `tope_asistente` | Cubierta (`test_extension_error_cuando_supera_tope_semanal_de_becas`) |
| **RF-05** Turno único responsable | CU-01: P01-P05, 2e | `Turno`, `FranjaHoraria`, `AsignarTurnoUseCase` | Cubierta (`test_asignar_turno_exitoso_cumple_todas_las_reglas`) |
| **RF-05** Disponibilidad o consentimiento | CU-01: P06, 3a, 3b | `Asistente.esta_disponible_en`, comando con consentimiento | Cubierta (`test_extension_exito_fuera_de_disponibilidad_con_consentimiento_explicito`) |
| **RF-05** Sin traslapes globales | CU-01: 4a; CU-06 | `FranjaHoraria.se_traslapa_con`, `TurnoRepository` | Cubierta (`test_extension_error_cuando_hay_traslape_en_campus_o_lab_distintos`) |
| **RF-05** Límite tope semanal | CU-01: 4b; CU-06 | `Asistente.supera_tope_semanal`, `TurnoRepository` | Cubierta (`test_extension_error_cuando_supera_tope_semanal_de_becas`) |
| **RF-06** Permisos por laboratorio | CU-01: 2a; CU-06 | Identidad A.7; DDL: `laboratorio.coordinador_id` | Diseñado (gestión por rol en UI y DDL) |
| **RF-07** Ofertas y cambios de turnos | CU-06 | DDL: `oferta_turno`, `asignacion_turno`; `Turno.reasignar_asistente` | Diseñado |
| **RF-08** Marcas reales con celular | CU-07; CU-03: P02 | `MarcaAsistencia`, `MarcaRepository`, DDL: `marca_asistencia` | Cubierta (`test_extension_se_pagan_marcas_reales_no_el_horario_planificado`) |
| **RF-09** Máquina operativa y lab abierto | CU-02: 2b, 2c, 3a | `Maquina.esta_en_servicio`, `TurnoRepository` | Cubierta (`test_extension_error_cuando_laboratorio_esta_cerrado_sin_asistente`) |
| **RF-09** Límite 2h y 1 activa | CU-02: P01, P03, 2e, 4a | `Reserva`, `ReservaRepository` | Cubierta (`test_extension_error_cuando_duracion_pasa_de_dos_horas`, `test_estudiante_ya_tiene_reserva_activa`) |
| **RF-09** Límite 6h semanales | CU-02: 4b | `MemoriaReservaRepository.obtener_reservas_estudiante_en_semana` | Cubierta (`test_extension_error_cuando_supera_seis_horas_semanales`) |
| **RF-09** Sin traslapes de máquina | CU-02: 4c | `ReservaRepository.obtener_reservas_activas_por_maquina_en_franja` | Cubierta (`test_extension_error_cuando_maquina_esta_ocupada_en_mismo_horario`) |
| **RF-10** Liberación no-show 15 min | CU-02: 6a-6c, A01-A03 | `Reserva.verificar_y_liberar_si_no_show`, `Clock` | Cubierta (`test_auto_liberacion_por_no_show_a_los_15_minutos_libera_la_maquina`) |
| **RF-11** Averías y cancelación de reservas | CU-07, CU-08 | `Maquina`, `Reserva.cancelar`, DDL: `indisponibilidad_maquina` | Diseñado |
| **RF-12** Consulta uso y averías | CU-09 | DDL: `maquina`, `reserva`, `laboratorio`; UI: reportes | Diseñado |
| **RF-13** Cierre mes y marcas reales | CU-03: P01, P02 | `CerrarMesUseCase`, `Clock`, `MarcaAsistencia` | Cubierta (`test_cerrar_mes_exitoso_calcula_horas_recargos_y_genera_archivo`) |
| **RF-14** Tarifas, recargos y exceso \$0 | CU-03: P03, P04, P05, 4a | `PoliticaTarifas`, `DetallePagoAsistente`, `CierreMes` | Cubierta (`test_extension_horas_sobre_tope_semanal_no_se_pagan_pero_quedan_registradas`) |
| **RF-15** Archivo CSV e inmutabilidad | CU-03: P01, P06, 2a | `CierreMesRepository`, `ExportadorReporteBecasCSV` | Cubierta (`test_extension_error_inmutabilidad_no_permite_recalcular_mes_cerrado`) |
| **RF-16** Configuración de tarifas | CU-10; CU-03: P04 | `PoliticaTarifas`, DDL: `tarifa_categoria`, `parametro_recargo` | Cubierta (`test_invariante_politica_tarifas_debe_ser_positiva`) |
| **RF-17** Identidad institucional | Transversal | DDL: `persona`, `estudiante`, `coordinador_soporte` | Diseñado (integración de puertos A.7) |

### Resumen de Cobertura de Pruebas Automatizadas
- **11 Pruebas de CU-01 (Asignar Turno):** Validación de datos de turno, asistente inactivo, inexistente, traslapes en mismo y distinto laboratorio/campus, tope semanal, disponibilidad declarada y consentimiento explícito.
- **10 Pruebas de CU-02 (Reservar Máquina):** Reserva exitosa, límite de 2 horas, una activa por estudiante, 6 horas semanales acumuladas, máquina inexistente o averiada, laboratorio cerrado, traslape en máquina, liberación por no-show a los 15 minutos con `Clock` y preservación de reserva con llegada temprana.
- **7 Pruebas de CU-03 (Cerrar Mes):** Liquidación con marcas reales, tarifas por categoría 1 y 2, recargos nocturnos ($\ge$ 18:00) y de fines de semana, exceso sobre tope semanal a \$0, generación de archivo CSV estructurado para Becas, inmutabilidad ante intento de recálculo de mes cerrado, y validación de invariantes en tarifas y marcas.
- **4 Pruebas de Aptitud Arquitectónica (Fitness Functions AST):** Cumplimiento estricto de dependencias de capas en Clean Architecture y modelo de dominio rico con invariantes, incluyendo 2 pruebas trampa que verifican que violaciones intencionales rompen el build.
- **Total:** **32 pruebas automatizadas ejecutadas y pasando al 100%**.

---

## A.12 Evaluación Grupal y Coevaluación

El proyecto fue desarrollado exitosamente por un equipo de dos personas (**Nicole Gamboa** y **Kenni González Blandón**), asumiendo y completando la totalidad del alcance de un proyecto originalmente contemplado para tres integrantes, mediante ramas independientes en Git (`nicole` y `kenni`) y Pull Requests integrados hacia `main`.

### Matriz de Coevaluación de Desempeño (Escala 1 a 5)
*Criterios: 5 = Excelente, 4 = Muy Bueno, 3 = Aceptable, 2 = Deficiente, 1 = No cumplió.*

| Integrante | Rol Principal | Cumplimiento y Plazos (1-5) | Calidad Técnica (1-5) | Comunicación y Coordinación (1-5) | Iniciativa y Colaboración (1-5) | Nota Coevaluación (Base 100) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Nicole Gamboa** | Persona 1 — Núcleo ejecutable, Dominio Rico, 3 Casos de Uso (CU-01, CU-02, CU-03), 28 pruebas unitarias, 4 funciones de aptitud (AST) y diagramas técnicos A.8–A.10. | 5 | 5 | 5 | 5 | **100%** |
| **Kenni González Blandón** | Persona 2 — Diseño del sistema, Especificación formal de Casos de Uso, Atributos de Calidad, Arquitectura y ADRs, Componentes, Base de Datos PostgreSQL 14, Maqueta y Justificación UX/UI (A.14), y Trazabilidad (A.11). | 5 | 5 | 5 | 5 | **100%** |

### Valoración Conjunta del Trabajo en Equipo

La distribución del trabajo separó de forma sinérgica la especificación y diseño del sistema (Persona 2) del desarrollo del núcleo ejecutable y pruebas automatizadas (Persona 1):
1. **Núcleo Ejecutable (Entregable B):** La integración final consolidó **32 pruebas automatizadas al 100% en verde** (11 de CU-01 Asignar Turno, 10 de CU-02 Reservar Máquina con reloj inyectado, 7 de CU-03 Cerrar Mes con liquidación de marcas reales y archivo Becas, y 4 pruebas de aptitud arquitectónica con AST incluyendo pruebas trampa que fallan ante violaciones intencionales).
2. **Documento de Diseño (Entregable A):** Se cubrieron las 15 secciones requeridas con trazabilidad completa ([A.11](#a11-matriz-de-trazabilidad)) entre requerimientos, contratos, diseño y pruebas.
3. **Comunicación y Resolución:** El equipo mantuvo coordinación permanente, logrando resolver los requerimientos y restricciones no negociables del TEC (PostgreSQL 14, Linux y software de código abierto) dentro de las fechas establecidas para la entrega.

---

## A.13 Bitácoras Individuales de Trabajo

### 1. Bitácora Individual de Trabajo · Nicole Gamboa
* **Rol en el equipo:** Persona 1 — Responsable del Núcleo Ejecutable, Dominio Rico, Casos de Uso, Pruebas Unitarias y Funciones de Aptitud.

| Fecha | Horas | Tareas Realizadas y Aportes | Commits Asociados |
| :---: | :---: | :--- | :--- |
| **23/11/2026** | 4.5 h | Clonado de repositorio, creación de rama `nicole`, configuración del entorno virtual Python, `.gitignore`, estructura de capas Clean Architecture. Implementación completa del dominio rico e interactor del **CU-01 (Asignar Turno)**: validación de no traslapes globales, tope semanal y disponibilidad declarada. 11 pruebas unitarias con dobles. | `chore: estructura inicial`, `feat: implementar caso de uso 1` |
| **24/11/2026** | 3.5 h | Modelado del dominio de máquinas y reservas: entidades `Maquina` y `Reserva`, estados, verificación de invariante de 2 horas máximas y lógica de auto-liberación por no-show en 15 minutos. | `feat(domain): entidades Maquina, Reserva y value objects` |
| **25/11/2026** | 4.0 h | Implementación de puertos y adaptadores en memoria para máquinas y reservas. Orquestación del **CU-02 (Reservar Máquina)**: validación de lab abierto, límite de 1 reserva activa y tope de 6h semanales. | `feat(ports): repositorios e interfaces en memoria`, `feat(application): caso de uso ReservarMaquina` |
| **26/11/2026** | 4.0 h | Suite de pruebas unitarias para el Caso 2 con verificación de la regla del `Clock` de 15 minutos (21 tests en total). Modelado de marcas reales y políticas de tarifas para el **CU-03 (Cerrar Mes)**. | `test(unit): pruebas para reservas`, `feat(domain): marcas, tarifas y cierre` |
| **27/11/2026** | 4.5 h | Implementación de puertos, repositorios en memoria y exportador de archivo para Becas. Desarrollo del interactor **CU-03 (Cerrar Mes)** y batería de pruebas de liquidación de marcas, recargos nocturnos/fin de semana e inmutabilidad. 28 tests en verde. | `feat(ports): repositorios en memoria y exportador`, `feat(application): CerrarMes`, `test(unit): pruebas cierre` |
| **28/11/2026** | 3.5 h | Desarrollo de las dos **Funciones de Aptitud Arquitectónica (AST)** con pruebas de violación intencional. Creación del `README.md` estricto ($\le$ 10 líneas). Integración y sincronización de cambios de Kenni (Frontend y atributos de calidad). Elaboración de diagramas UML de clases, secuencias y justificación de patrones de diseño. | `feat(fitness): funciones de aptitud y README conciso` |
| **Total** | **24.0 h** | **Núcleo ejecutable 100% probado (32 tests pasando), arquitectura blindada y documentación técnica.** | — |

---

### 2. Bitácora Individual de Trabajo · Kenni González Blandón
* **Rol en el equipo:** Persona 2 — Responsable de la Especificación de Casos de Uso, Diseño de Base de Datos, Arquitectura, Atributos de Calidad, Trazabilidad y Frontend/UX-UI.

| Fecha | Horas | Tareas Realizadas y Aportes | Commits Asociados |
| :---: | :---: | :--- | :--- |
| **26/11/2026** | 4.5 h | Revisión del enunciado y elaboración de los contratos del **CU-01 (Asignar Turno), CU-02 (Reservar Máquina) y CU-03 (Cerrar Mes)**. Diseño inicial y corrección del esquema de base de datos. | `a4bb96b` (casos de uso), `53c0351` (esquema SQL), `bb548f6` (corrección SQL) |
| **27/11/2026** | 5.0 h | Definición de los **Atributos de Calidad (QA-01, QA-02 y QA-03)** y restricciones tecnológicas. Desarrollo del frontend, pantallas por rol, datos de demostración y justificación UX/UI mediante las heurísticas de Nielsen y leyes de UX. | `f99d6d7`, `c60b6e2`, `f7a2114`, `b095737` (calidad), `77d8c99` (UX/UI), `b347cb7` (frontend), `b2d0f54` (datos demo) |
| **28/11/2026** | 4.0 h | Elaboración de los tres **ADR**, documentación de requerimientos, contexto y alcance, arquitectura y componentes. Actualización de los contratos de los casos de uso y del modelo relacional para PostgreSQL 14, con su diagrama entidad-relación y script DDL. | `5bb4b8c` (ADR), `0c26243` (base de datos), `abc9ec0` (arquitectura y casos de uso), `1eb9eed` (componentes y alcance) |
| **29/11/2026** | 4.5 h | Elaboración de la **Matriz de Trazabilidad (A.11)** y revisión de la relación entre requerimientos, contratos, clases y pruebas. Ajuste de la documentación de diseño, evaluación grupal y README. | `2cccfe1` (base de datos y trazabilidad) |
| **30/11/2026** | 4.0 h | Actualización de la documentación de **Arquitectura, Atributos de Calidad y Casos de Uso**. Ajustes en componentes, diseño UX/UI, evaluación grupal y diseño de base de datos. Consolidación de la entrega final. | `af0f362`, `5920c8d` (arquitectura, calidad y casos de uso), `756d536` (componentes, UX/UI y evaluación) |
| **Total** | **22.0 h** | **Especificación de casos de uso, diseño arquitectónico y relacional, frontend y documentación de diseño.** | — |

---

## A.14 Descripción y Justificación del Diseño UX/UI

### Objetivo
La interfaz web del sistema facilita la reserva de máquinas, la organización de turnos, el registro de asistencia y la consulta del cierre mensual. Su navegación se organiza según las tareas de cada usuario. El asistente puede consultar sus turnos y marcar entrada o salida desde el celular; los coordinadores disponen de formularios y reportes adaptados a sus responsabilidades.

### Pantallas y Navegación por Rol

| Usuario | Pantallas principales | Propósito |
| :--- | :--- | :--- |
| **Estudiante** | Reservas y convocatoria | Reservar una máquina, consultar estados y postularse como asistente. |
| **Asistente** | Turnos, entrada y salida, máquinas | Consultar turnos y ofertas, registrar asistencia y reportar averías o reparaciones. |
| **Coordinador de Laboratorio** | Horario, cobertura y máquinas | Asignar turnos, revisar cambios y cobertura, y consultar o registrar reparaciones de su laboratorio. |
| **Coordinación de Soporte** | Horario, convocatoria, asistentes, uso de laboratorios, tarifas y cierres | Administrar los cuatro laboratorios, seleccionar asistentes, consultar reportes y revisar resultados del cierre. |

Los formularios de asignación (CU-01) y reserva (CU-02) permiten ingresar datos, revisarlos y consultar el resultado. Ante un rechazo, conservan los campos para corregir la solicitud. El horario muestra disponibilidad y tope semanal; la reserva informa los límites de 2 horas por solicitud, 6 horas semanales, una única reserva activa y liberación por inasistencia a los 15 minutos.

El módulo de cierre (CU-03) muestra el estado del cierre automático del mes anterior, las horas regulares, con recargo y excedentes no pagadas, el total calculado y el archivo CSV generado. Un período cerrado es de solo consulta; las tarifas futuras no modifican el historial.

### Guía Gráfica y Accesibilidad
- Se utiliza una tipografía del sistema de 16 px para el texto general, con títulos jerárquicos y espaciado uniforme.
- El fondo claro con matiz violeta distingue las áreas libres de los paneles blancos; la navegación y los estados vacíos tienen superficies diferenciadas. El morado (`--primary: #6940a5`) identifica la acción principal y los estados incluyen etiquetas textuales, sin depender únicamente del color.
- Los formularios utilizan etiquetas asociadas, listas de selección, controles de fecha y hora y botones con nombres claros. Las tablas presentan encabezados y unidades, con los valores numéricos alineados a la derecha.
- El diseño es responsivo, con una columna en pantallas pequeñas y distribuciones de dos columnas cuando hay espacio suficiente. Los controles tienen un mínimo de 44 px y los botones de asistencia 64 px para facilitar el uso táctil en móviles.
- Se incluyen navegación por teclado, foco visible, enlace para saltar al contenido y mensajes de estado claros con contraste superior a 4.5:1.

### Justificación del Diseño según Heurísticas de Nielsen

| Heurística de Nielsen | Aplicación en la interfaz |
| :--- | :--- |
| **1. Visibilidad del estado** | Estados de reserva, máquinas y cierre, junto con confirmaciones y errores visibles. |
| **2. Correspondencia con el mundo real** | Términos familiares, horarios, horas y colones; mensajes sin códigos técnicos crípticos. |
| **3. Control y libertad** | Revisar y volver a editar una solicitud antes de confirmarla; mantener datos ante un error. |
| **4. Consistencia y estándares** | Formularios, botones, navegación, colores y etiquetas con el mismo lenguaje visual. |
| **5. Prevención de errores** | Campos requeridos, control de inicio y fin, revisión previa y prevención de envíos duplicados. |
| **6. Reconocer en lugar de recordar** | Listas de asistentes, laboratorios y máquinas, con disponibilidad y límites visibles en pantalla. |
| **7. Flexibilidad y eficiencia** | Filtros por laboratorio, campus y semana según las tareas del usuario. |
| **8. Diseño estético y minimalista** | Contenido pertinente al rol, paneles diferenciados y una acción principal por paso. |
| **9. Diagnóstico y recuperación de errores** | Mensajes que indican la causa del rechazo y cómo corregir la solicitud. |
| **10. Ayuda y documentación** | Indicaciones breves junto a los controles y reglas de reserva, ofertas y cierre. |

### Justificación según Leyes de UX

| Ley o principio de UX | Aplicación |
| :--- | :--- |
| **Fitts** | Botones amplios (mínimo 64 px en móvil), especialmente para marcar entrada y salida desde el celular. |
| **Hick-Hyman** | Menú por rol y opciones agrupadas según la tarea específica para reducir tiempo de decisión. |
| **Miller** | Información separada en bloques digeribles: solicitud, disponibilidad, revisión y resultado. |
| **Jakob** | Controles y convenciones de navegación web ampliamente conocidos por los estudiantes del TEC. |
| **Postel** | Entradas tolerantes y formatos de salida consistentes, sin alterar las reglas de negocio. |
| **Gestalt** | Proximidad entre campos y etiquetas, similitud de estados y separación visual clara de paneles. |
| **Donald Norman** | Asequibilidad (affordance) clara en etiquetas y controles que indican su función y retroalimentación inmediata. |

### Arquitectura de la Interfaz (Humble Object)
La presentación utiliza HTML, CSS y JavaScript nativo (`src/presentation/index.html`), con datos de demostración separados de la vista (`datos_demo.js`). De acuerdo con Clean Architecture y el patrón *Humble Object*, la interfaz presenta resultados sin acceder a los repositorios ni reimplementar las reglas de negocio del núcleo. Se abre directamente en cualquier navegador web moderno sin requerir servidores ni pasos de compilación.

---

## A.15 Diseño de Base de Datos

Definición completa del esquema DDL: [`docs/base_de_datos/esquema_base_disenno.sql`](base_de_datos/esquema_base_disenno.sql).  
Diagrama Entidad-Relación gráfico: [`docs/base_de_datos/Diagrama de base-1.png`](base_de_datos/Diagrama%20de%20base-1.png).

### Organización del Modelo

| Área | Entidades principales | Propósito |
| :--- | :--- | :--- |
| **Reclutamiento e Identidad** | `persona`, `estudiante`, `coordinador_soporte`, `campus`, `laboratorio`, `semestre`, `convocatoria`, `postulacion`, `disponibilidad`, `preferencia_laboratorio`, `entrevista`, `asistente`, `tope_asistente` | Identidad institucional, contexto institucional, proceso de selección, vigencia de asistentes y topes semanales de beca. |
| **Horarios y Máquinas** | `turno`, `asignacion_turno`, `oferta_turno`, `marca_asistencia`, `maquina`, `indisponibilidad_maquina`, `reserva` | Asignaciones, ofertas y cambios de turno, marcas de reloj, operatividad de máquinas y reservas de estudiantes. |
| **Tarifas y Cierre Mensual** | `tarifa_categoria`, `parametro_recargo`, `cierre_mensual`, `detalle_cierre`, `tramo_cierre`, `aviso_exceso`, `constancia_error_cierre` | Tarifas vigentes, recargos nocturnos/fin de semana, cálculo histórico consolidado, almacenamiento del archivo para Becas, avisos y constancias. |

### Subdiagramas Entidad-Relación

#### 1. Reclutamiento e Identidad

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

#### 2. Horarios y Uso de Máquinas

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

#### 3. Tarifas y Cierre Mensual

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

### Restricciones e Integridad en PostgreSQL 14

| Regla | Diseño de persistencia |
| :--- | :--- |
| **Integridad referencial** | Claves primarias (`PK`) y claves foráneas (`FK`) en cascada lógica para asociar personas, laboratorios, asistentes, máquinas, turnos y cierres. |
| **Turnos y ofertas** | Intervalos temporales válidos (`inicio < fin`); índice único parcial para una asignación vigente por turno y una oferta vigente por asignación. |
| **Reservas** | Duración máxima de 2 h mediante restricción `CHECK` de intervalo (`fin - inicio <= interval '2 hours'`); índice único parcial para una reserva activa por estudiante; estados y fechas coherentes con liberación por inasistencia a partir de los 15 minutos. |
| **Tarifas y topes** | Valores no negativos de tarifas/recargo, tope semanal positivo (`horas > 0`) y períodos de vigencia válidos. El recargo se guarda como fracción decimal (`0.20` = 20%). |
| **Cierre inmutable** | Período único mensual, detalle único por asistente, horas reales = horas pagables + horas excedentes, parámetros y marcas de origen conservados en tramos; archivo binario (`bytea`) asociado al cierre. Los avisos y constancias se registran por separado del resultado inmutable. |

### Correspondencia con el Modelo de Dominio

| Modelo de dominio Python | Persistencia PostgreSQL 14 (`esquema_base_disenno.sql`) |
| :--- | :--- |
| `Asistente` | `asistente`, `tope_asistente`, `disponibilidad` |
| `Turno` | `turno` + `asignacion_turno` vigente |
| `Maquina` | `maquina`; historial en `indisponibilidad_maquina` |
| `Reserva` | `reserva`; relación de laboratorio resuelta mediante `maquina` |
| `MarcaAsistencia` | `marca_asistencia` vinculada a una asignación (agrupada en pares entrada/salida) |
| `PoliticaTarifas` | `tarifa_categoria`, `parametro_recargo` |
| `CierreMes` y `DetallePagoAsistente` | `cierre_mensual`, `detalle_cierre` y `tramo_cierre` |

`FranjaHoraria` y las enumeraciones se modelan mediante columnas temporales con restricciones `CHECK`. Los puertos del dominio se mantienen completamente limpios de sentencias SQL, asegurando el cumplimiento estricto de la regla de dependencias.
