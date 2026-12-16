import { Link } from "react-router";
import Icono from "../comunes/Icono";

export default function BotonesReserva({ s, abrir }) {
  return (
    <>
      {s.estado === "PENDIENTE" && (
        <>
          <button type="button" className="btn btn-primary" onClick={() => abrir("aprobar", s)}><Icono nombre="check-lg" className="me-1" />Aprobar</button>
          <button type="button" className="btn btn-outline-danger" onClick={() => abrir("rechazar", s)}>Rechazar</button>
        </>
      )}
      {s.estado === "ACEPTADA" && !s.pago_recibido && (
        <button type="button" className="btn btn-outline-primary" onClick={() => abrir("pago", s)}>Marcar pago recibido</button>
      )}
      {s.estado === "ACEPTADA" && s.pago_recibido && <span className="small text-success"><Icono nombre="check-circle" className="me-1" />Pago recibido</span>}
      {s.puede_cancelar && (
        <button type="button" className="btn btn-link text-danger btn-sm" onClick={() => abrir("cancelar", s)}>Cancelar reserva</button>
      )}
      {(s.estado === "ACEPTADA" || s.estado === "FINALIZADA") && (
        <Link to={`/emprendedor/solicitudes/${s.id}/voucher`} className="btn btn-outline-primary">
          <Icono nombre="ticket-perforated" className="me-1" />Ver voucher
        </Link>
      )}
      {s.estado_reembolso === "PENDIENTE" && (
        <button type="button" className="btn btn-accion" onClick={() => abrir("reembolso", s)}>Confirmar devolución</button>
      )}
    </>
  );
}
