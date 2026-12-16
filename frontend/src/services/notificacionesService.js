import api from "./api";

export const notificaciones = () => api.get("/notificaciones/").then((r) => r.data);
export const marcarLeida = (id) => api.post(`/notificaciones/${id}/leida/`);
export const marcarTodas = () => api.post("/notificaciones/marcar-todas/");
