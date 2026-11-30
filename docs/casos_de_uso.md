# A.2 Casos de Uso

## Catálogo de casos de uso

| ID | Caso de uso | Actor principal | Requerimientos | Alcance |
| :--- | :--- | :--- | :--- | :--- |
| CU-01 | Asignar turno a un asistente | Coordinador de laboratorio / Soporte | RF-03, RF-04, RF-05, RF-06, RF-17 | Núcleo |
| CU-02 | Reservar máquina | Estudiante | RF-09, RF-10, RF-17 | Núcleo |
| CU-03 | Cerrar mes y calcular pago | Evento temporal | RF-13, RF-14, RF-15, RF-16 | Núcleo |
| CU-04 | Gestionar convocatoria, postulaciones e entrevistas | Soporte / Estudiante | RF-01, RF-02 | Diseño |
| CU-05 | Gestionar actividad y tope de asistentes | Soporte / Asistente | RF-03, RF-04 | Diseño |
| CU-06 | Ofrecer, tomar y resolver cambio de turno | Asistente / Coordinador de laboratorio | RF-05, RF-06, RF-07 | Diseño |
| CU-07 | Marcar asistencia y consultar cobertura | Asistente / Coordinadores | RF-08, RF-11 | Diseño |
| CU-08 | Gestionar estado de máquinas y reservas afectadas | Asistente / Coordinadores | RF-11 | Diseño |
| CU-09 | Consultar utilización de laboratorios | Soporte | RF-12 | Diseño |
| CU-10 | Gestionar tarifas y recargo | Soporte | RF-16 | Diseño |
| CU-11 | Consultar cierre y registrar constancia de error | Soporte | RF-15 | Diseño |

Los CU-04 a CU-11 identifican el resto del alcance, sin exigir su programación. La identificación institucional (RF-17) es transversal a las operaciones de usuario. Los tres contratos a implementar se detallan a continuación.

---

## CU-01: Asignar turno a un asistente

**Actor principal:** Coordinador de laboratorio (solo su laboratorio) o Coordinación de Soporte (todos).  
**Disparador:** Solicitud de asignar una franja a un asistente.  
**Precondición:** Identidad institucional resuelta; se dispone de los datos de la solicitud.  
**Garantía mínima:** No se crea un turno inválido ni se modifican los existentes ante rechazo.

### Flujo principal

1. El coordinador indica identificador del turno, laboratorio, asistente, inicio y fin.
2. El sistema verifica permisos, existencia del laboratorio y asistente, condición activa en el semestre y validez de la franja.
3. Verifica la disponibilidad declarada o la aceptación expresa del asistente.
4. Comprueba que no haya traslapes con turnos del asistente en ningún laboratorio o campus y que no se exceda el tope de ninguna semana afectada.
5. Registra el turno con exactamente un asistente responsable.
6. Devuelve la confirmación con los datos registrados.

### Contrato de operación

**Operación conceptual:** asignar_turno(actor, turno_id, laboratorio_id, asistente_id, inicio, fin, consentimiento_asistente).  
**Invariantes:** inicio < fin; responsable único; no traslapes; tope semanal no excedido; disponibilidad o consentimiento.

| ID | Poscondición de éxito | Evidencia en pruebas actuales |
| :--- | :--- | :--- |
| P01 | Turno creado y registrado con el ID solicitado. | Éxito CU-01. |
| P02 | Inicio y fin de la franja corresponden a la solicitud. | Parcial: duración comprobada; faltan aserciones de inicio y fin. |
| P03 | Turno asociado al laboratorio indicado. | Pendiente: no se verifica el laboratorio persistido. |
| P04 | Turno asociado a un único asistente, el solicitado. | Éxito CU-01 e invariante sin responsable. |
| P05 | Respuesta coherente con identificadores, franja y duración. | Parcial: ID, asistente y duración comprobados. |
| P06 | Si se requirió consentimiento, se conserva la aceptación vinculada a la asignación. | Pendiente: la prueba positiva permite continuar, pero no acredita conservación de la aceptación. |

