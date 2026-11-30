# A.11 Trazabilidad

La matriz relaciona los requerimientos de [A.1](requerimientos_contexto_alcance.md) con los casos de uso, contratos de [A.2](casos_de_uso.md), clases y pruebas.

| Estado | Significado |
| :--- | :--- |
| Cubierta | Existe una prueba que verifica el escenario indicado. |
| Parcial | Solo se verifican algunas condiciones del contrato. |
| Pendiente | Falta implementación, prueba o definición de criterio. |
| Referencia | Evidencia de CU-03 en otra rama, sin integración ni ejecución en esta revisión. |
| Diseñado | Caso fuera del núcleo ejecutable exigido. |

**BD:** [A.15](base_de_datos/diseno_base_de_datos.md). **UI:** [A.14](diseno_ux_ui.md), con datos de demostración.

## Matriz de requerimientos funcionales

| Requerimiento | CU y contrato | Clases / diseño | Estado |
| :--- | :--- | :--- | :--- |
| RF-01 · Convocatoria, postulación, disponibilidad y preferencias | CU-04 | BD: `semestre`, `convocatoria`, `postulacion`, `disponibilidad`, `preferencia_laboratorio`; UI: `recruitment()` | Diseñado |
| RF-02 · Entrevistas, categorías, admisión/rechazo y futura postulación | CU-04 | BD: `entrevista`, `postulacion`, `asistente`; `CategoriaAsistente`; UI: `recruitment()` | Diseñado |
| RF-03 · Asistente existente y activo | CU-01: 2c, 2d | `AsignarTurnoUseCase`, `Asistente.esta_activo` | Parcial |
| RF-03 · Actividad semestral, renuncia, baja y aviso de vacantes | CU-05 | `Asistente.renunciar/dar_de_baja`; BD: `asistente`, `asignacion_turno`; UI: `assistants()`, `schedule()` | Diseñado |
| RF-04 · Registrar y actualizar el tope de Becas | CU-05; CU-01: 4b | `Asistente.actualizar_tope_horas/supera_tope_semanal`; BD: `tope_asistente`; UI: `assistants()` | Gestión diseñada; validación parcial |
| RF-05 · Datos del turno y responsable único | CU-01: P01–P05, 2b, 2e | `Turno`, `FranjaHoraria`, `AsignarTurnoComando/Respuesta`, `TurnoRepository`; BD: `turno`, `asignacion_turno` | Parcial |
| RF-05 · Disponibilidad o aceptación expresa | CU-01: P06, 3a, 3b | `Asistente.esta_disponible_en`, comando; BD: `asignacion_turno.consentimiento_por` | Parcial |
| RF-05 · Sin traslapes globales | CU-01: 4a; CU-06 | `FranjaHoraria.se_traslapa_con`, `TurnoRepository` | CU-01 cubierta; CU-06 diseñado |
| RF-05 · Tope semanal | CU-01: 4b; CU-06 | `Asistente.supera_tope_semanal`, `MemoriaTurnoRepository` | CU-01 parcial; CU-06 diseñado |
| RF-06 · Permisos por laboratorio y Soporte | CU-01: 2a; CU-06 | Identidad A.7; BD: `laboratorio.coordinador_id`, `coordinador_soporte`; UI por rol | CU-01 pendiente; CU-06 diseñado |
| RF-07 · Oferta en el mismo laboratorio, primera toma, aprobación con revalidación, rechazo, retiro y vencimiento 24 h antes | CU-06 | BD: `oferta_turno`, `asignacion_turno`; `Turno.reasignar_asistente`; UI: `ownShifts()`, `schedule()` | Diseñado |
| RF-08 · Marcas reales desde el celular, aviso de turnos no cubiertos y consulta semanal | CU-07; CU-03: P02 | `MarcaAsistencia`, `MarcaRepository`; BD: `marca_asistencia`, `turno`; UI: `attendance()`, `schedule()` | CU-07 diseñado; CU-03 referencia |
| RF-09 · Máquina en servicio, pertenencia y laboratorio abierto | CU-02: 2b, 2c, 3a, 3b | `Maquina.esta_en_servicio`, `TurnoRepository`, `ReservarMaquinaUseCase` | Parcial |
| RF-09 · Máximo 2 h y una reserva activa | CU-02: P01, P03, 2e, 4a | `Reserva`, `ReservaRepository` | Cubierta para los límites; P01/P03 parciales |
| RF-09 · 6 h semanales | CU-02: 4b | `MemoriaReservaRepository` | Parcial |
| RF-09 · Sin traslapes; registro y confirmación | CU-02: P01–P05, 4c, 5a | `Reserva`, `FranjaHoraria`, `ReservarMaquinaRespuesta`, `ReservaRepository` | Parcial |
| RF-10 · Llegada y liberación a los 15 min | CU-02: 6a–6c, A01–A03 | `Reserva`, `Clock`, `ReservarMaquinaUseCase` | Parcial |
| RF-11 · Avería/reparación, cancelación y aviso de reservas afectadas por máquina o turno | CU-07, CU-08 | `Maquina`, `Reserva.cancelar`; BD: `indisponibilidad_maquina`, `reserva`; UI: `machines()` | Diseñado |
| RF-12 · Uso y máquinas fuera de servicio por laboratorio/semana | CU-09 | BD: `maquina`, `indisponibilidad_maquina`, `reserva`, `laboratorio`; UI: `reports()` | Diseñado |
| RF-13 · Primer día, mes anterior y horas reales | CU-03: P01, P02, 2b, 3a–3c | `CerrarMesUseCase`, `Clock`, `MarcaAsistencia`, `MarcaRepository` | Referencia |
| RF-14 · Categoría, tarifa y recargo | CU-03: P04, 2c | `PoliticaTarifas`, `MarcaAsistencia.aplica_recargo`, `DetallePagoAsistente`; BD: `tramo_cierre` | Referencia |
| RF-14 · Exceso sin pago y aviso a Soporte | CU-03: P03, P05, 4a, 7a | `DetallePagoAsistente`, `CierreMes`; BD: `tramo_cierre`, `aviso_exceso` | Referencia; aviso pendiente |
| RF-15 · Archivo y cierre definitivo | CU-03: P01, P06, P07, 2a, 5a, 6a | `CierreMes`, `CierreMesRepository`, `ExportadorReporteBecasCSV`; BD: `cierre_mensual`, `detalle_cierre` | Referencia |
| RF-15 · Consulta y constancia de error externo | CU-11 | BD: `constancia_error_cierre`; UI: `closeDetails()`, `closures()` | Diseñado |
| RF-16 · Tarifas/recargo sin cambios históricos | CU-10; CU-03: P04, 2c | `PoliticaTarifas`; BD: `tarifa_categoria`, `parametro_recargo`, `tramo_cierre`; UI: `closures()` | CU-10 diseñado; garantía histórica pendiente |
| RF-17 · Identidad y responsabilidades institucionales | Transversal: CU-01 2a, CU-02 2a y precondiciones | Identidad A.7; BD: `persona`, `estudiante`, `coordinador_soporte`, `laboratorio`, `campus` | Pendiente en núcleo; integración diseñada |

