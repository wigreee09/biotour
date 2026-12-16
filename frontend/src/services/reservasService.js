import api from "./api";

/** adicionales: {id: cantidad} */
export function cotizar({ modalidadId, fechaInicio, fechaFin, personas, adicionales = {} }) {
  const lista = Object.entries(adicionales)
    .filter(([, cant]) => cant > 0)
    .map(([id, cant]) => `${id}:${cant}`)
    .join(",");
  return api
    .get("/reservas/cotizar/", {
      params: {
        modalidad_id: modalidadId,
        fecha_inicio: fechaInicio,
        fecha_fin: fechaFin || undefined,
        personas,
        adicionales: lista || undefined,
      },
    })
    .then((r) => r.data);
}

export const crearSolicitud = (datos) => api.post("/reservas/", datos).then((r) => r.data);
export const misReservas = (params) => api.get("/reservas/mias/", { params }).then((r) => r.data);
export const detalleReserva = (id) => api.get(`/reservas/${id}/`).then((r) => r.data);
export const simularCancelacion = (id) => api.get(`/reservas/${id}/cancelacion/`).then((r) => r.data);
export const cancelarReserva = (id, motivo) => api.post(`/reservas/${id}/cancelar/`, { motivo }).then((r) => r.data);
export const evaluarReserva = (id, datos) => api.post(`/reservas/${id}/evaluacion/`, datos).then((r) => r.data);
export const misEvaluaciones = () => api.get("/evaluaciones/mias/").then((r) => r.data);
