import { render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router";
import Header from "../components/comunes/Header";
import RutaProtegida from "../components/comunes/RutaProtegida";
import { AuthContext } from "../context/authContexto";
import Inicio from "../pages/publico/Inicio";

jest.mock("../components/comunes/Campana", () => () => null);

function montar(usuario, ruta) {
  return render(
    <AuthContext.Provider value={{ usuario, cargando: false, cerrarSesion: jest.fn() }}>
      <MemoryRouter initialEntries={[ruta]}>
        <Header />
        <Routes>
          <Route path="/" element={<Inicio />} />
          <Route element={<RutaProtegida roles={["VIAJERO"]} />}>
            <Route path="/explorar" element={<p>Explorar</p>} />
          </Route>
          <Route path="/emprendedor" element={<p>Panel emprendedor</p>} />
          <Route path="/login" element={<p>Pantalla de login</p>} />
        </Routes>
      </MemoryRouter>
    </AuthContext.Provider>,
  );
}

test("sin sesión: la raíz lleva al login y el menú solo ofrece iniciar sesión", () => {
  montar(null, "/");
  expect(screen.getByText("Pantalla de login")).toBeInTheDocument();
  const enlaces = screen.getAllByRole("link").map((a) => a.textContent.trim());
  expect(enlaces).toContain("Iniciar sesión");
  expect(enlaces).not.toContain("Crear cuenta");
  expect(screen.queryByText("Explorar destinos")).not.toBeInTheDocument();
});

test("sin sesión: Explorar exige iniciar sesión", () => {
  montar(null, "/explorar");
  expect(screen.getByText("Pantalla de login")).toBeInTheDocument();
});

test("con sesión: la raíz lleva al inicio del rol", () => {
  montar({ nombre: "Rosa F", rol: "EMPRENDEDOR" }, "/");
  expect(screen.getByText("Panel emprendedor")).toBeInTheDocument();
  expect(screen.queryByText("Explorar destinos")).not.toBeInTheDocument();
});

test("viajero: la barra muestra Explorar, Mis reservas, Mis reseñas y Mi perfil", () => {
  montar({ nombre: "Alex Valdés", rol: "VIAJERO" }, "/explorar");
  for (const texto of ["Explorar", "Mis reservas", "Mis reseñas", "Mi perfil"]) {
    expect(screen.getByRole("link", { name: texto })).toBeInTheDocument();
  }
  expect(screen.queryByRole("link", { name: "Espacio Emprendedor" })).not.toBeInTheDocument();
});
