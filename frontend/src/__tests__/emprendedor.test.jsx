import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router";
import BarraTutoriales from "../components/emprendedor/tutoriales/BarraTutoriales";
import Calendario from "../pages/emprendedor/Calendario";
import Solicitudes from "../pages/emprendedor/Solicitudes";
import Voucher from "../pages/emprendedor/Voucher";
import * as srv from "../services/emprendedorService";

jest.mock("../services/emprendedorService", () => ({
  calendarioMes: jest.fn(),
  bloquear: jest.fn(),
  habilitar: jest.fn(),
  solicitudes: jest.fn(),
  solicitud: jest.fn(),
  aceptar: jest.fn(),
  reembolsoRealizado: jest.fn(),
  rechazar: jest.fn(),
}));

const EMP = { id: 7, nombre: "Cabañas", modalidades: [{ id: 21, nombre: "Cabaña 2p", activo: true }] };
jest.mock("../hooks/usePanel", () => () => ({ emp: EMP, recargar: jest.fn() }));

const dia = (n, extra = {}) => ({ fecha: `2030-03-${String(n).padStart(2, "0")}`, estado: "LIBRE", origen: null, reserva: null, pendientes: 0, pasado: false, ...extra });

const SOLICITUD = {
  id: 5, codigo: "BT-2030-001", viajero: { nombre: "Alex Valdés", correo: null },
  emprendimiento: { id: 7, nombre: "Cabañas", tipo: "ALOJAMIENTO" }, modalidad: { id: 21, nombre: "Cabaña 2p" },
  fecha_inicio: "2030-03-10", fecha_fin: "2030-03-12", cantidad_personas: 2, total_estimado: 125000,
  estado: "PENDIENTE", estado_texto: "Pendiente de respuesta", atrasada: true, horas_sin_respuesta: 50,
  estado_reembolso: "NO_APLICA", pago_recibido: false, puede_cancelar: false, porcentaje_devolucion: null,
  precio_unitario: 62500, tipo_precio: "por noche", subtotal_modalidad: 125000, adicionales: [],
  politica_cancelacion: "Moderada",
};

beforeEach(() => jest.clearAllMocks());