## Cobertura de contratos

Los archivos corresponden a `tests/unit/`. La cobertura se limita a las aserciones indicadas: las pruebas de rechazo no comparan el estado completo antes y después. Los CU-04 a CU-11 no tienen contratos detallados ni requieren pruebas del núcleo.

### CU-01: Asignar turno

**Pruebas:** `test_asignar_turno.py`.

| Contrato | Clase/método | Prueba | Cobertura |
| :--- | :--- | :--- | :--- |
| P01 | `AsignarTurnoUseCase.ejecutar`; `TurnoRepository.guardar` | `test_asignar_turno_exitoso_cumple_todas_las_reglas` | Cubierta: ID en respuesta y recuperación por ID. |
| P02 | `FranjaHoraria`; `Turno.franja` | `test_asignar_turno_exitoso_cumple_todas_las_reglas` | Parcial: solo duración; faltan inicio y fin persistidos. |
| P03 | `Turno.laboratorio_id` | — | Pendiente: sin aserción del laboratorio guardado. |
| P04 | `Turno.__init__/asistente_id` | `test_asignar_turno_exitoso_cumple_todas_las_reglas`; `test_invariante_turno_no_puede_crearse_sin_asistente` | Cubierta: responsable solicitado y rechazo de responsable vacío. |
| P05 | `AsignarTurnoUseCase.ejecutar`; `AsignarTurnoRespuesta` | `test_asignar_turno_exitoso_cumple_todas_las_reglas` | Parcial: ID, asistente y duración; faltan laboratorio, inicio y fin de respuesta. |
| P06 | `AsignarTurnoComando.consentimiento_asistente`; BD `asignacion_turno` | `test_extension_exito_fuera_de_disponibilidad_con_consentimiento_explicito` | Pendiente: comprueba continuación, no registro de aceptación. |
| 2a | Autorización prevista en A.7; ausente en `ejecutar` | — | Pendiente: comando sin actor ni permiso. |
| 2b | `Turno.__init__` valida texto; consulta de laboratorio ausente | — | Pendiente: texto no vacío no prueba existencia. |
| 2c | `AsignarTurnoUseCase.ejecutar` | `test_extension_error_cuando_asistente_no_existe` | Cubierta: `AsistenteNoEncontradoError`. |
| 2d | `Asistente.esta_activo` | `test_extension_error_cuando_asistente_esta_inactivo` | Parcial: inactivo rechazado; no se modela vigencia del semestre. |
| 2e | `Turno.__init__`, `FranjaHoraria.__init__` | `test_invariante_turno_no_puede_crearse_sin_asistente`; `test_invariante_franja_inicio_debe_ser_anterior_a_fin` | Parcial: asistente vacío y franja invertida en constructores; faltan IDs restantes, igualdad inicio/fin y flujo. |
| 3a | `Asistente.esta_disponible_en`; `AsignarTurnoUseCase.ejecutar` | `test_extension_error_fuera_de_disponibilidad_sin_consentimiento` | Cubierta: rechazo sin consentimiento. |
| 3b | `AsignarTurnoUseCase.ejecutar` | `test_extension_exito_fuera_de_disponibilidad_con_consentimiento_explicito` | Cubierta: continúa y devuelve ID/duración; no acredita P06. |
| 4a | `FranjaHoraria.se_traslapa_con`; `TurnoRepository.obtener_todos_por_asistente` | `test_extension_error_cuando_hay_traslape_en_mismo_laboratorio`; `test_extension_error_cuando_hay_traslape_en_campus_o_lab_distintos` | Cubierta: rechazo global, también entre laboratorios/campus. |
| 4b | `Asistente.supera_tope_semanal`; `MemoriaTurnoRepository.obtener_turnos_asistente_en_semana` | `test_extension_error_cuando_supera_tope_semanal_de_becas` | Parcial: 8 + 3 > 10; faltan límite exacto y semanas cruzadas. |
| 5a | `TurnoRepository.guardar`; adaptador transaccional previsto | — | Pendiente: memoria sobrescribe por ID; sin fallos ni concurrencia simulados. |

