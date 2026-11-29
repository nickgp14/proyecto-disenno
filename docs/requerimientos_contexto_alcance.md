# A.1 Requerimientos, Contexto y Alcance

## Contexto

La Escuela de Computación del TEC administra cuatro laboratorios distribuidos en dos campus. Los laboratorios son atendidos por asistentes estudiantiles con beca, quienes trabajan por turnos y reciben un pago por hora. Actualmente la selección, los horarios, los cambios de turno y el uso de máquinas se gestionan mediante correo, hojas de cálculo, mensajería y atención por orden de llegada. Esto genera turnos sin cobertura, diferencias entre horas planificadas y trabajadas, excesos del tope de becas y dificultades para conseguir máquinas disponibles.

El sistema centraliza el reclutamiento, la gestión de horarios, las reservas de máquinas y el cálculo mensual de pagos.

## Actores y sistemas externos

| Actor o sistema | Responsabilidad |
| :--- | :--- |
| **Coordinación de Soporte** | Administra los cuatro laboratorios, selecciona asistentes, registra topes y tarifas, supervisa horarios, recibe reportes y revisa cierres. |
| **Coordinador de laboratorio** | Organiza el horario de su laboratorio, aprueba o rechaza cambios y supervisa cobertura. |
| **Asistente** | Atiende turnos, ofrece o toma cambios, marca entrada y salida desde el celular y registra el estado de máquinas. |
| **Estudiante de la Escuela** | Se postula como asistente y reserva máquinas. |
| **Directorio institucional (Centro de Cómputo)** | Resuelve la identidad de los usuarios. |
| **Oficina de Becas / Planilla** | Becas fija los topes y recibe el archivo mensual exigido; Planilla recibe el resultado del cierre. No son operadores. El formato y destino exactos del archivo requieren confirmación institucional. |

## Requerimientos funcionales

| ID | Pilar | Requerimiento |
| :--- | :--- | :--- |
| RF-01 | Reclutamiento | Abrir convocatoria semestral y registrar postulaciones con disponibilidad horaria y laboratorios de preferencia. |
| RF-02 | Reclutamiento | Citar y registrar entrevistas (entrevistador, fecha y resultado); admitir con una de dos categorías o rechazar sin impedir futuras postulaciones. |
| RF-03 | Reclutamiento | Mantener al asistente activo durante el semestre, registrar renuncias o bajas, impedir nuevas asignaciones a inactivos y avisar por turnos futuros vacantes. |
| RF-04 | Reclutamiento | Registrar y actualizar el tope semanal fijado por Becas para cada asistente. |
| RF-05 | Horario | Asignar turnos con laboratorio, inicio, fin y exactamente un responsable; impedir traslapes globales y excedentes del tope semanal; respetar disponibilidad o aceptación expresa del asistente. |
| RF-06 | Horario | Limitar gestión del coordinador de laboratorio al suyo; permitir a Soporte gestionar todos. |
| RF-07 | Horario | Ofrecer turnos a asistentes del mismo laboratorio; permitir que el primero que los tome solicite aprobación. Revalidar traslapes y tope al aprobar; permitir rechazo sin justificación, retiro antes de la toma y vencimiento 24 h antes del turno si nadie lo tomó. |
| RF-08 | Horario | Registrar entrada y salida reales desde el celular; detectar turnos terminados sin entrada y avisar al coordinador; consultar por semana turnos vacantes y no cubiertos. |
| RF-09 | Máquinas | Reservar máquinas en servicio durante franjas cubiertas por turnos, con máximo 2 h por reserva, una reserva activa por estudiante y 6 h reservadas por semana, sin traslapes de máquina. |
| RF-10 | Máquinas | Liberar automáticamente las reservas sin presentación dentro de los primeros 15 minutos. |
| RF-11 | Máquinas | Cancelar y notificar reservas afectadas por un turno no cubierto o una máquina fuera de servicio; registrar averías y restablecimientos. |
| RF-12 | Máquinas | Consultar por laboratorio y semana las máquinas fuera de servicio y el uso de las demás. |
| RF-13 | Pago | Cerrar el mes anterior el primer día del mes y consolidar horas realmente trabajadas de cada asistente. |
| RF-14 | Pago | Calcular pagos según categoría, tarifas configurables y recargo por turnos que inician a las 18:00 o después y por horas de sábado o domingo. Conservar las horas sobre el tope semanal sin pagarlas e informar a Soporte. |
| RF-15 | Pago | Generar el archivo requerido por Becas/Planilla, registrar un cierre definitivo e impedir su recálculo o corrección; dejar constancia de errores resueltos externamente. |
| RF-16 | Pago | Permitir que Soporte configure las tarifas de ambas categorías y el recargo sin alterar cierres anteriores. |
| RF-17 | Transversal | Identificar a los usuarios mediante el directorio institucional y respetar sus responsabilidades. |

Los atributos de calidad y las restricciones se desarrollan en A.3 y A.4 (atributos_de_calidad.md).

## Alcance

- **Diseño:** los cuatro pilares anteriores y su interacción con los sistemas institucionales.
- **Núcleo ejecutable:** CU-01 Asignar turno, CU-02 Reservar máquina y CU-03 Cerrar mes y calcular pago, con dominio rico, dependencias inyectadas, pruebas con dobles y funciones de aptitud.
- **Interfaz:** pantallas representativas de los roles y procesos; no se exige conexión real a la base de datos.

## Fuera de alcance

- Asignar becas o definir sus requisitos y topes; el sistema recibe los datos establecidos externamente.
- Ejecutar el pago efectivo a los asistentes.
- Gestionar inventario de hardware más allá de identificar las máquinas de cada laboratorio y su estado de servicio.
