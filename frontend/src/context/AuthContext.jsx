import { useCallback, useEffect, useMemo, useState } from "react";
import { registrarSesionExpirada } from "../services/api";
import * as authService from "../services/authService";
import { tokens } from "../services/tokens";
import { AuthContext } from "./authContexto";

export function AuthProvider({ children }) {
  const [usuario, setUsuario] = useState(null);
  const [cargando, setCargando] = useState(true);

  const cerrarSesion = useCallback(async () => {
    const refresh = tokens.getRefresh();
    try {
      if (refresh && tokens.getAccess()) await authService.logout(refresh);
    } catch {
      /* la sesión se cierra igual en el navegador */
    }
    tokens.limpiar();
    window.location.assign("/"); // la portada; la sesión del Portal también quedó cerrada
  }, []);

  // Al abrir la app: la sesión es la del Portal. Sin sesión, RutaProtegida lleva a iniciarla allá.
  useEffect(() => {
    registrarSesionExpirada(() => window.location.reload());
    tokens.limpiar();
    authService.desdeSesion()
      .then((datos) => {
        tokens.setAccess(datos.access);
        tokens.setRefresh(datos.refresh);
        setUsuario(datos.usuario);
      })
      .catch(() => {})
      .finally(() => setCargando(false));
  }, []);

  const valor = useMemo(
    () => ({
      usuario,
      cargando,
      setUsuario,
      cerrarSesion,
    }),
    [usuario, cargando, cerrarSesion],
  );

  return <AuthContext.Provider value={valor}>{children}</AuthContext.Provider>;
}