RF-04: `test_invariante_asistente_tope_horas_debe_ser_positivo` rechaza tope cero; falta prueba de actualización.

### CU-02: Reservar máquina

**Pruebas:** `test_reservar_maquina.py`.

| Contrato | Clase/método | Prueba | Cobertura |
| :--- | :--- | :--- | :--- |
| P01 | `ReservarMaquinaUseCase.ejecutar`; `ReservaRepository.guardar` | `test_reservar_maquina_exitosa` | Parcial: ID de respuesta, recuperación y duración; faltan extremos persistidos. |
| P02 | `Reserva.estudiante_id/maquina_id/laboratorio_id` | — | Pendiente: ninguna aserción de las tres asociaciones. |
| P03 | `Reserva.__init__/esta_activa` | `test_reservar_maquina_exitosa` | Parcial: ACTIVA en respuesta y repositorio; falta `presente == False` inicial. |
| P04 | `ReservaRepository.obtener_reservas_activas_por_maquina_en_franja`; `Maquina.estado` | `test_extension_error_cuando_maquina_esta_ocupada_en_mismo_horario` | Parcial: otro traslape rechazado; no comprueba conservación de EN_SERVICIO. |
| P05 | `ReservarMaquinaRespuesta` | `test_reservar_maquina_exitosa` | Parcial: ID, estado y duración; faltan estudiante, máquina, laboratorio, inicio y fin. |
| 2a | Identidad prevista en A.7; ausente en `ejecutar` | — | Pendiente: no valida pertenencia del usuario a la Escuela. |
| 2b | `ReservarMaquinaUseCase.ejecutar`; `MaquinaRepository.obtener_por_id` | `test_extension_error_cuando_maquina_no_existe` | Parcial: inexistencia; falta prueba de otro laboratorio. |
| 2c | `Maquina.esta_en_servicio` | `test_extension_error_cuando_maquina_esta_fuera_de_servicio` | Cubierta: rechazo de avería. |
| 2d | `Reserva.__init__`; `FranjaHoraria.__init__` | — | Pendiente: invariantes implementadas, sin prueba en el flujo de reserva. |
| 2e | `Reserva.__init__` | `test_extension_error_cuando_duracion_pasa_de_dos_horas`; `test_reservar_maquina_exitosa` | Cubierta: rechaza 3 h y permite 2 h. |
| 3a | `ReservarMaquinaUseCase.ejecutar`; `FranjaHoraria.esta_contenida_en` | `test_extension_error_cuando_laboratorio_esta_cerrado_sin_asistente` | Parcial: franja fuera del turno; faltan cobertura parcial y huecos. |
| 3b | `ReservarMaquinaUseCase.ejecutar` | — | Pendiente: `any` exige un turno completo; unir turnos contiguos es criterio de diseño por confirmar. |
| 4a | `ReservaRepository.obtener_reservas_activas_por_estudiante` | `test_extension_error_cuando_estudiante_ya_tiene_reserva_activa` | Cubierta: rechaza segunda ACTIVA, incluso con franja posterior. |
| 4b | `MemoriaReservaRepository.obtener_reservas_estudiante_en_semana` | `test_extension_error_cuando_supera_seis_horas_semanales` | Parcial: rechaza 6 + 1 h; faltan 6 h exactas y reparto al cruzar semana. |
| 4c | `ReservaRepository.obtener_reservas_activas_por_maquina_en_franja` | `test_extension_error_cuando_maquina_esta_ocupada_en_mismo_horario` | Cubierta: dos estudiantes con franjas superpuestas. |
| 5a | `ReservaRepository.guardar`; adaptador transaccional previsto | — | Pendiente: sin pruebas de fallo, duplicidad de ID o concurrencia. |
| 6a · A01 | `Reserva.verificar_y_liberar_si_no_show` | `test_auto_liberacion_por_no_show_a_los_15_minutos_libera_la_maquina` | Parcial: ejecuta a los 16 min; falta instante 15:00. |
| 6a · A02 | `ReservarMaquinaUseCase.ejecutar`; `ReservaRepository` | `test_auto_liberacion_por_no_show_a_los_15_minutos_libera_la_maquina` | Parcial: otra reserva obtiene la franja y la anterior sigue recuperable como LIBERADA_POR_NO_SHOW; faltan comparación de datos históricos y barrido autónomo. |
| 6b · A03 | `Reserva.verificar_y_liberar_si_no_show` | — | Pendiente: antes de 15 min sin presencia sin prueba. |
| 6c · A03 (llegada) | `ReservarMaquinaUseCase.registrar_llegada_estudiante/liberar_reservas_vencidas` | `test_estudiante_registra_llegada_antes_de_15_minutos_y_no_se_libera` | Cubierta: llegada a los 10 min, a los 30 min cero liberadas, ACTIVA y presente. |
| 6c · A03 (no activa) | `Reserva.verificar_y_liberar_si_no_show` | — | Pendiente: guarda en código, sin prueba para CANCELADA, COMPLETADA o ya liberada. |

