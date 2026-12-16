import { useCallback, useEffect, useState } from "react";
import { NavLink, Outlet, useLocation } from "react-router";
import Alerta from "../../components/comunes/Alerta";
import Cargando from "../../components/comunes/Cargando";
import MensajeVacio from "../../components/comunes/MensajeVacio";
import BarraTutoriales from "../../components/emprendedor/tutoriales/BarraTutoriales";
import { misEmprendimientos } from "../../services/emprendedorService";
import { mensajeError } from "../../utils/formato";
import Icono from "../../components/comunes/Icono";

const MENU = [
  { a: "/emprendedor", texto: "Resumen", icono: "house", fin: true },
  { a: "/emprendedor/solicitudes", texto: "Solicitudes y reservas", icono: "inbox" },
  { a: "/emprendedor/calendario", texto: "Calendario", icono: "calendar3" },
  { a: "/emprendedor/emprendimiento", texto: "Mi emprendimiento", icono: "tree" },
  { a: "/emprendedor/modalidades", texto: "Modalidades y adicionales", icono: "grid" },
  { a: "/emprendedor/evaluaciones", texto: "Evaluaciones", icono: "star" },
  { a: "/emprendedor/google-calendar", texto: "Google Calendar", icono: "link-45deg" },
  { a: "/emprendedor/plan", texto: "Mi plan", icono: "file-earmark-text" },
];

const CLAVE_SELECCION = "bt-emprendimiento";

export default function LayoutEmprendedor() {
  const [lista, setLista] = useState(null);
  const [error, setError] = useState("");
  const { pathname } = useLocation();
  const [seleccion, setSeleccion] = useState(() => Number(localStorage.getItem(CLAVE_SELECCION)) || null);

  const recargar = useCallback(() => misEmprendimientos()
    .then(setLista)
    .catch((e) => setError(mensajeError(e))), []);

  useEffect(() => { recargar(); }, [recargar]);

  function seleccionar(id) {
    localStorage.setItem(CLAVE_SELECCION, id);
    setSeleccion(id);
  }

  if (error) return <main className="container py-4"><Alerta>{error}</Alerta></main>;
  if (!lista) return <main className="container py-4"><Cargando /></main>;

  const emp = lista.find((e) => e.id === seleccion) || lista[0];

  return (
    <div className="container-fluid bt-panel">
      <div className="row">
        <nav className="col-md-3 col-lg-2 bt-panel-menu py-3" aria-label="Espacio Emprendedor">
          <p className="h6 text-uppercase small px-2 mb-2">Espacio Emprendedor</p>
          {lista.length > 1 && (
            <div className="px-2 mb-3">
              <label htmlFor="sel-emp" className="form-label small mb-1">Emprendimiento</label>
              <select id="sel-emp" className="form-select form-select-sm" value={emp.id}
                onChange={(e) => seleccionar(Number(e.target.value))}>
                {lista.map((e) => <option key={e.id} value={e.id}>{e.nombre}</option>)}
              </select>
            </div>
          )}
          <ul className="nav flex-md-column flex-row flex-nowrap overflow-auto">
            {MENU.map((m) => (
              <li className="nav-item" key={m.a}>
                <NavLink to={m.a} end={m.fin} className={({ isActive }) => `nav-link ${isActive ? "activo" : ""}`}>
                  <Icono nombre={m.icono} className="me-2" />{m.texto}
                </NavLink>
              </li>
            ))}
          </ul>
        </nav>
        <main id="contenido" className="col-md-9 col-lg-10 py-4 px-md-4">
          {emp ? (
            <div key={pathname} className="bt-entrar">
              <Outlet context={{ emp, emprendimientos: lista, recargar, seleccionar }} />
            </div>
          ) : (
            <MensajeVacio titulo="Aún no tienes un emprendimiento registrado">
              BioTour crea tu ficha cuando aprueba tu postulación. Escríbenos si ya fuiste aprobado.
            </MensajeVacio>
          )}
        </main>
      </div>
      <div className="row"><div className="col-12 p-0"><BarraTutoriales /></div></div>
    </div>
  );
}
