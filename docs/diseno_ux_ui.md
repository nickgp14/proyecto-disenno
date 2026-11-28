# A.14 Descripción y justificación del diseño UX/UI

## Objetivo

La interfaz web del sistema de laboratorios facilita la reserva de máquinas, la organización de turnos, el registro de asistencia y la consulta del cierre mensual. Su navegación se organiza según las tareas de cada usuario. El asistente puede consultar sus turnos y marcar entrada o salida desde el celular; los coordinadores disponen de formularios y reportes adaptados a sus responsabilidades.

## Pantallas y navegación

| Usuario | Pantallas principales | Propósito |
| --- | --- | --- |
| Estudiante | Reservas y convocatoria | Reservar una máquina, consultar estados y postularse como asistente. |
| Asistente | Turnos, entrada y salida, máquinas | Consultar turnos y ofertas, registrar asistencia y reportar averías o reparaciones. |
| Coordinador de laboratorio | Horario, cobertura y máquinas | Asignar turnos, revisar cambios y cobertura, y consultar o registrar reparaciones de su laboratorio. |
| Coordinación de Soporte | Horario, convocatoria, asistentes, uso de laboratorios, tarifas y cierres | Administrar los cuatro laboratorios, seleccionar asistentes, consultar reportes y revisar resultados del cierre. |

Los formularios de asignación (CU-01) y reserva (CU-02) permiten ingresar datos, revisarlos y consultar el resultado. Ante un rechazo, conservan los campos para corregir la solicitud. El horario muestra disponibilidad y tope semanal; la reserva informa los límites de 2 horas por solicitud, 6 horas semanales, una única reserva activa y liberación por inasistencia a los 15 minutos.

CU-03 muestra el estado del cierre automático del mes anterior, las horas regulares, con recargo y excedentes no pagadas, el total calculado y el archivo CSV de ejemplo. Un período cerrado es de solo consulta; las tarifas futuras no modifican el historial.

## Guía gráfica y accesibilidad

- Se utiliza una tipografía del sistema de 16 px para el texto general, con títulos jerárquicos y espaciado uniforme.
- El fondo gris claro distingue las áreas libres de los paneles blancos; la navegación y los estados vacíos tienen superficies diferenciadas. El verde identifica la acción principal y los estados incluyen etiquetas textuales, sin depender únicamente del color.
- Los formularios utilizan etiquetas asociadas, listas de selección, controles de fecha y hora y botones con nombres claros. Las tablas presentan encabezados y unidades, con los valores numéricos alineados a la derecha.
- El diseño es responsivo, con una columna en pantallas pequeñas y distribuciones de dos columnas cuando hay espacio suficiente. Los controles tienen un mínimo declarado de 44 px y los botones de asistencia 64 px para facilitar el uso táctil.
- Se incluyen navegación por teclado, foco visible, enlace para saltar al contenido y mensajes de estado. Las combinaciones principales de texto y fondo revisadas superan la referencia de contraste 4,5:1 estudiada en clase.

## Justificación del diseño

| Heurística de Nielsen | Aplicación en la interfaz |
| --- | --- |
| 1. Visibilidad del estado del sistema | Estados de reserva, máquinas y cierre, junto con confirmaciones y errores visibles. |
| 2. Correspondencia con el mundo real | Términos familiares, horarios, horas y colones; mensajes sin códigos técnicos. |
| 3. Control y libertad del usuario | Revisar y volver a editar una solicitud antes de confirmarla; mantener datos ante un error. |
| 4. Consistencia y estándares | Formularios, botones, navegación, colores y etiquetas con el mismo estilo. |
| 5. Prevención de errores | Campos requeridos, control de inicio y fin, revisión previa y prevención de confirmaciones duplicadas. |
| 6. Reconocer en lugar de recordar | Listas de asistentes, laboratorios y máquinas, con disponibilidad y límites visibles. |
| 7. Flexibilidad y eficiencia | Filtros por laboratorio, campus y semana según las tareas del usuario. |
| 8. Diseño estético y minimalista | Contenido pertinente al rol, paneles diferenciados y una acción principal por paso. |
| 9. Reconocer, diagnosticar y recuperarse de errores | Mensajes que indican la causa del rechazo y cómo corregir la solicitud. |
| 10. Ayuda y documentación | Indicaciones breves junto a los controles y reglas de reserva, ofertas y cierre. |

| Ley o principio de UX | Aplicación |
| --- | --- |
| Fitts | Botones amplios, especialmente para marcar entrada y salida desde el celular. |
| Hick-Hyman | Menú por rol y opciones agrupadas según la tarea. |
| Miller | Información separada en bloques: solicitud, disponibilidad, revisión y resultado. |
| Jakob | Controles y convenciones de navegación web conocidos. |
| Postel | Entradas nativas y formatos de salida consistentes, sin alterar las reglas de negocio. |
| Gestalt | Proximidad entre campos y etiquetas, similitud de estados y separación visual de paneles. |
| Donald Norman | Etiquetas y controles que indican su función, revisión de sus efectos y retroalimentación. |

## Arquitectura y verificación

La presentación utiliza HTML, CSS y JavaScript, con datos de demostración separados de la vista. De acuerdo con Clean Architecture y Humble Object, la interfaz presenta resultados sin acceder a los repositorios ni reimplementar las reglas de negocio del núcleo. Se abre desde `src/presentation/index.html`, sin instalación ni compilación.

El perfil de demostración permite recorrer las cuatro identidades. Los controles de escenarios muestran respuestas preparadas; no autentican usuarios, no persisten registros ni conectan con PostgreSQL, el directorio institucional o Becas/Planilla. Los demás procesos se representan mediante pantallas y vistas previas. El cierre temporal puede simularse, pero no se incorpora una operación manual de cierre ni de pago. El formato CSV institucional queda pendiente de confirmación.

Se verificaron la sintaxis de los archivos JavaScript, la generación de las vistas por rol, los resultados de los tres casos de uso con datos preparados y la conservación del cierre ante otra solicitud. La revisión de contraste de ocho pares principales obtuvo un mínimo de 5,43:1. Queda pendiente la comprobación visual en navegador, móvil, teclado y zoom al 200 %, así como la evaluación de usabilidad con usuarios. La maqueta no acredita el desempeño, disponibilidad o cumplimiento de los contratos del núcleo.

## Referencias

- Enunciado del proyecto, entregables A.14 y B; contratos CU-01, CU-02 y CU-03; atributos QA-01, QA-02 y QA-03.
- Apuntes de IC-6821: `03_Conceptos_Fundamentales_UX_UI_Usabilidad.pdf` (pp. 4–7 y 10–12); `04_Heuristicas_y_Leyes_de_Diseno.pdf` (pp. 3–9 y 11–16); `07_Componentes_UI_y_Software_de_Diseno.pdf` (pp. 3–16, 21–26 y 30–43); `02_De_requerimientos_al_disenno.pdf` (pp. 11–16).