El barrido requiere una solicitud o llamada explícita; falta el disparador temporal. El repositorio cuenta reservas activas/completadas por semana de inicio; confirmar el tratamiento de canceladas y no-show.

### CU-03: Cerrar mes (referencia no integrada)

**Pruebas:** `test_cerrar_mes.py` (otra rama).

| Contrato | Clase/método | Prueba | Cobertura |
| :--- | :--- | :--- | :--- |
| P01 | `CerrarMesUseCase.ejecutar`; `CierreMesRepository` | `test_cerrar_mes_exitoso_calcula_horas_recargos_y_genera_archivo`; `test_extension_error_inmutabilidad_no_permite_recalcular_mes_cerrado` | Referencia: registro y rechazo secuencial; no determina mes anterior ni exige día 1. |
| P02 | `MarcaAsistencia.horas_trabajadas`; `MarcaRepository.obtener_por_asistente_en_periodo` | `test_extension_se_pagan_marcas_reales_no_el_horario_planificado` | Referencia: afirma 2,5 h y monto de categoría 2; no crea horario comparativo ni prueba inactivos/cortes de mes. |
| P03 | `CerrarMesUseCase.ejecutar`; `DetallePagoAsistente` | `test_extension_horas_sobre_tope_semanal_no_se_pagan_pero_quedan_registradas` | Referencia: 10 h pagables y 4 excedentes; desglose semanal y semana entre meses pendientes. |
| P04 | `PoliticaTarifas.obtener_tarifa_base/obtener_tarifa_con_recargo`; `MarcaAsistencia.aplica_recargo` | `test_cerrar_mes_exitoso_calcula_horas_recargos_y_genera_archivo`; `test_extension_se_pagan_marcas_reales_no_el_horario_planificado` | Referencia: ambas categorías, noche y sábado; faltan domingo, cambio de día, inicio del turno y conservación de parámetros. |
| P05 | `CierreMes.total_horas_no_pagadas_sobre_tope`; BD `aviso_exceso` | `test_extension_horas_sobre_tope_semanal_no_se_pagan_pero_quedan_registradas` | Referencia: exceso en respuesta; sin aviso a Soporte ni prueba de comunicación. |
| P06 | `ExportadorReporteBecasCSV.exportar`; `CierreMes` | `test_cerrar_mes_exitoso_calcula_horas_recargos_y_genera_archivo` | Referencia: comprueba cabecera y fila CSV demo; falta asociación persistida y formato aceptado por Becas. |
| P07 | `CerrarMesUseCase.ejecutar`; `CerrarMesRespuesta` | `test_cerrar_mes_exitoso_calcula_horas_recargos_y_genera_archivo` | Referencia: ID/período, importes, horas y fragmentos CSV; comparación integral y errores pendientes. |
| 2a | `CierreMesRepository.existe_cierre_en_periodo`; `CerrarMesUseCase.ejecutar` | `test_extension_error_inmutabilidad_no_permite_recalcular_mes_cerrado` | Referencia: excepción y mensaje; falta comparar cierre/archivo anteriores. |
| 2b | `CerrarMesUseCase.ejecutar`; `Clock.now` | `test_extension_error_periodo_invalido` | Pendiente: la referencia rechaza mes 13; no cubre día distinto de 1 ni período distinto del anterior. |
| 2c | `PoliticaTarifas.__init__`; exportador previsto | `test_invariante_politica_tarifas_debe_ser_positiva` | Pendiente: tarifa cero se rechaza en constructor; no prueba falta de parámetros/formato ni estado del cierre. |
| 3a | `MarcaRepository`; `CerrarMesUseCase.ejecutar` | — | Pendiente: no hay prueba de turno sin entrada; un ID de turno en una marca no simula ese caso. |
| 3b | `MarcaAsistencia.__init__`; `CerrarMesUseCase.ejecutar` | `test_invariante_marca_entrada_debe_ser_anterior_a_salida` | Referencia: rechaza entrada posterior a salida; falta tratamiento de marcas incompletas en cierre. |
| 3c | `CerrarMesUseCase.ejecutar` | — | Pendiente de criterio con Soporte: la referencia permite detalles/cierre sin horas; la prueba de recálculo no afirma este contrato. |
| 4a | `CerrarMesUseCase.ejecutar`; BD `aviso_exceso` | `test_extension_horas_sobre_tope_semanal_no_se_pagan_pero_quedan_registradas` | Referencia: continúa sin pagar exceso; comunicación pendiente. |
| 5a | `ExportadorReporteBecas.exportar`; `CerrarMesUseCase.ejecutar` | — | Pendiente: se guarda antes de exportar; un fallo puede dejar cierre registrado sin archivo. |
| 6a | `CierreMesRepository.guardar` | — | Pendiente: sin doble que falle ni cierres concurrentes; memoria sobrescribe el período. |
| 7a | Aviso previsto en BD `aviso_exceso` | — | Pendiente: sin puerto/flujo de aviso ni prueba de comunicación pendiente sin recálculo. |