### Extensiones

Salvo indicación de continuar, el flujo termina sin asignación.

| ID | Condición y respuesta | Evidencia en pruebas actuales |
| :--- | :--- | :--- |
| 2a | Coordinador sin permiso: rechazar. | Pendiente. |
| 2b | Laboratorio inexistente: rechazar. | Pendiente. |
| 2c | Asistente inexistente: rechazar. | Asistente no existe. |
| 2d | Asistente inactivo o fuera del semestre: rechazar. | Inactivo; vigencia semestral pendiente. |
| 2e | Identificador inválido o inicio ≥ fin: rechazar. | Invariantes de turno y franja; cobertura parcial. |
| 3a | Fuera de disponibilidad sin consentimiento: rechazar. | Disponibilidad sin consentimiento. |
| 3b | Aceptación expresa del asistente: continuar en 4. | Disponibilidad con consentimiento. |
| 4a | Traslape, incluso entre campus o laboratorios: rechazar. | Traslapes en mismo y distinto laboratorio. |
| 4b | Excede el tope en alguna semana: rechazar. | Tope excedido; límites y semanas cruzadas por revisar. |
| 5a | Conflicto concurrente o fallo de registro: no confirmar ni guardar una asignación inválida. | Pendiente de contrato transaccional. |

**Implementación:** AsignarTurnoUseCase, AsignarTurnoComando, AsignarTurnoRespuesta, Asistente, Turno y FranjaHoraria. Pruebas: tests/unit/test_asignar_turno.py. La autorización, vigencia del semestre y el registro de consentimiento requieren coordinación con el núcleo y los adaptadores previstos.

---

## CU-02: Reservar máquina

**Actor principal:** Estudiante de la Escuela.  
**Disparador:** Solicitud de reservar una máquina en una franja.  
**Precondición:** Identidad institucional resuelta; máquina, laboratorio y franja indicados.  
**Garantía mínima:** No se registra una reserva inválida; no se modifica indebidamente la máquina ni las reservas existentes. Las liberaciones por inasistencia que ya correspondan son transiciones válidas independientes de la nueva solicitud.

### Flujo principal

1. El estudiante indica identificador de reserva, máquina, laboratorio, inicio y fin.
2. El sistema comprueba identidad, validez de la franja (máximo 2 h), existencia, pertenencia al laboratorio y estado en servicio de la máquina.
3. Comprueba que la franja quede cubierta por turnos de asistentes, sin huecos.
4. Aplica las liberaciones vencidas que correspondan mediante Clock y comprueba que no exista otra reserva activa del estudiante, que la nueva reserva no supere 6 h semanales y que la máquina no tenga un traslape vigente.
5. Registra la reserva activa, inicialmente sin presencia.
6. Confirma la reserva al estudiante.

### Contrato de operación

**Operación conceptual:** reservar_maquina(estudiante, reserva_id, maquina_id, laboratorio_id, inicio, fin).  
**Invariantes:** inicio < fin; duración ≤ 2 h; máximo una activa por estudiante; total semanal ≤ 6 h; máquina operativa sin traslape; cobertura completa del laboratorio.

| ID | Poscondición de éxito | Evidencia en pruebas actuales |
| :--- | :--- | :--- |
| P01 | Reserva creada y guardada con el ID y franja solicitados. | Parcial: ID, persistencia y duración de 2 h comprobados. |
| P02 | Reserva asociada al estudiante, máquina y laboratorio solicitados. | Pendiente: no se verifican las tres asociaciones. |
| P03 | Estado ACTIVA y presencia inicial falsa. | Parcial: estado activo comprobado; presencia inicial pendiente. |
| P04 | Franja comprometida sin cambiar el estado EN_SERVICIO de la máquina. | Parcial: se rechaza otro traslape; falta afirmar que la máquina conserva EN_SERVICIO. |
| P05 | Respuesta coherente con datos y estado de la reserva. | Parcial: ID, persistencia y duración de 2 h comprobados. |

