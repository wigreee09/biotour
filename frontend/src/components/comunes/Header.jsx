import { useState } from "react";
import { NavLink } from "react-router";
import useAuth from "../../hooks/useAuth";
import Campana from "./Campana";
import Icono from "./Icono";

const claseLink = ({ isActive }) => `nav-link px-2 ${isActive ? "activo" : ""}`;

export default function Header() {
  const { usuario, cerrarSesion } = useAuth();
  const [abierto, setAbierto] = useState(false);
  const cerrarMenu = () => setAbierto(false);

  async function salir() {
    cerrarMenu();
    await cerrarSesion();
  }

  return (
    <header className="bt-header">
      <nav className="container-fluid px-3 px-lg-4 navbar navbar-expand-xl py-2" aria-label="Principal">
        <a href="/" className="navbar-brand d-flex align-items-center">
          <img src="/static/img/marca/logo-horizontal-blanco.png" alt="BioTour · Discover, Travel, Experience" width="161" height="42" />
        </a>
        <button className="navbar-toggler bt-toggler" type="button" aria-controls="menu-principal"
          aria-expanded={abierto} aria-label="Abrir menú" onClick={() => setAbierto(!abierto)}>
          <span className="navbar-toggler-icon" />
        </button>
        <div id="menu-principal" className={`collapse navbar-collapse ${abierto ? "show" : ""}`}>
          {/* Un solo menú para todo BioTour: si se cambia aquí, cambiar también templates/base.html */}
          <ul className="navbar-nav me-auto">
            <li className="nav-item"><a href="/" className="nav-link px-2">Inicio</a></li>
            <li className="nav-item"><a href="/emprendimientos/" className="nav-link px-2">Buscador</a></li>
            <li className="nav-item"><a href="/emprendimientos/descubrir/" className="nav-link px-2">Quiero descubrir</a></li>
            {usuario?.rol === "VIAJERO" && (
              <>
                <li className="nav-item"><NavLink to="/explorar" className={claseLink} onClick={cerrarMenu}>Explorar</NavLink></li>
                <li className="nav-item"><NavLink to="/mis-reservas" className={claseLink} onClick={cerrarMenu}>Mis reservas</NavLink></li>
                <li className="nav-item"><NavLink to="/mis-resenas" className={claseLink} onClick={cerrarMenu}>Mis reseñas</NavLink></li>
                <li className="nav-item"><NavLink to="/perfil" className={claseLink} onClick={cerrarMenu}>Mi perfil</NavLink></li>
              </>
            )}
            {usuario?.rol === "EMPRENDEDOR" && (
              <>
                <li className="nav-item"><NavLink to="/emprendedor" className={claseLink} onClick={cerrarMenu}>Espacio Emprendedor</NavLink></li>
                <li className="nav-item"><a href="/membresias/mi-membresia/" className="nav-link px-2">Mi membresía</a></li>
              </>
            )}
            {usuario?.rol === "ADMIN" && (
              <li className="nav-item"><a href="/panel/" className="nav-link px-2">Panel BioTour</a></li>
            )}
          </ul>
          <ul className="navbar-nav align-items-xl-center gap-xl-2">
            {usuario ? (
              <>
                <li className="nav-item"><Campana /></li>
                <li className="nav-item">
                  <NavLink to={usuario.rol === "VIAJERO" ? "/perfil" : "/cuenta"} end className={claseLink} onClick={cerrarMenu}>
                    <Icono nombre="person-circle" className="me-1" />{usuario.nombre.split(" ")[0]}
                  </NavLink>
                </li>
                <li className="nav-item">
                  <button type="button" className="btn btn-sm btn-outline-light" onClick={salir}>Salir</button>
                </li>
              </>
            ) : (
              <li className="nav-item"><NavLink to="/login" className={claseLink} onClick={cerrarMenu}>Iniciar sesión</NavLink></li>
            )}
          </ul>
        </div>
      </nav>
    </header>
  );
}
