import api from "./api";

export const obtenerCatalogos = () => api.get("/catalogos/").then((r) => r.data);
export const buscarEmprendimientos = (params) => api.get("/emprendimientos/", { params }).then((r) => r.data);
export const obtenerEmprendimiento = (id) => api.get(`/emprendimientos/${id}/`).then((r) => r.data);
export const obtenerEvaluaciones = (id, page = 1) =>
  api.get(`/emprendimientos/${id}/evaluaciones/`, { params: { page } }).then((r) => r.data);
export const obtenerDisponibilidad = (modalidadId, desde, hasta) =>
  api.get(`/modalidades/${modalidadId}/disponibilidad/`, { params: { desde, hasta } }).then((r) => r.data);