La referencia no divide marcas por día, semana o mes. El recargo nocturno debe depender del inicio del turno, no de la entrada real; también deben conservarse los parámetros y el archivo del cierre.

## Atributos de calidad y restricciones

Metas de [A.3/A.4](atributos_de_calidad.md); no son resultados medidos.

| ID | Escenario o restricción | Decisión / evidencia | Estado |
| :--- | :--- | :--- | :--- |
| QA-01 | Reservas en matrícula/finales, p95 ≤ 2 s | ADR 0002/0003; índices A.15 y piloto A.3 | Sin medición |
| QA-02 | Disponibilidad ≥ 99,5 %; sin pérdidas, duplicados ni cierres parciales | ADR 0002/0003; transacciones, ensayos de carga y fallos | Sin medición ni validación transaccional |
| QA-03 | Cambios de tarifas sin alterar históricos | ADR 0001; `PoliticaTarifas` y puertos | Pendiente prueba con parámetros de dos meses |
| R-01 | PostgreSQL 14 | [ADR 0002](adr/0002-postgresql-14.md); DDL de A.15 | Validación estática; ejecución pendiente |
| R-02 | Contenedores Linux | [ADR 0003](adr/0003-contenedores-linux.md) | Diseño; despliegue pendiente |
| R-03 | Infraestructura TEC, sin nube externa | ADR 0003; límites de A.1/A.7 | Diseño |
| R-04 | Código abierto, sin licencias de pago | Python, HTML/CSS/JS, PostgreSQL, pytest | Diseño compatible; licencias de despliegue por verificar |
| R-05 | Puertos inyectados, dominio aislado, pruebas con dobles | [ADR 0001](adr/0001-clean-architecture.md); repositorios en memoria, `FakeClock`, aptitud | Parcial; aptitud no integrada |

## Correspondencia inversa

| Elemento de diseño | Origen |
| :--- | :--- |
| `Asistente`, `CategoriaAsistente`, `FranjaHoraria`, `Turno` e interactor CU-01 | RF-02–RF-07 |
| `Maquina`, `EstadoMaquina`, `Reserva`, `EstadoReserva` e interactor CU-02 | RF-09–RF-12 |
| `MarcaAsistencia`, `PoliticaTarifas`, `DetallePagoAsistente`, `CierreMes` e interactor CU-03 de referencia | RF-08, RF-13–RF-16 |
| Repositorios, adaptadores en memoria, `Clock`, `FakeClock`, `SystemClock` | RF de las entidades; RF-10/RF-13; QA-03/R-05 |
| `ExportadorReporteBecas`, `ExportadorReporteBecasCSV` | RF-15/R-05 |
| Identidad, capas y componentes | RF-17, QA-01–QA-03, R-01–R-05 |
| BD y UI | RF-01–RF-17, según matriz funcional |
| Patrones y aptitud arquitectónica ([A.8–A.10](diseno_tecnico_clases_y_patrones.md)) | RF asociados a las entidades; QA-03/R-05 |

