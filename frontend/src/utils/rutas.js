/** Carpeta donde Django publica los archivos de frontend/public. */
export const RECURSOS = "/static/app";

/** Ruta a la que va cada rol después de iniciar sesión (sección 3.3). El viajero parte en su perfil. */
export function rutaInicial(usuario) {
  if (!usuario) return "/login";
  if (usuario.rol === "EMPRENDEDOR") {
    const pendiente =
      usuario.debe_cambiar_password || usuario.requiere_aceptar_terminos || usuario.requiere_compromiso_calidad;
    return pendiente ? "/bienvenida-prestador" : "/emprendedor";
  }
  if (usuario.rol === "ADMIN") return "/administracion";
  if (usuario.requiere_aceptar_terminos) return "/aceptar-terminos";
  return "/perfil";
}

/** Solo rutas internas ("/algo"), nunca "//otro-sitio" ni URLs completas. */
export function rutaSegura(ruta) {
  return typeof ruta === "string" && ruta.startsWith("/") && !ruta.startsWith("//") ? ruta : null;
}

/** Destino tras ingresar: el viajero ve su perfil y, si venía a reservar, puede continuar. */
export function destinoTrasIngresar(usuario, desde) {
  const continuar = usuario?.rol === "VIAJERO" ? rutaSegura(desde) : null;
  return { to: rutaInicial(usuario), state: continuar ? { continuar } : undefined };
}
