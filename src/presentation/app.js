/* Presentación local: navegación, formularios y estados de respuestas preparadas.
 * No importa el núcleo, consulta repositorios ni decide reglas del dominio.
 */
(() => {
  'use strict';
  const D = window.DEMO;
  const main = document.querySelector('#contenido');
  const identity = document.querySelector('#identidad');
  const escape = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const money = value => new Intl.NumberFormat('es-CR',{style:'currency',currency:'CRC',minimumFractionDigits:2}).format(value);
  const date = value => value ? value.split('-').reverse().join('/') : 'Sin fecha';
  let state;
  let timer;
  const person = () => D.personas.find(p => p.id === state.role);
  const lab = () => D.laboratorios.find(l => l.id === state.lab);
  const source = () => `<p class="source">Datos de ejemplo · corte: ${escape(D.corte)}.</p>`;
  const badge = (text,type='') => `<span class="badge ${type}">${escape(text)}</span>`;
  const notice = (text,type='') => `<div class="notice ${type}">${escape(text)}</div>`;
  const heading = (title,subtitle) => `<header class="page-head"><h1>${escape(title)}</h1><p class="muted">${escape(subtitle)}</p></header>`;
  const facts = pairs => `<dl class="facts">${pairs.map(([key,value])=>`<div><dt>${escape(key)}</dt><dd>${escape(value)}</dd></div>`).join('')}</dl>`;
  const table = (headers,rows,caption,numeric=[]) => `<div class="table-wrap" tabindex="0" role="region" aria-label="${escape(caption)}"><table><caption>${escape(caption)}</caption><thead><tr>${headers.map((h,i)=>`<th scope="col"${numeric.includes(i)?' class="num"':''}>${escape(h)}</th>`).join('')}</tr></thead><tbody>${rows.map(row=>`<tr>${row.map((cell,i)=>`<td${numeric.includes(i)?' class="num"':''}>${escape(cell ?? 'Sin datos')}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
  const select = (id,label,options,value,extra='') => `<div class="field"><label for="${id}">${escape(label)}</label><select id="${id}" name="${id}" ${extra}>${options.map(([v,t])=>`<option value="${escape(v)}"${String(v)===String(value)?' selected':''}>${escape(t)}</option>`).join('')}</select></div>`;
  const input = (id,label,type,value,extra='') => `<div class="field"><label for="${id}">${escape(label)}</label><input id="${id}" name="${id}" type="${type}" value="${escape(value)}" ${extra}></div>`;
  function fresh(role='estudiante') {
    clearTimeout(timer);
    state={role,view:D.personas.find(p=>p.id===role).inicio,lab:'N1',campus:'Campus Norte',examples:{assign:'ok',reserve:'ok'},draft:null,review:false,message:null,turnos:[],reservas:[],completed:false,closeState:'pendiente',closeExample:'exito',closed:null,attendance:'pendiente',scheduleWeek:'2026-W49',offer:0,reservationState:0,week:'2026-11-23'};
  }
  function contextSelector() {
    if (person().lab) return `<p class="context-line"><strong>${escape(lab().nombre)}</strong> · ${escape(lab().campus)} · ${state.role==='coordinador'?'Solo tu laboratorio':'Tu laboratorio de turno'}</p>`;
    const available = D.laboratorios.filter(l=>l.campus===state.campus);
    return `<div class="field-grid">${select('campus','Campus', [['Campus Norte','Campus Norte'],['Campus Sur','Campus Sur']],state.campus)}${select('laboratorio','Laboratorio',available.map(l=>[l.id,l.nombre]),state.lab)}</div>`;
  }
  function example(operation) { return D[operation==='assign'?'asignacion':'reserva'][state.examples[operation]]; }
  function model(operation) {
    const x=example(operation);
    const common={fecha:'2026-11-30',inicio:x.inicio || (operation==='assign'?'12:00':'08:00'),fin:x.fin || (operation==='assign'?'14:00':'10:00')};
    return operation==='assign'?{...common,asistente:x.asistente||'AS-01'}:{...common,maquina:`${state.lab}-${x.maquina||'01'}`};
  }
  function demoCases(operation) {
    const cases=D[operation==='assign'?'asignacion':'reserva'];
    return `<details class="demo-tools"><summary>Escenarios de demostración</summary>${select('caso-demo','Escenario',Object.entries(cases).map(([id,x])=>[id,x.titulo]),state.examples[operation])}<div class="actions"><button class="secondary" type="button" data-action="load-case" data-operation="${operation}">Cargar escenario</button></div></details>`;
  }
  function machineList() {
    return `<ul class="machine-list">${[['01','Disponible',''],['02','Ocupada','warning'],['03','Fuera de servicio','error']].map(([id,status,type])=>`<li><strong>${escape(state.lab)}-${id}</strong>${badge(status,type)}</li>`).join('')}</ul>`;
  }
  function resultRecords(operation) {
    const records=operation==='assign'?state.turnos:state.reservas;
    if(!records.length) return `<div class="empty"><h3>${operation==='assign'?'Sin nuevas asignaciones':'Sin reserva confirmada'}</h3><p>Las solicitudes confirmadas aparecerán aquí.</p></div>`;
    return records.map(r=>`<section class="panel"><div class="panel-heading"><h2>${operation==='assign'?'Turno asignado':'Tu reserva'}</h2>${badge(operation==='assign'?'Confirmado':'Activa')}</div>${facts([['Referencia',r.id],['Laboratorio',r.lab],['Responsable',r.nombre],['Fecha',date(r.fecha)],['Horario',`${r.inicio}–${r.fin}`],['Duración',r.duracion]])}${operation==='reserve'?'<p class="hint">Preséntate durante los primeros 15 minutos.</p>':''}</section>`).join('');
  }
  function operationForm(operation) {
    const assigning=operation==='assign';
    const x=example(operation);
    const v=state.draft || (state.draft=model(operation));
    let options=assigning?D.asistentes.filter(a=>a.estado==='Activo'||a.id===v.asistente).map(a=>[a.id,`${a.nombre} · ${a.categoria}`]):[['01','Disponible'],['02','Ocupada'],['03','Fuera de servicio']].map(([id,status])=>[`${state.lab}-${id}`,`${state.lab}-${id} · ${status}`]);
    const current=assigning?v.asistente:v.maquina;
    const selectedAssistant=assigning?D.asistentes.find(a=>a.id===v.asistente):null;
    if(!options.some(([id])=>id===current)) options.push([current,assigning?'Asistente no encontrado':`${current} · selección desactualizada`]);
    return `<form id="operation-form" data-operation="${operation}"><fieldset><legend><span class="step">1</span>${assigning?'Elige responsable y franja':'Elige máquina y franja'}</legend><div class="field-grid">${select(assigning?'asistente':'maquina',assigning?'Asistente':'Máquina',options,current,'required')}${input('fecha','Fecha','date',v.fecha,'required')}${input('inicio','Hora de inicio','time',v.inicio,'required')}${input('fin','Hora de fin','time',v.fin,'required')}</div></fieldset>${state.examples[operation]!=='ok'?`<div class="notice neutral"><strong>Información de la solicitud</strong><p class="hint">${escape(x.contexto)}</p></div>`:''}${assigning?facts([['Categoría',D.asistentes.find(a=>a.id===v.asistente)?.categoria||'Sin datos'],['Horas ya asignadas',state.examples.assign==='tope'?'10 h':selectedAssistant?.asignadas||'Sin datos'],['Tope semanal',selectedAssistant?.tope||'Sin datos'],['Disponibilidad declarada',selectedAssistant?.disponibilidad||'Sin datos'],['Aceptación del asistente',x.consentimiento?'Registrada por Ana · 29/11':'No registrada']]):facts([['Duración del escenario',x.duracion||'2 h'],['Reservadas esta semana',x.previas||'4 h'],['Horas restantes',x.restantes||'2 h']])}<div class="actions"><button type="submit"${state.completed?' disabled':''}>Revisar solicitud</button><button class="secondary" type="button" data-action="reset-form">Restablecer campos</button></div></form>${state.review?review(operation):''}`;
  }
  function review(operation) {
    const v=state.draft;
    const name=operation==='assign'?(D.asistentes.find(a=>a.id===v.asistente)?.nombre||'Asistente no encontrado'):person().nombre;
    return `<section class="panel review" id="revision" tabindex="-1"><h2><span class="step">2</span>Revisa antes de confirmar</h2>${facts([['Persona',name],['Laboratorio',lab().nombre],['Fecha',date(v.fecha)],['Franja',`${v.inicio}–${v.fin}`],...(operation==='reserve'?[['Máquina',v.maquina]]:[])])}<div class="actions"><button type="button" data-action="confirm" data-operation="${operation}">${operation==='assign'?'Asignar turno':'Reservar máquina'}</button><button class="secondary" type="button" data-action="edit">Volver a editar</button></div></section>`;
  }
  function reservations() {
    const r=D.estadosReserva[state.reservationState];
    return heading('Reservas de máquinas','Consulta las máquinas disponibles y selecciona una franja.')+contextSelector()+demoCases('reserve')+`<div class="columns"><section class="panel"><h2>Reservar una máquina</h2>${operationForm('reserve')}</section><div><section class="panel"><h2>${escape(lab().nombre)}</h2><p class="muted">${escape(lab().campus)} · lunes 30/11</p>${badge('Cobertura · 08:00–12:00')}<p class="hint">Responsable: ${escape(D.cobertura[state.lab])}.</p>${machineList()}</section><section class="panel"><h2>Antes de reservar</h2><ul class="rule-list"><li>Máximo <strong>2 h</strong> por reserva.</li><li>Una sola reserva activa en todo el sistema.</li><li>Máximo <strong>6 h</strong> por semana, incluida esta reserva.</li><li>La franja completa debe tener cobertura.</li></ul></section></div></div><section aria-label="Reservas confirmadas" id="confirmed-reservations">${resultRecords('reserve')}</section><section class="panel"><h2>Estados y avisos de reserva</h2><p class="hint">Consulta estados alternativos sin modificar tu reserva.</p>${select('estado-reserva','Estado a consultar',D.estadosReserva.map((x,i)=>[i,x.estado]),state.reservationState)}<div style="margin-top:16px">${badge(r.estado,r.tipo)}</div><p style="margin-top:12px">${escape(r.texto)}</p></section>`;
  }
  function schedule() {
    const rows=state.scheduleWeek==='2026-W49'?D.horarios[state.lab]:[];
    return heading('Horario y cobertura','Organiza la semana y revisa las franjas que necesitan atención.')+contextSelector()+`<section class="panel"><div class="panel-heading"><h2>Horario semanal</h2>${badge(lab().nombre,'neutral')}</div>${input('semana-horario','Semana a consultar','week',state.scheduleWeek)}${rows.length?table(['Día','Horario','Responsable único','Estado'],rows,'Horario semanal · '+lab().nombre):notice('No hay datos para esta semana.','neutral')}${state.lab==='N1'&&state.scheduleWeek==='2026-W49'?`<div class="cards"><div class="notice warning"><strong>Pendiente de reasignación</strong><p>Viernes 04/12, 08:00–10:00. Baja de Marta. Requiere reasignación.</p></div><div class="notice error"><strong>Terminado sin cobertura</strong><p>Viernes 27/11, 10:00–12:00. Responsable: Luis. Sin marca de entrada; aviso al coordinador.</p></div></div><details><summary>Cambios pendientes</summary><p>Oferta de Ana del 02/12, tomada por Luis. Antes de aprobar se verifican nuevamente traslape y tope.</p><div class="actions"><button type="button" class="secondary" data-action="aux" data-message="Aprobación: traslape y tope verificados. Luis queda como responsable.">Ver aprobación</button><button type="button" class="secondary" data-action="aux" data-message="Rechazo: Ana conserva su turno.">Ver rechazo</button><button type="button" class="secondary" data-action="aux" data-message="No se aprueba: el solicitante supera el tope o tiene un traslape. Se conserva la responsabilidad anterior.">Ver validación fallida</button></div></details>`:notice('No hay incidencias para el laboratorio y la semana seleccionados.','neutral')}</section>${demoCases('assign')}<section class="panel"><h2>Asignar un turno</h2>${operationForm('assign')}</section><div id="confirmed-shifts">${resultRecords('assign')}</div>`;
  }
  function ownShifts() {
    const offer=D.ofertas[state.offer];
    return heading('Mis turnos y cambios','Tus responsabilidades y los cambios de turno del mismo laboratorio.')+contextSelector()+`<section class="panel"><h2>Semana del 30 nov al 6 dic de 2026</h2>${table(['Día','Franja','Laboratorio','Responsable'],[['Lun 30/11','08:00–12:00','N1','Ana Solís'],['Mié 02/12','08:00–10:00','N1','Ana Solís']],'Turnos de Ana')}<div class="actions"><button type="button" class="secondary" data-action="offer-own">Ver oferta de mi turno</button></div></section><section class="panel"><h2>Oferta del 02/12 · 08:00–10:00</h2>${select('estado-oferta','Estado a consultar',D.ofertas.map((x,i)=>[i,x[0]]),state.offer)}<p style="margin-top:16px">${badge(offer[0],'neutral')}</p><p>${escape(offer[1])}</p>${state.offer===0?'<button type="button" class="secondary" data-action="withdraw-offer">Ver retiro de oferta</button>':''}<p class="hint">La oferta no tomada vence 24 h antes del turno.</p></section><section class="panel"><h2>Ofertas del Laboratorio N1</h2><p>Luis ofrece el jueves 03/12, 10:00–12:00. Solo asistentes del mismo laboratorio.</p><button type="button" class="secondary" data-action="aux" data-message="Ana toma la oferta de Luis. Pendiente de aprobación del coordinador.">Ver toma de oferta</button></section>`;
  }
  function attendance() {
    const entered=state.attendance!=='pendiente', exited=state.attendance==='salida';
    return heading('Entrada y salida','Registra tu presencia desde el celular, al llegar y al salir.')+contextSelector()+`<section class="panel attendance"><p class="eyebrow">LUNES 30 NOV</p><h2>Ana Solís · Laboratorio N1</h2><p class="attendance-time">08:00–12:00</p><p class="muted">Las marcas reales determinan las horas trabajadas.</p>${notice(exited?'Salida: 12:05. Entrada: 07:58.':entered?'Entrada: 07:58. Salida pendiente.':'Todavía no hay marca de entrada.',entered?'':'neutral')}<button class="touch-button" type="button" data-action="mark"${exited?' disabled':''}>${exited?'Marcas completas':entered?'Marcar salida':'Marcar entrada'}</button></section>`;
  }
  function machines() {
    return heading('Máquinas','Consulta el estado operativo de las máquinas de tu laboratorio.')+contextSelector()+`<section class="panel"><h2>Estado de las máquinas</h2>${machineList()}</section><section class="panel"><h2>${state.role==='asistente'?'Reportar avería o reparación':'Registrar reparación'}</h2>${select('maquina-diseno','Máquina',[['01','N1-01 · en servicio'],['03','N1-03 · fuera de servicio']],'03')}<p class="hint">Una avería cancela reservas futuras y avisa a las personas afectadas. Registrar reparación restablece la disponibilidad.</p><div class="actions">${state.role==='asistente'?'<button class="secondary" type="button" data-action="aux" data-message="Vista previa: máquina fuera de servicio; cancelación de reservas futuras y aviso a estudiantes afectados.">Ver resultado de avería</button>':''}<button class="secondary" type="button" data-action="aux" data-message="Vista previa: máquina en servicio, disponible según cobertura y reservas.">Ver resultado de reparación</button></div></section>`;
  }
  function recruitment() {
    if(state.role==='estudiante') return heading('Convocatoria de asistentes','Indica cuándo podrías trabajar y los laboratorios de tu interés.')+`<section class="panel"><div class="panel-heading"><h2>I semestre 2027</h2>${badge('Convocatoria abierta')}</div><p>Postulante: Alex Rivera.</p><form id="design-form"><fieldset><legend>Disponibilidad para trabajar</legend><div class="field-grid">${select('dia-postulacion','Día',[['lunes','Lunes'],['martes','Martes'],['miercoles','Miércoles'],['jueves','Jueves'],['viernes','Viernes']],'lunes')}${input('post-inicio','Desde','time','08:00','required')}${input('post-fin','Hasta','time','12:00','required')}</div></fieldset><fieldset><legend>Laboratorios de interés</legend><div class="check-group">${D.laboratorios.map(l=>`<label><input type="checkbox" name="interes" value="${l.id}"${l.id==='N1'?' checked':''}>${escape(l.nombre+' · '+l.campus)}</label>`).join('')}</div></fieldset><button class="secondary" type="submit">Previsualizar postulación</button></form></section><section class="panel"><h2>Seguimiento de la postulación</h2>${table(['Etapa','Información'],[['En revisión','Bloques y laboratorios recibidos'],['Entrevista','08/12/2026 · 10:00 · Diego Mora'],['Admitida','Categoría 1; tope registrado por soporte según Becas'],['Rechazada','Puede volver a postularse el semestre siguiente']],'Etapas posibles de una postulación')}</section>`;
    return heading('Convocatoria y selección','Gestiona las postulaciones, entrevistas y admisiones por semestre.')+`<div class="columns equal"><section class="panel"><h2>Convocatoria</h2>${select('semestre','Semestre',[['2027-1','I semestre 2027'],['2026-2','II semestre 2026']],'2027-1')}<div class="actions"><button class="secondary" type="button" data-action="aux" data-message="Vista previa: convocatoria del semestre seleccionado abierta.">Ver apertura de convocatoria</button></div></section><section class="panel"><h2>Postulaciones</h2>${table(['Estudiante','Disponibilidad','Laboratorios'],[['Alex Rivera','Lun 08:00–12:00','N1, N2'],['Elena Prado','Mar 08:00–14:00','S1, S2']],'Postulaciones · I semestre 2027')}</section></div><section class="panel"><h2>Entrevista y decisión</h2><form id="interview-form"><div class="field-grid">${select('postulante','Postulante',[['alex','Alex Rivera'],['elena','Elena Prado']],'alex')}${input('entrevistador','Quién realiza la entrevista','text','Diego Mora','required')}${input('fecha-entrevista','Fecha de entrevista','date','2026-12-08','required')}${input('hora-entrevista','Hora','time','10:00','required')}<div class="field full"><label for="resultado-entrevista">Resultado de la entrevista</label><textarea id="resultado-entrevista" required>Disponibilidad confirmada para los bloques solicitados.</textarea></div></div><fieldset><legend>Decisión</legend><div class="radio-group"><label><input type="radio" name="decision" value="admitida" checked>Admitir</label><label><input type="radio" name="decision" value="rechazada">Rechazar</label></div></fieldset><div class="field-grid">${select('categoria','Categoría',[['1','Categoría 1'],['2','Categoría 2']],'1')}${input('tope-admision','Tope semanal fijado por Becas (h)','number','10','min="0.5" step="0.5" required')}</div><button class="secondary" type="submit">Previsualizar entrevista y decisión</button></form><p class="hint">Una persona rechazada puede postularse el semestre siguiente.</p></section>`;
  }
  function assistants() {
    return heading('Asistentes','Consulta la actividad del semestre y los topes informados por Becas.')+`<section class="panel"><h2>II semestre 2026</h2>${table(['Asistente','Categoría','Estado','Tope semanal'],D.asistentes.map(a=>[a.nombre,a.categoria,a.estado,a.tope]),'Asistentes · semestre actual')}<div class="field-grid">${select('asistente-diseno','Asistente',D.asistentes.map(a=>[a.id,a.nombre]),'AS-01')}${input('nuevo-tope','Tope comunicado por Becas (h/semana)','number','10','min="0.5" step="0.5"')}</div><div class="actions"><button type="button" class="secondary" data-action="aux" data-message="Vista previa del ajuste del tope semanal comunicado por Becas.">Previsualizar ajuste de tope</button><button type="button" class="secondary" data-action="aux" data-message="Vista previa de baja: asistente inactivo. Turnos futuros pendientes de reasignación.">Ver baja</button><button type="button" class="secondary" data-action="aux" data-message="Vista previa de renuncia: asistente inactivo. Turnos futuros pendientes de reasignación.">Ver renuncia</button></div><p class="hint">Baja y renuncia no borran las marcas ni las horas efectivamente trabajadas.</p></section>`;
  }
  function reports() {
    const rows=D.reportes[state.week].filter(r=>r[0]===state.lab).map(([id,out,hours])=>[D.laboratorios.find(l=>l.id===id).nombre,out,hours]);
    return heading('Uso de laboratorios','Consulta el uso y las máquinas fuera de servicio por laboratorio y semana.')+contextSelector()+`<section class="panel">${select('semana-reporte','Semana',[['2026-11-23','23–29 noviembre de 2026'],['2026-11-30','30 noviembre–6 diciembre de 2026 · parcial']],state.week)}${table(['Laboratorio','Máquinas fuera de servicio','Uso de las demás máquinas'],rows,'Reporte semanal',[1,2])}${source()}<p class="hint">“Sin datos” indica información no disponible. La semana en curso es parcial.</p></section>`;
  }
  function closeDetails() {
    const c=state.closed;
    if(!c) return `<div class="empty"><h3>Aún no hay un cierre confirmado</h3><p>El cierre mensual se realiza el primer día del mes siguiente.</p></div>`;
    return `<section class="panel" id="closed-record"><div class="panel-heading"><h2>${escape(c.periodo)}</h2>${badge('Cierre definitivo')}</div>${facts([['Referencia',c.id],['Fecha de cierre',c.fecha],['Estado','Solo consulta']])}${table(['Asistente / categoría','Horas regulares','Horas con recargo','Horas sobre tope sin pago','Monto'],c.detalles.map(d=>[`${d.nombre} · ${d.id} · ${d.categoria}`,`${d.regulares} h`,`${d.recargo} h`,`${d.exceso} h`,money(d.monto)]),'Detalle del cierre de noviembre',[1,2,3,4])}<div class="total"><span>Total calculado</span><strong>${money(c.total)}</strong></div>${notice('1 h sobre el tope semanal, registrada y no pagada.','warning')}<a class="download" id="download-csv" download="reporte-becas-planilla-ejemplo-2026-11.csv">Descargar CSV de ejemplo</a><p class="hint">Reporte mensual para Becas/Planilla. Formato de ejemplo.</p><p class="source">Datos de ejemplo · cierre del 01/12/2026, 00:00.</p></section>`;
  }
  function closures() {
    const labels={pendiente:'Pendiente',procesando:'En proceso',definitivo:'Cierre definitivo',error:'Cierre no confirmado',cerrado:'Período ya cerrado'};
    return heading('Tarifas y cierres','Consulta el cierre mensual y las tarifas futuras.')+`<details class="demo-tools"><summary>Escenarios de demostración del cierre</summary><p>Fecha simulada: 01/12/2026. El evento representa el cierre automático de noviembre.</p>${select('caso-cierre','Escenario',[['exito','Cierre exitoso con exceso no pagado'],['datos','Error: faltan marcas o parámetros'],['archivo','Error: no se genera el archivo'],['cerrado','Período ya cerrado']],state.closeExample)}<div class="actions"><button class="secondary" data-action="simulate-close" type="button"${state.closeState==='procesando'?' disabled':''}>Simular evento de cierre</button></div><p class="hint">Restablece los datos para probar otro cierre pendiente.</p></details><section class="panel"><h2>Estado del cierre automático</h2>${badge(labels[state.closeState],state.closeState==='error'?'error':state.closeState==='pendiente'?'neutral':'')}<p style="margin-top:16px">${state.closeState==='procesando'?'Consolidando marcas y preparando el reporte…':state.closeState==='error'?'No se confirmó un cierre. Revisa los datos o el archivo indicados en el mensaje.':'El cierre se realiza el primer día del mes siguiente. No se modifica ni se recalcula un período cerrado.'}</p></section>${closeDetails()}<section class="panel"><h2>Marcas de asistencia</h2><p>Horas efectivamente registradas, no horas del horario planificado.</p>${table(['Asistente','Fecha','Entrada','Salida','Tiempo registrado'],D.cierre.marcas,'Marcas de noviembre de 2026',[4])}<p class="hint">El recargo aplica a turnos que inician a las 18:00 o después y a los de sábado y domingo.</p></section><details class="panel"><summary>Tarifas futuras</summary><p>Tarifas de ejemplo de noviembre: categoría 1, ₡2 000/h; categoría 2, ₡2 500/h; recargo 25 %.</p><form id="rates-form"><div class="field-grid">${input('tarifa-1','Categoría 1 (₡/hora)','number','2000','min="0.01" step="0.01" required')}${input('tarifa-2','Categoría 2 (₡/hora)','number','2500','min="0.01" step="0.01" required')}${input('recargo','Recargo (%)','number','25','min="0" step="0.01" required')}${input('vigencia','Vigencia futura','date','2026-12-01','min="2026-12-01" required')}</div><button class="secondary" type="submit">Previsualizar valores futuros</button></form><p class="hint">Los cambios de tarifas no afectan los cierres anteriores.</p></details>`;
  }
  const views={reservas:reservations,horario:schedule,'mis-turnos':ownShifts,asistencia:attendance,maquinas:machines,convocatoria:recruitment,asistentes:assistants,reportes:reports,cierres:closures};
  let downloadUrl;
  function render(focusId) {
    document.querySelector('#rol-contexto').textContent=person().nombre+' · '+(person().lab?'Laboratorio '+person().lab:person().rol);
    document.querySelector('#navegacion').innerHTML=D.navegacion[state.role].map(([id,title])=>`<a href="#${id}"${state.view===id?' aria-current="page"':''}>${escape(title)}</a>`).join('');
    const content=views[state.view]();
    const feedback=state.message?`<div id="feedback" tabindex="-1" role="${state.message.type==='error'?'alert':'status'}">${notice(state.message.text,state.message.type)}</div>`:'';
    main.innerHTML=content.replace('</header>','</header>'+feedback);
    if(downloadUrl){URL.revokeObjectURL(downloadUrl);downloadUrl=null;}
    const download=document.querySelector('#download-csv');
    if(download){downloadUrl=URL.createObjectURL(new Blob(['\uFEFF',state.closed.csv],{type:'text/csv;charset=utf-8'}));download.href=downloadUrl;}
    if(focusId) document.getElementById(focusId)?.focus();
  }
  function message(text,type='neutral',focus=true) {state.message={text,type};render(focus?'feedback':undefined);}
  function resetDraft() {state.draft=null;state.review=false;state.completed=false;state.message=null;}
  function navigate() {
    const id=location.hash.slice(1);
    state.view=D.navegacion[state.role].some(([v])=>v===id)?id:person().inicio;
    resetDraft();render();main.focus();
  }
  function confirm(operation) {
    const x=example(operation),expected=model(operation);
    state.review=false;
    // Igualdad con la entrada preparada: evita inventar respuestas para datos arbitrarios.
    if(Object.keys(expected).some(k=>state.draft[k]!==expected[k])) return message('La solicitud no se confirmó. Selecciona un escenario disponible para probarla.');
    if(!x.ok) return message(x.mensaje,'error');
    const record={...state.draft,id:(operation==='assign'?'TURNO':'RES')+'-DEMO-'+state.lab,lab:lab().nombre,nombre:operation==='assign'?D.asistentes.find(a=>a.id===state.draft.asistente).nombre:person().nombre,duracion:x.duracion};
    const records=operation==='assign'?state.turnos:state.reservas;
    if(records.length) return message('Ya hay un registro confirmado. Para probar otra solicitud, restablece los datos.');
    records.push(record);state.completed=true;
    message(operation==='assign'?`Turno asignado a ${record.nombre}. Total semanal: ${x.total}.`:`Reserva confirmada para ${record.nombre}. Total semanal: ${x.total}.`,'');
  }
  main.addEventListener('input',event=>{
    const form=event.target.closest('#operation-form');
    if(form){state.draft=Object.fromEntries(new FormData(form));if(state.review){state.review=false;document.querySelector('#revision')?.remove();}}
  });
  main.addEventListener('change',event=>{
    const id=event.target.id,value=event.target.value;
    if(id==='campus'){state.campus=value;state.lab=D.laboratorios.find(l=>l.campus===value).id;resetDraft();render('campus');}
    if(id==='laboratorio'){state.lab=value;resetDraft();render('laboratorio');}
    if(id==='estado-oferta'){state.offer=Number(value);render('estado-oferta');}
    if(id==='estado-reserva'){state.reservationState=Number(value);render('estado-reserva');}
    if(id==='semana-reporte'){state.week=value;render('semana-reporte');}
    if(id==='semana-horario'){state.scheduleWeek=value;render('semana-horario');}
    if(id==='caso-cierre')state.closeExample=value;
  });
  main.addEventListener('submit',event=>{
    event.preventDefault();const form=event.target;
    if(form.id==='operation-form'){
      state.draft=Object.fromEntries(new FormData(form));state.message=null;
      if(state.draft.fin<=state.draft.inicio)return message('La hora final debe ser posterior a la inicial. Corrige la franja; tus datos se conservaron.','error');
      state.review=true;render('revision');
    } else if(form.id==='design-form'){
      if(!form.querySelector('input[name="interes"]:checked'))return showAux('Selecciona al menos un laboratorio de interés.','error');
      const names=[...form.querySelectorAll('input[name="interes"]:checked')].map(i=>i.value).join(', ');
      showAux(`Vista previa de postulación: ${document.querySelector('#dia-postulacion').selectedOptions[0].text}, ${document.querySelector('#post-inicio').value}–${document.querySelector('#post-fin').value}; laboratorios ${names}. Estado: En revisión.`);
    } else if(form.id==='interview-form'){
      const decision=form.querySelector('input[name="decision"]:checked').value;
      showAux(`Vista previa de entrevista: ${document.querySelector('#postulante').selectedOptions[0].text}; ${document.querySelector('#entrevistador').value.trim()}; ${date(document.querySelector('#fecha-entrevista').value)}, ${document.querySelector('#hora-entrevista').value}. Resultado: ${document.querySelector('#resultado-entrevista').value.trim()}. ${decision==='admitida'?'Admisión propuesta en categoría '+document.querySelector('#categoria').value+'; tope '+document.querySelector('#tope-admision').value+' h/semana.':'Rechazo propuesto; puede postularse el siguiente semestre.'}`);
    } else if(form.id==='rates-form') showAux(`Vista previa de tarifas futuras: categoría 1, ${money(Number(document.querySelector('#tarifa-1').value))}/h; categoría 2, ${money(Number(document.querySelector('#tarifa-2').value))}/h; recargo ${document.querySelector('#recargo').value} %; desde ${date(document.querySelector('#vigencia').value)}. No afecta los cierres anteriores.`);
  });
  function closeMessage(text,type='neutral') {
    if(state.view==='cierres') message(text,type);
    else {state.message=null;document.querySelector('#anuncio').textContent=text;}
  }
  // Mensajes auxiliares sin reconstruir formularios, para conservar lo escrito.
  function showAux(text,type='neutral') {
    state.message={text,type};
    let feedback=document.querySelector('#feedback');
    if(!feedback){feedback=document.createElement('div');feedback.id='feedback';feedback.tabIndex=-1;feedback.setAttribute('role','status');main.querySelector('.page-head').after(feedback);}
    feedback.setAttribute('role',type==='error'?'alert':'status');feedback.innerHTML=notice(text,type);feedback.focus();
  }
  main.addEventListener('click',event=>{
    const button=event.target.closest('button[data-action]');if(!button)return;
    const action=button.dataset.action;
    if(action==='load-case'){state.examples[button.dataset.operation]=document.querySelector('#caso-demo').value;resetDraft();render();document.querySelector('#operation-form select')?.focus();}
    if(action==='reset-form'){resetDraft();render();document.querySelector('#operation-form select')?.focus();}
    if(action==='edit'){state.review=false;render();document.querySelector('#operation-form select')?.focus();}
    if(action==='confirm'){button.disabled=true;confirm(button.dataset.operation);}
    if(action==='aux')showAux(button.dataset.message);
    if(action==='offer-own'){state.offer=0;render('estado-oferta');}
    if(action==='withdraw-offer'){state.offer=5;render('estado-oferta');}
    if(action==='mark'){state.attendance=state.attendance==='pendiente'?'entrada':'salida';render();document.querySelector('.touch-button')?.focus();document.querySelector('#anuncio').textContent=state.attendance==='entrada'?'Entrada registrada a las 07:58.':'Salida registrada a las 12:05.';}
    if(action==='simulate-close'){
      if(state.closeState==='procesando')return;
      const result=state.closeExample;
      state.message=null;state.closeState='procesando';button.disabled=true;render();document.querySelector('#anuncio').textContent='En proceso del cierre.';
      timer=setTimeout(()=>{
        if(state.closed||result==='cerrado'){state.closed=state.closed||D.cierre;state.closeState='cerrado';closeMessage('El período ya estaba cerrado. Se conserva el resultado y su archivo; no se volvió a calcular.');}
        else if(result==='exito'){state.closed=D.cierre;state.closeState='definitivo';closeMessage('Cierre disponible. El exceso queda registrado sin pago.','');}
        else {state.closeState='error';closeMessage(result==='archivo'?'No se generó el reporte. El cierre no se confirmó. Revisa los datos y el formato.':'Faltan marcas completas o parámetros aplicables. No se confirmó el cierre. Revisa los datos de origen.','error');}
      },650);
    }
  });
  identity.innerHTML=D.personas.map(p=>`<option value="${p.id}">${escape(p.nombre+' · '+p.rol)}</option>`).join('');
  fresh();
  identity.addEventListener('change',()=>{fresh(identity.value);history.replaceState(null,'','#'+person().inicio);render();document.querySelector('#anuncio').textContent='Perfil cambiado; datos restablecidos.';});
  document.querySelector('#reiniciar').addEventListener('click',()=>{const role=state.role,view=state.view;fresh(role);state.view=view;render();document.querySelector('#anuncio').textContent='Datos restablecidos.';});
  window.addEventListener('hashchange',navigate);
  navigate();
})();
