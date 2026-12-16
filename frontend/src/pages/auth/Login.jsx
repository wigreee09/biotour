import { useEffect } from "react";
import { Navigate, useLocation, useSearchParams } from "react-router";
import PantallaIngreso from "../../components/comunes/PantallaIngreso";
import useAuth from "../../hooks/useAuth";
import { rutaInicial, rutaSegura } from "../../utils/rutas";

/** El inicio de sesión es uno solo, el del Portal: aquí solo se envía allá y se vuelve a lo que se quería ver. */
export default function Login() {
  const { usuario, cargando } = useAuth();
  const [params] = useSearchParams();
  const desde = rutaSegura(useLocation().state?.desde) || rutaSegura(params.get("siguiente"));
  const ingreso = `/cuenta/ingresar/?next=${encodeURIComponent(`/app${desde || "/"}`)}`;

  useEffect(() => {
    if (!cargando && !usuario) window.location.replace(ingreso);
  }, [cargando, usuario, ingreso]);

  if (usuario) return <Navigate to={desde || rutaInicial(usuario)} replace />;
  return <PantallaIngreso />;
}