test("calendario: días reservados son enlaces y bloquear exige seleccionar días libres (CP-08)", async () => {
  srv.calendarioMes.mockResolvedValue({ dias: [dia(1), dia(2, { estado: "BLOQUEADA", origen: "MANUAL" }),
    dia(3, { estado: "RESERVADA", reserva: { id: 9, codigo: "BT-2030-009", viajero: "Alex V." } }), dia(4, { pendientes: 2 })] });
  srv.bloquear.mockResolvedValue({ bloqueados: 1, solicitudes_afectadas: ["BT-2030-004"] });
  render(<MemoryRouter><Calendario /></MemoryRouter>);

  const reservado = await screen.findByRole("gridcell", { name: /3 de marzo: Reservado \(BT-2030-009/ });
  expect(reservado.tagName).toBe("A");
  const bloquear = screen.getByRole("button", { name: "Bloquear días" });
  expect(bloquear).toBeDisabled();

  fireEvent.click(screen.getByRole("gridcell", { name: /4 de marzo: Disponible, 2 solicitud/ }));
  expect(bloquear).toBeEnabled();
  expect(screen.getByRole("button", { name: "Habilitar días" })).toBeDisabled();
  fireEvent.click(bloquear);
  await waitFor(() => expect(srv.bloquear).toHaveBeenCalledWith(21, ["2030-03-04"]));
  expect(await screen.findByText(/BT-2030-004 tiene\(n\) solicitudes pendientes/)).toBeInTheDocument();
});

test("bandeja: alerta de 48 h y rechazo exige motivo", async () => {
  srv.solicitudes.mockResolvedValue([SOLICITUD]);
  srv.rechazar.mockResolvedValue({ ...SOLICITUD, estado: "RECHAZADA" });
  render(<MemoryRouter><Solicitudes /></MemoryRouter>);

  expect(await screen.findByText(/50 h sin respuesta/)).toBeInTheDocument();
  fireEvent.click(screen.getByRole("button", { name: "Rechazar" }));
  const dialogo = screen.getByRole("dialog");
  fireEvent.click(screen.getAllByRole("button", { name: "Rechazar" }).at(-1));
  expect(await screen.findByText(/Escribe el motivo/)).toBeInTheDocument();
  expect(srv.rechazar).not.toHaveBeenCalled();

  fireEvent.click(screen.getByRole("button", { name: "Cierre por mantención o fuerza mayor." }));
  fireEvent.click(screen.getAllByRole("button", { name: "Rechazar" }).at(-1));
  await waitFor(() => expect(srv.rechazar).toHaveBeenCalledWith(5, "Cierre por mantención o fuerza mayor."));
  expect(dialogo).not.toBeInTheDocument();
  expect(await screen.findByText(/Solicitud BT-2030-001 rechazada/)).toBeInTheDocument();
});

test("pendientes: el botón dice Aprobar y abre la confirmación", async () => {
  srv.solicitudes.mockResolvedValue([SOLICITUD]);
  render(<MemoryRouter><Solicitudes /></MemoryRouter>);
  fireEvent.click(await screen.findByRole("button", { name: "Aprobar" }));
  expect(screen.getByRole("dialog", { name: "¿Aprobar esta solicitud?" })).toBeInTheDocument();
  expect(screen.queryByRole("button", { name: /Aceptar/ })).not.toBeInTheDocument();
});

test("solicitudes de cancelación: muestran el monto a devolver y se confirman", async () => {
  const cancelada = { ...SOLICITUD, estado: "CANCELADA_VIAJERO", estado_texto: "Cancelada por el viajero", atrasada: false,
    estado_reembolso: "PENDIENTE", porcentaje_devolucion: 50, monto_devolucion: 62500, motivo_cancelacion: "Se enfermó un niño.",
    cancelada_en: "2030-03-01T10:00:00-03:00", pago_recibido: true };
  srv.solicitudes.mockResolvedValue([cancelada]);
  srv.reembolsoRealizado.mockResolvedValue({ ...cancelada, estado_reembolso: "REALIZADO" });
  render(<MemoryRouter initialEntries={["/?vista=cancelaciones"]}><Solicitudes /></MemoryRouter>);

  expect(await screen.findByText("$62.500")).toBeInTheDocument();
  expect(srv.solicitudes).toHaveBeenCalledWith({ vista: "reembolsos", emprendimiento_id: 7 });
  expect(screen.getByText("El viajero solicitó cancelar")).toBeInTheDocument();
  expect(screen.getByText(/Se enfermó un niño/)).toBeInTheDocument();
  fireEvent.click(screen.getByRole("button", { name: "Confirmar devolución" }));
  fireEvent.click(screen.getByRole("button", { name: "Sí, confirmar devolución" }));
  await waitFor(() => expect(srv.reembolsoRealizado).toHaveBeenCalledWith(5));
});

function montarVoucher(reserva) {
  srv.solicitud.mockResolvedValue(reserva);
  return render(
    <MemoryRouter initialEntries={["/emprendedor/solicitudes/5/voucher"]}>
      <Routes><Route path="/emprendedor/solicitudes/:id/voucher" element={<Voucher />} /></Routes>
    </MemoryRouter>,
  );
}

test("voucher: se muestra para reservas aprobadas", async () => {
  montarVoucher({ ...SOLICITUD, estado: "ACEPTADA", estado_texto: "Aprobada", viajero: { nombre: "Alex Valdés", correo: "alex@x.cl" } });
  expect(await screen.findByRole("heading", { name: "BT-2030-001" })).toBeInTheDocument();
  expect(screen.getByText("alex@x.cl")).toBeInTheDocument();
  expect(screen.getByRole("button", { name: /Imprimir o guardar PDF/ })).toBeInTheDocument();
});

test("voucher: no existe para solicitudes sin aprobar", async () => {
  montarVoucher(SOLICITUD);
  expect(await screen.findByText(/solo para reservas aprobadas/)).toBeInTheDocument();
  expect(screen.queryByRole("button", { name: /Imprimir/ })).not.toBeInTheDocument();
});

test("tutoriales: se abren desde la barra y avanzan paso a paso", () => {
  render(<BarraTutoriales />);
  fireEvent.click(screen.getByRole("button", { name: "Ver el voucher de una reserva" }));
  const dialogo = screen.getByRole("dialog", { name: "Ver el voucher de una reserva" });
  expect(dialogo).toHaveTextContent("paso 1 de 4");
  fireEvent.click(screen.getByRole("button", { name: "Siguiente" }));
  expect(dialogo).toHaveTextContent("paso 2 de 4");
  expect(screen.getByRole("button", { name: "Anterior" })).toBeEnabled();
  fireEvent.click(screen.getByRole("button", { name: "Cerrar tutorial" }));
  expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
});
