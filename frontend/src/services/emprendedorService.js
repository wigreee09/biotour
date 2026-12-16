import api from "./api";

const E = "/emprendedor";
const d = (r) => r.data;

export const resumen = () => api.get(`${E}/resumen/`).then(d);

// Solicitudes y reservas
export const solicitudes = (params) => api.get(`${E}/solicitudes/`, { params }).then(d);
export const solicitud = (id) => api.get(`${E}/solicitudes/${id}/`).then(d);
export const aceptar = (id) => api.post(`${E}/solicitudes/${id}/aceptar/`).then(d);
export const rechazar = (id, motivo) => api.post(`${E}/solicitudes/${id}/rechazar/`, { motivo }).then(d);
export const cancelarReserva = (id, motivo) => api.post(`${E}/reservas/${id}/cancelar/`, { motivo }).then(d);
export const pagoRecibido = (id) => api.post(`${E}/reservas/${id}/pago-recibido/`).then(d);
export const reembolsoRealizado = (id) => api.post(`${E}/reservas/${id}/reembolso-realizado/`).then(d);

// Emprendimiento
export const misEmprendimientos = () => api.get(`${E}/emprendimientos/`).then(d);
export const emprendimiento = (id) => api.get(`${E}/emprendimientos/${id}/`).then(d);
export const editarEmprendimiento = (id, datos) => api.patch(`${E}/emprendimientos/${id}/`, datos).then(d);

// Modalidades y adicionales
const base = (id) => `${E}/emprendimientos/${id}`;
export const crearModalidad = (id, datos) => api.post(`${base(id)}/modalidades/`, datos).then(d);
export const editarModalidad = (id, mid, datos) => api.patch(`${base(id)}/modalidades/${mid}/`, datos).then(d);
export const eliminarModalidad = (id, mid) => api.delete(`${base(id)}/modalidades/${mid}/`);
export const crearAdicional = (id, datos) => api.post(`${base(id)}/adicionales/`, datos).then(d);
export const editarAdicional = (id, aid, datos) => api.patch(`${base(id)}/adicionales/${aid}/`, datos).then(d);
export const eliminarAdicional = (id, aid) => api.delete(`${base(id)}/adicionales/${aid}/`);

// Calendario
export const calendarioMes = (mid, mes) => api.get(`${E}/modalidades/${mid}/calendario/`, { params: { mes } }).then(d);
export const bloquear = (mid, fechas) => api.post(`${E}/modalidades/${mid}/calendario/bloquear/`, { fechas }).then(d);
export const habilitar = (mid, fechas) => api.post(`${E}/modalidades/${mid}/calendario/habilitar/`, { fechas }).then(d);
export const enlaceIcs = (id) => api.get(`${base(id)}/calendario-ics/`).then(d);
export const regenerarIcs = (id) => api.post(`${base(id)}/calendario-ics/regenerar/`).then(d);

// Propuestas de cambio
export const cambios = () => api.get(`${E}/cambios/`).then(d);
export const proponerCambio = (datos) => api.post(`${E}/cambios/`, datos).then(d);
export const proponerFoto = (formData) => api.post(`${E}/cambios/fotografia/`, formData).then(d);

// Evaluaciones
export const evaluaciones = () => api.get(`${E}/evaluaciones/`).then(d);
export const responderEvaluacion = (id, respuesta) => api.post(`${E}/evaluaciones/${id}/responder/`, { respuesta }).then(d);
export const solicitarRevision = (id, motivo) => api.post(`${E}/evaluaciones/${id}/solicitar-revision/`, { motivo }).then(d);

// Plan
export const suscripcion = () => api.get(`${E}/suscripcion/`).then(d);
export const noRenovar = () => api.post(`${E}/suscripcion/no-renovar/`).then(d);
export const planes = () => api.get(`${E}/planes/`).then(d);
export const solicitarCambioPlan = (planId, comentario) => api.post(`${E}/suscripcion/cambiar-plan/`, { plan_id: planId, comentario }).then(d);
export const cancelarCambioPlan = () => api.delete(`${E}/suscripcion/cambiar-plan/`);
export const renovar = () => api.post(`${E}/suscripcion/renovar/`).then(d);
