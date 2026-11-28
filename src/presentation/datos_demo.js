/* Datos sintéticos y respuestas preparadas. No ejecuta reglas de negocio. */
window.DEMO = {
  corte: '30 de noviembre de 2026 · 07:55',
  personas: [
    {id:'estudiante',nombre:'Alex Rivera',rol:'Estudiante de la Escuela',codigo:'EST-01',inicio:'reservas'},
    {id:'asistente',nombre:'Ana Solís',rol:'Asistente',codigo:'AS-01',lab:'N1',inicio:'mis-turnos'},
    {id:'coordinador',nombre:'Valeria Soto',rol:'Coordinación de laboratorio',codigo:'CL-01',lab:'N1',inicio:'horario'},
    {id:'soporte',nombre:'Diego Mora',rol:'Coordinación de Soporte',codigo:'CS-01',inicio:'horario'}
  ],
  laboratorios:[{id:'N1',nombre:'Laboratorio N1',campus:'Campus Norte'},{id:'N2',nombre:'Laboratorio N2',campus:'Campus Norte'},{id:'S1',nombre:'Laboratorio S1',campus:'Campus Sur'},{id:'S2',nombre:'Laboratorio S2',campus:'Campus Sur'}],
  asistentes:[{id:'AS-01',nombre:'Ana Solís',categoria:'Categoría 1',estado:'Activo',tope:'10 h',asignadas:'6 h',disponibilidad:'Lunes, 08:00–16:00'},{id:'AS-02',nombre:'Luis Vega',categoria:'Categoría 2',estado:'Activo',tope:'12 h',asignadas:'10 h',disponibilidad:'Lunes, 08:00–16:00'},{id:'AS-03',nombre:'Marta León',categoria:'Categoría 1',estado:'Inactivo',tope:'10 h',asignadas:'Sin nuevas asignaciones',disponibilidad:'No aplica'},{id:'AS-04',nombre:'Julia Rojas',categoria:'Categoría 1',estado:'Activo',tope:'10 h',asignadas:'4 h',disponibilidad:'Lunes, 08:00–16:00'},{id:'AS-05',nombre:'Pablo Mena',categoria:'Categoría 2',estado:'Activo',tope:'12 h',asignadas:'4 h',disponibilidad:'Lunes, 08:00–16:00'}],
  cobertura:{N1:'Ana Solís',N2:'Luis Vega',S1:'Julia Rojas',S2:'Pablo Mena'},
  horarios:{N1:[['Lun 30/11','08:00–12:00','Ana Solís','Asignado'],['Mar 01/12','08:00–12:00','Luis Vega','Asignado'],['Mié 02/12','08:00–10:00','Ana Solís','Oferta abierta'],['Jue 03/12','10:00–12:00','Luis Vega','Asignado']],N2:[['Lun 30/11','08:00–12:00','Luis Vega','Asignado']],S1:[['Lun 30/11','08:00–12:00','Julia Rojas','Asignado']],S2:[['Lun 30/11','08:00–12:00','Pablo Mena','Asignado']]},
  navegacion:{estudiante:[['reservas','Reservas'],['convocatoria','Convocatoria']],asistente:[['mis-turnos','Mis turnos y cambios'],['asistencia','Entrada y salida'],['maquinas','Máquinas']],coordinador:[['horario','Horario y cobertura'],['maquinas','Máquinas']],soporte:[['horario','Horario y cobertura'],['convocatoria','Convocatoria y selección'],['asistentes','Asistentes'],['reportes','Uso de laboratorios'],['cierres','Tarifas y cierres']]},
  asignacion:{
    ok:{titulo:'Asignación válida',contexto:'Ana está activa. Tiene 6 h asignadas de un tope de 10 h. Declaró disponibilidad de 08:00 a 16:00.',ok:true,duracion:'2 h',total:'8 h'},
    consentimiento:{titulo:'Aceptación del propio asistente',contexto:'Ana aceptó expresamente el bloque 16:00–18:00 el 29/11/2026 a las 17:00. La aceptación está registrada por el asistente.',inicio:'16:00',fin:'18:00',ok:true,duracion:'2 h',total:'8 h',consentimiento:true},
    disponibilidad:{titulo:'Bloque no disponible',contexto:'El bloque 16:00–18:00 está fuera de la disponibilidad de Ana. No hay aceptación del asistente.',inicio:'16:00',fin:'18:00',mensaje:'Este bloque no está en la disponibilidad declarada y no hay aceptación de Ana. Elige un bloque disponible; no se registró el turno.'},
    traslape:{titulo:'Traslape en otro campus',contexto:'Ana tiene un turno en Campus Sur de 12:00 a 14:00.',mensaje:'Ana ya tiene un turno de 12:00 a 14:00 en otro campus. Elige otra franja o asistente. No se registró el turno.'},
    tope:{titulo:'Tope semanal excedido',contexto:'Ana ya tiene 10 h asignadas de su tope de 10 h.',mensaje:'La asignación superaría el tope semanal de Ana. Elige otra persona o ajusta la franja. No se registró el turno.'},
    inactivo:{titulo:'Asistente inactivo',asistente:'AS-03',contexto:'Marta ya no está activa en el semestre.',mensaje:'Marta está inactiva. Selecciona un asistente activo. No se registró el turno.'},
    inexistente:{titulo:'Asistente no encontrado',asistente:'AS-X',contexto:'El asistente ya no figura en el listado.',mensaje:'No se encontró el asistente. Vuelve a seleccionar una persona activa. No se registró el turno.'},
    permiso:{titulo:'Permiso revocado antes de confirmar',contexto:'El permiso sobre este laboratorio dejó de estar vigente.',mensaje:'No tienes permiso vigente para asignar en este laboratorio. Contacta a Coordinación de Soporte. No se registró el turno.'},
    franja:{titulo:'Franja inválida',inicio:'14:00',fin:'12:00',contexto:'La hora final es anterior a la inicial.',mensaje:'La hora final debe ser posterior a la inicial. Corrige la franja.'}
  },
  reserva:{
    ok:{titulo:'Reserva válida: límites de 2 h y 6 h',contexto:'Alex tiene 4 h reservadas esta semana. Una reserva de 2 h alcanza exactamente el límite de 6 h. Hay cobertura de 08:00 a 12:00.',ok:true,duracion:'2 h',previas:'4 h',restantes:'2 h',total:'6 h'},
    franja:{titulo:'Franja inválida',inicio:'10:00',fin:'08:00',contexto:'El fin es anterior al inicio.',mensaje:'La hora final debe ser posterior a la inicial. Corrige la franja.'},
    duracion:{titulo:'Reserva de más de 2 h',fin:'11:00',duracion:'3 h',contexto:'Solicitud de 3 h; supera la duración permitida.',mensaje:'Una reserva no puede superar 2 h. Reduce la franja. No se confirmó la solicitud.'},
    activa:{titulo:'Otra reserva activa',contexto:'Alex ya tiene una reserva activa de 08:00 a 09:00 en Laboratorio S2.',mensaje:'Ya tienes una reserva activa en el sistema. Consulta su estado antes de solicitar otra. No se confirmó una nueva reserva.'},
    tope:{titulo:'Más de 6 h semanales',previas:'5 h',restantes:'1 h',contexto:'Alex acumula 5 h esta semana y solicita 2 h adicionales.',mensaje:'La solicitud superaría las 6 h semanales. Ajusta la duración a tus horas restantes. No se confirmó la reserva.'},
    cobertura:{titulo:'Sin cobertura de asistentes',inicio:'17:00',fin:'19:00',contexto:'El laboratorio no tiene cobertura de asistentes de 17:00 a 19:00.',mensaje:'No hay cobertura de asistentes para toda la franja. Elige otro horario o laboratorio. No se confirmó la reserva.'},
    averia:{titulo:'Máquina fuera de servicio',maquina:'03',contexto:'La máquina 03 está fuera de servicio.',mensaje:'La máquina está fuera de servicio. Selecciona una disponible. No se confirmó la reserva.'},
    ocupada:{titulo:'Máquina ocupada',maquina:'02',contexto:'La máquina 02 tiene otra reserva en esta franja.',mensaje:'La máquina está ocupada en esa franja. Elige otra máquina u horario. No se confirmó la reserva.'},
    inexistente:{titulo:'Máquina no encontrada',maquina:'XX',contexto:'La máquina ya no figura en el laboratorio.',mensaje:'No se encontró la máquina. Vuelve a seleccionar una de la lista. No se confirmó la reserva.'},
    incompatible:{titulo:'Máquina de otro laboratorio',maquina:'AJENA',contexto:'La máquina pertenece a otro laboratorio.',mensaje:'La máquina no pertenece al laboratorio elegido. Selecciona una del laboratorio actual. No se confirmó la reserva.'}
  },
  estadosReserva:[
    {estado:'Activa',tipo:'',texto:'Reserva del lunes 30/11, 08:00–10:00. Presentarse durante los primeros 15 minutos.'},
    {estado:'Completada',tipo:'neutral',texto:'Uso finalizado · 23/11, 08:00–10:00. Se conserva el historial.'},
    {estado:'Liberada por inasistencia',tipo:'warning',texto:'30/11, 08:15. Reserva liberada automáticamente por inasistencia en los primeros 15 min.'},
    {estado:'Cancelada por falta de cobertura',tipo:'error',texto:'Se perdió la cobertura del turno de 08:00–10:00. Tu reserva se canceló. Busca otra franja con cobertura.'},
    {estado:'Cancelada por avería',tipo:'error',texto:'La máquina salió de servicio. Tu reserva futura se canceló. Busca otra máquina disponible.'}
  ],
  ofertas:[['Abierta','Ana ofrece el turno del 02/12, 08:00–10:00. Nadie lo ha tomado; puede retirarlo.'],['Tomada · pendiente de aprobación','Luis, asistente del mismo laboratorio, tomó la oferta. Ana sigue viendo el cambio pendiente.'],['Aprobada','Traslape y tope verificados; Luis queda como único responsable.'],['Rechazada','El coordinador rechazó el cambio. No se exige explicación; Ana conserva la responsabilidad.'],['Vencida','Nadie tomó la oferta. Venció el 01/12 a las 08:00, 24 h antes del turno. Ana conserva la responsabilidad.'],['Retirada','Ana retiró la oferta antes de que alguien la tomara. Conserva su turno.'],['Aprobación impedida','El cambio no puede aprobarse por traslape o exceso del tope del solicitante. El acuerdo entre asistentes no exime estas reglas.']],
  cierre:{periodo:'Noviembre de 2026',fecha:'01/12/2026 · 00:00',id:'CIERRE-DEMO-2026-11',total:42250,exceso:1,
    detalles:[{id:'AS-01',nombre:'Ana Solís',categoria:'Categoría 1',regulares:8,recargo:2,exceso:1,monto:21000},{id:'AS-02',nombre:'Luis Vega',categoria:'Categoría 2',regulares:6,recargo:2,exceso:0,monto:21250}],
    marcas:[['Ana Solís','23/11/2026','08:00','12:00','4 h'],['Ana Solís','25/11/2026','08:00','12:00','4 h'],['Ana Solís','29/11/2026','18:00','21:00','3 h · 1 h sobre tope'],['Luis Vega','24/11/2026','08:00','14:00','6 h'],['Luis Vega','27/11/2026','18:00','20:00','2 h']],
    csv:'# REPORTE MENSUAL DE ASISTENCIAS - PERIODO 11/2026\n# FECHA DE CIERRE: 2026-12-01 00:00:00\nID_ASISTENTE,NOMBRE,CATEGORIA,HORAS_REGULARES,HORAS_RECARGO,HORAS_SOBRE_TOPE_SIN_PAGO,MONTO_TOTAL\nAS-01,Ana Solís,CATEGORIA_1,8.00,2.00,1.00,21000.00\nAS-02,Luis Vega,CATEGORIA_2,6.00,2.00,0.00,21250.00\n# TOTAL PLANILLA: ₡42250.00 | HORAS NO PAGADAS POR EXCESO: 1.00h\n'
  },
  reportes:{'2026-11-23':[['N1',1,'32 h'],['N2',0,'28 h'],['S1',2,'24 h'],['S2',null,null]],'2026-11-30':[['N1',1,'4 h'],['N2',0,'2 h'],['S1',0,'3 h'],['S2',0,'1 h']]}
};
