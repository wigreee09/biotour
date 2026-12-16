import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { MemoryRouter } from "react-router";
import MiPlan from "../pages/emprendedor/MiPlan";
import * as srv from "../services/emprendedorService";

jest.mock("../services/emprendedorService", () => ({
  suscripcion: jest.fn(), planes: jest.fn(), solicitarCambioPlan: jest.fn(),
  cancelarCambioPlan: jest.fn(), noRenovar: jest.fn(), renovar: jest.fn(),
}));

const plan = (id, nombre, precio, actual = false) => ({
  id, numero: id, nombre, descripcion: "", precio_mensual: precio, a_convenir: precio === null,
  es_actual: actual, beneficios: [{ titulo: `Beneficio ${id}`, detalle: "" }],
});
const PLANES = [plan(1, "Presencia Digital", 24990, true), plan(2, "Impulso BioTour", 119990), plan(3, "BioTour a tu Medida", null)];
const SUS = { plan: PLANES[0], precio_acordado: 24990, estado: "ACTIVA", estado_nombre: "Activa", fecha_activacion: "2030-01-01",
  proximo_vencimiento: "2030-02-01", renovacion_automatica: true, pagos: [] };

beforeEach(() => {
  jest.clearAllMocks();
  srv.suscripcion.mockResolvedValue(SUS);
  srv.planes.mockResolvedValue({ planes: PLANES, solicitud_pendiente: null, whatsapp: null });
});

test("muestra los 3 planes y solicita el cambio al Plan 2", async () => {
  render(<MemoryRouter initialEntries={["/emprendedor/plan?tab=cambiar"]}><MiPlan /></MemoryRouter>);
  expect(await screen.findByRole("tab", { name: "Cambiar plan", selected: true })).toBeInTheDocument();
  expect(screen.getAllByRole("article")).toHaveLength(3);
  expect(screen.getByText("Tu plan actual")).toBeInTheDocument();
  expect(screen.getByText("A convenir")).toBeInTheDocument();

  srv.solicitarCambioPlan.mockResolvedValue({ mensaje: "Solicitud enviada." });
  fireEvent.click(screen.getByRole("button", { name: "Cambiarme a este plan" }));
  const dialogo = screen.getByRole("dialog", { name: /Impulso BioTour/ });
  expect(within(dialogo).getByText(/\$119\.990 mensual/)).toBeInTheDocument();
  fireEvent.click(within(dialogo).getByRole("button", { name: "Solicitar cambio" }));
  await waitFor(() => expect(srv.solicitarCambioPlan).toHaveBeenCalledWith(2, ""));
  expect(await screen.findByText("Solicitud enviada.")).toBeInTheDocument();
});

test("plan a medida usa 'Conversemos' y la pestaña actual muestra la suscripción", async () => {
  render(<MemoryRouter initialEntries={["/emprendedor/plan"]}><MiPlan /></MemoryRouter>);
  expect(await screen.findByText("Detalle de tu suscripción")).toBeInTheDocument();
  fireEvent.click(screen.getByRole("tab", { name: "Cambiar plan" }));
  fireEvent.click(await screen.findByRole("button", { name: "Conversemos" }));
  expect(screen.getByRole("dialog", { name: "Conversemos tu plan a medida" })).toBeInTheDocument();
});