### Extensiones

| ID | Condición y respuesta | Evidencia en pruebas actuales |
| :--- | :--- | :--- |
| 2a | Identidad no corresponde a un estudiante de la Escuela: rechazar. | Pendiente. |
| 2b | Máquina inexistente o de otro laboratorio: rechazar. | Máquina inexistente; incompatibilidad pendiente. |
| 2c | Máquina fuera de servicio: rechazar. | Máquina fuera de servicio. |
| 2d | Identificador inválido o inicio ≥ fin: rechazar. | Pendiente en el flujo de reserva. |
| 2e | Duración superior a 2 h: rechazar. | Duración excedida. |
| 3a | Franja sin cobertura completa: rechazar. | Laboratorio cerrado; cobertura parcial y huecos por revisar. |
| 3b | Turnos contiguos cubren toda la franja sin huecos: continuar en 4 (criterio de diseño por confirmar). | Pendiente; código actual requiere un solo turno. |
| 4a | Otra reserva activa del estudiante: rechazar. | Reserva activa duplicada. |
| 4b | Excede 6 h en alguna semana: rechazar. | Tope excedido; límite exacto y semanas cruzadas por revisar. |
| 4c | Traslape con otra reserva vigente de la máquina: rechazar. | Máquina ocupada. |
| 5a | Conflicto concurrente o fallo de registro: no confirmar una reserva inválida. | Pendiente de contrato transaccional. |

### Liberación por inasistencia

**Operación auxiliar:** verificar_inasistencia(reserva_id), mediante Clock o barrido de reservas; reserva existente.

| ID | Condición y poscondición | Evidencia en pruebas actuales |
| :--- | :--- | :--- |
| 6a / A01-A02 | Al cumplirse 15 minutos desde el inicio, si continúa activa y sin presencia, pasa a LIBERADA_POR_NO_SHOW; se libera la franja y se conserva el historial. | Prueba de liberación a los 16 min; límite exacto pendiente. |
| 6b / A03 | Antes de los 15 minutos sin llegada, conserva el estado activo. | Pendiente: no hay prueba de barrido antes del límite sin llegada. |
| 6c / A03 | Si hubo llegada válida antes del límite o no está activa, no se libera por inasistencia. | Parcial: llegada a los 10 min y barrido a los 30 min; estado no activo sin prueba. |

**Implementación:** ReservarMaquinaUseCase, Reserva, Maquina, FranjaHoraria, Clock, TurnoRepository y ReservaRepository. Pruebas: tests/unit/test_reservar_maquina.py. La ejecución automática del barrido requiere un disparador temporal en la integración prevista. La cancelación por avería o caída del turno se diseña en CU-07/CU-08 (RF-11); no se añade al flujo de creación de la reserva.

---

## CU-03: Cerrar mes y calcular pago

**Actor iniciador:** Evento temporal del primer día del mes.  
**Disparador:** Cierre del mes anterior.  
**Precondición:** Fecha institucional disponible; datos y parámetros necesarios accesibles.  
**Garantía mínima:** No se confirma un cierre parcial ni se altera un mes cerrado.

### Flujo principal

1. El evento temporal inicia el cierre del mes anterior.
2. El sistema determina el período con Clock, verifica que no esté cerrado y obtiene los parámetros vigentes.
3. Consolida por asistente las horas reales de las marcas de entrada y salida del período, incluyendo a quienes trabajaron y posteriormente quedaron inactivos.
4. Aplica el tope de cada semana, registra el exceso sin pago y calcula el importe con tarifa por categoría y recargo según inicio del turno a partir de las 18:00 o trabajo de sábado/domingo.
5. Genera el archivo con los resultados requeridos por Becas.
6. Registra el cierre definitivo con sus detalles, parámetros aplicados y archivo como una unidad consistente.
7. Informa a Soporte si hubo exceso y deja disponible el archivo.

