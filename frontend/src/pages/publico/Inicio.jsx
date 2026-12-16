import { Navigate } from "react-router";
import Cargando from "../../components/comunes/Cargando";
import useAuth from "../../hooks/useAuth";
import { rutaInicial } from "../../utils/rutas";

/**
 * Raíz del sitio. La portada pública y el menú principal los desarrolla el otro equipo;
 * aquí solo se entra al flujo: sin sesión → login; con sesión → inicio de su rol.
 */
export default function Inicio() {
  const { usuario, cargando } = useAuth();
  if (cargando) return <main className="container py-5"><Cargando /></main>;
  return <Navigate to={usuario ? rutaInicial(usuario) : "/login"} replace />;
}
