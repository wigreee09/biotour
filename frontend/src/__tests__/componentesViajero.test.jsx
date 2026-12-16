import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router";
import RutaProtegida from "../components/comunes/RutaProtegida";
import Calificacion from "../components/viajero/Calificacion";
import PoliticaCancelacion from "../components/viajero/PoliticaCancelacion";
import ResumenTotal from "../components/viajero/ResumenTotal";
import SelectorEstrellas from "../components/viajero/SelectorEstrellas";
import { AuthContext } from "../context/authContexto";

test("muestra 'Nuevo en BioTour' sin evaluaciones (CP-31)", () => {
  render(<Calificacion calificacion={{ promedio: null, cantidad: 0, rango: "Nuevo en BioTour" }} />);
  expect(screen.getByText(/Nuevo en BioTour/)).toBeInTheDocument();
});

test("muestra promedio con un decimal, rango y cantidad", () => {
  render(<Calificacion calificacion={{ promedio: 4.7, cantidad: 3, rango: "Excelente" }} />);
  expect(screen.getByLabelText("4,7 de 5 estrellas, Excelente, 3 evaluaciones")).toBeInTheDocument();
});

test("selector de estrellas se usa con teclado/clic y muestra la etiqueta", () => {
  const onChange = jest.fn();
  const { rerender } = render(<SelectorEstrellas nombre="g" etiqueta="General" valor={null} onChange={onChange} />);
  fireEvent.click(screen.getByLabelText(/4 de 5 estrellas/));
  expect(onChange).toHaveBeenCalledWith(4);
  rerender(<SelectorEstrellas nombre="g" etiqueta="General" valor={4} onChange={onChange} />);
  expect(screen.getByText("Muy bueno")).toBeInTheDocument();
});

test("resumen muestra el total calculado por el backend (CP-10)", () => {
  const modalidad = { nombre: "Sitio", precio: 12000, tipo_precio: "POR_PERSONA_NOCHE", tipo_precio_nombre: "por persona / noche" };
  const cotizacion = {
    noches: 2, subtotal_modalidad: 48000, total_estimado: 83000,
    adicionales: [{ id: 1, nombre: "Tinaja", cantidad: 1, subtotal: 15000 }, { id: 2, nombre: "Desayuno", cantidad: 1, subtotal: 20000 }],
  };
  render(<ResumenTotal modalidad={modalidad} cotizacion={cotizacion} personas={2} />);
  expect(screen.getByText("$83.000")).toBeInTheDocument();
  expect(screen.getByText("Total (impuestos incluidos)")).toBeInTheDocument();
});

test("política de cancelación muestra sus tramos", () => {
  render(<PoliticaCancelacion politica={{ codigo: "MODERADA", nombre: "Moderada", resumen: "x",
    tramos: [{ texto: "5 días o más", porcentaje: 100 }, { texto: "Entre 5 días y 24 h", porcentaje: 50 }] }} />);
  expect(screen.getByText("50 % de devolución")).toBeInTheDocument();
});

function conSesion(usuario, ruta) {
  return render(
    <AuthContext.Provider value={{ usuario, cargando: false }}>
      <MemoryRouter initialEntries={[ruta]}>
        <Routes>
          <Route element={<RutaProtegida roles={["EMPRENDEDOR"]} />}>
            <Route path="/emprendedor" element={<p>Panel</p>} />
          </Route>
          <Route path="/403" element={<p>Acceso denegado</p>} />
          <Route path="/login" element={<p>Ingresar</p>} />
        </Routes>
      </MemoryRouter>
    </AuthContext.Provider>,
  );
}

test("un viajero no entra a rutas del emprendedor (CP-02)", () => {
  conSesion({ rol: "VIAJERO" }, "/emprendedor");
  expect(screen.getByText("Acceso denegado")).toBeInTheDocument();
});

test("sin sesión redirige al login", () => {
  conSesion(null, "/emprendedor");
  expect(screen.getByText("Ingresar")).toBeInTheDocument();
});