### Contrato de operación

**Operación conceptual:** cerrar_mes(evento_temporal).  
**Invariantes:** período único e inmutable; horas reales = pagables + excedentes; horas excedentes sin pago; tope semanal respetado en el cálculo, incluso cuando una semana cruza el límite del mes; parámetros históricos conservados. El importe de las horas pagables se calcula con la tarifa base o con la tarifa recargada (tarifa base × (1 + recargo expresado como fracción)); no se paga el exceso.

| ID | Poscondición de éxito | Evidencia en pruebas actuales |
| :--- | :--- | :--- |
| P01 | Se registra un único cierre definitivo del mes anterior. | Referencia no integrada: éxito y rechazo de recálculo; fecha/período automático pendientes. |
| P02 | Se consolidan horas reales por asistente, no horas de horario. | Referencia no integrada: marcas reales; falta probar asistentes inactivos y cortes de período. |
| P03 | Se conservan horas pagables y excedentes por semana, sin pagar exceso. | Referencia no integrada: exceso agregado; no conserva desglose semanal ni considera la semana completa entre meses. |
| P04 | Se calcula importe con categoría, tarifa y recargo y se conservan parámetros usados. | Referencia no integrada: usa entrada real para el recargo; inicio del turno, cambio de día y parámetros históricos pendientes. |
| P05 | Se registra el exceso y se informa a Soporte. | Referencia no integrada: exceso en resultado; aviso no implementado. |
| P06 | Se genera y asocia al cierre el archivo requerido por Becas. | Referencia no integrada: CSV devuelto, sin conservarlo en CierreMes; formato institucional no suministrado. |
| P07 | Se devuelve un resultado coherente con cierre, detalles y archivo. | Referencia no integrada: aserciones parciales de respuesta; guarda antes de exportar, sin atomicidad. |

### Extensiones

| ID | Condición y respuesta | Evidencia en pruebas actuales |
| :--- | :--- | :--- |
| 2a | Período cerrado: rechazar recálculo y conservar el resultado. | Referencia no integrada: excepción por mes cerrado; comparación del resultado histórico pendiente. |
| 2b | Evento fuera del primer día o período distinto del anterior: no confirmar cierre automático; tratamiento tardío por acordar. | Pendiente: la referencia solo prueba mes 13, no fecha del evento ni mes anterior. |
| 2c | Parámetro necesario o formato institucional no disponible: informar y no confirmar un resultado inventado. | Pendiente: la referencia prueba tarifa cero, no parámetros o formato ausentes en el cierre. |
| 3a | Turno sin entrada: no contabilizar horas; la cobertura se gestiona en CU-07. Continuar. | Pendiente: la prueba de marcas reales de la referencia no plantea un turno sin entrada. |
| 3b | Marcas incompletas/inconsistentes: informar y no sustituir por horario; tratamiento formal por confirmar. | Referencia no integrada: constructor rechaza entrada posterior a salida; tratamiento dentro del cierre pendiente. |
| 3c | No hay horas trabajadas: no inventar pagos; confirmar con Soporte si se genera cierre vacío. | Pendiente de criterio. |
| 4a | Exceso semanal: registrar sin pago, continuar e informar a Soporte. | Referencia no integrada: exceso no pagado; aviso pendiente. |
| 5a | Falla la exportación: no confirmar cierre parcial. | Pendiente. |
| 6a | Falla el registro o compiten cierres: no confirmar resultados parciales o duplicados. | Pendiente: el rechazo secuencial de mes cerrado en la referencia no prueba concurrencia ni fallo de registro. |
| 7a | Falla el aviso: conservar el cierre y dejar comunicación pendiente; no recalcular. | Pendiente de diseño del aviso. |
