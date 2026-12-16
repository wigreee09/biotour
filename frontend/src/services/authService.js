import api from "./api";

/** Puente: la sesión ya iniciada en el Portal entrega los tokens (cookie de sesión + CSRF). */
export const desdeSesion = () => {
  const csrf = document.querySelector('meta[name="csrf-token"]')?.content;
  return api.post("/auth/desde-sesion/", null, { headers: { "X-CSRFToken": csrf } }).then((r) => r.data);
};
export const logout = (refresh) => api.post("/auth/logout/", { refresh });
export const obtenerMe = () => api.get("/auth/me/").then((r) => r.data);
export const actualizarMe = (datos) => api.patch("/auth/me/", datos).then((r) => r.data);
export const cambiarPassword = (datos) => api.post("/auth/cambiar-password/", datos).then((r) => r.data);
export const aceptarTerminos = (tipo, version, datos = {}) =>
  api.post("/auth/aceptar-terminos/", { tipo, version, ...datos }).then((r) => r.data);
export const aceptarCompromisoCalidad = () =>
  api.post("/auth/compromiso-calidad/", { acepta: true }).then((r) => r.data);
