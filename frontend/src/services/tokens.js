// Access token en memoria; refresh en localStorage (decisión D-10).
const CLAVE_REFRESH = "biotour_refresh";
let access = null;

export const tokens = {
  getAccess: () => access,
  setAccess: (valor) => {
    access = valor;
  },
  getRefresh: () => localStorage.getItem(CLAVE_REFRESH),
  setRefresh: (valor) => (valor ? localStorage.setItem(CLAVE_REFRESH, valor) : localStorage.removeItem(CLAVE_REFRESH)),
  limpiar: () => {
    access = null;
    localStorage.removeItem(CLAVE_REFRESH);
  },
};
