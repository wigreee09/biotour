import { useState } from "react";
import ModalConfirmacion from "../comunes/ModalConfirmacion";
import * as srv from "../../services/emprendedorService";
import { formatoCLP, formatoRango, mensajeError } from "../../utils/formato";

const MOTIVOS_RECHAZO = [
  "Las fechas ya no están disponibles.",
  "No podemos recibir esa cantidad de personas.",
  "Cierre por mantención o fuerza mayor.",
];

/**
 * Modales de aprobar / rechazar / cancelar / pago / reembolso.
 * Devuelve {abrir(tipo, reserva), modal, mensaje, error}.
 */
export default function useAccionesReserva(alTerminar) {
  const [accion, setAccion] = useState(null);
  const [motivo, setMotivo] = useState("");
  const [ocupado, setOcupado] = useState(false);
  const [error, setError] = useState("");
  const [mensaje, setMensaje] = useState("");

  function abrir(tipo, reserva) {
    setAccion({ tipo, reserva });
    setMotivo("");
    setError("");
  }

  async function confirmar() {
    const { tipo, reserva } = accion;
    const necesitaMotivo = tipo === "rechazar" || tipo === "cancelar";
    if (necesitaMotivo && !motivo.trim()) {
      setError("Escribe el motivo: el viajero lo verá.");
      return;
    }
    setOcupado(true);
    try {
      let r;
      if (tipo === "aprobar") r = await srv.aceptar(reserva.id);
      if (tipo === "rechazar") r = await srv.rechazar(reserva.id, motivo);
      if (tipo === "cancelar") r = await srv.cancelarReserva(reserva.id, motivo);
      if (tipo === "pago") r = await srv.pagoRecibido(reserva.id);
      if (tipo === "reembolso") r = await srv.reembolsoRealizado(reserva.id);
      const textos = {
        aprobar: `Reserva ${reserva.codigo} aprobada. El viajero ya puede ver tus datos de contacto y transferencia.`
          + (r.rechazadas_automaticamente ? ` Se rechazaron automáticamente ${r.rechazadas_automaticamente} solicitud(es) que se cruzaban.` : ""),
        rechazar: `Solicitud ${reserva.codigo} rechazada.`,
        cancelar: `Reserva ${reserva.codigo} cancelada. Debes devolver el 100 % de lo pagado.`,
        pago: `Pago de ${reserva.codigo} registrado.`,
        reembolso: `Devolución de ${reserva.codigo} confirmada. La solicitud de cancelación quedó resuelta.`,
      };
      setMensaje(textos[tipo]);
      setAccion(null);
      alTerminar?.(r);
    } catch (e) {
      setError(mensajeError(e));
    } finally {
      setOcupado(false);
    }
  }

  let modal = null;
  if (accion) {
    const { tipo, reserva } = accion;
    const resumen = (
      <p className="mb-2"><strong>{reserva.codigo}</strong> · {reserva.viajero.nombre} · {reserva.modalidad.nombre} ·{" "}
        {formatoRango(reserva.fecha_inicio, reserva.fecha_fin)}</p>
    );
    const config = {
      aprobar: { titulo: "¿Aprobar esta solicitud?", boton: "Aprobar solicitud", cuerpo: (
        <>{resumen}<p className="small mb-0">Esos días quedarán reservados y se rechazarán automáticamente las otras
          solicitudes pendientes que se crucen. El viajero verá tu dirección, contacto y datos bancarios.</p></>) },
      rechazar: { titulo: "Rechazar solicitud", boton: "Rechazar", peligro: true, cuerpo: (
        <>{resumen}
          <fieldset className="mb-2">
            <legend className="form-label">Motivo (el viajero lo verá)</legend>
            {MOTIVOS_RECHAZO.map((m) => (
              <button key={m} type="button" className="btn btn-sm btn-outline-secondary me-1 mb-1" onClick={() => setMotivo(m)}>{m}</button>
            ))}
          </fieldset>
          <label htmlFor="motivo-accion" className="visually-hidden">Motivo</label>
          <textarea id="motivo-accion" className="form-control" rows={3} maxLength={500} value={motivo}
            onChange={(e) => setMotivo(e.target.value)} aria-invalid={!!error} />
        </>) },
      cancelar: { titulo: "Cancelar reserva aprobada", boton: "Cancelar reserva", peligro: true, cuerpo: (
        <>{resumen}
          <div className="alert alert-warning small">Al cancelar tú, el viajero tiene derecho al <strong>100 % de devolución</strong>{" "}
            y BioTour será notificado. Las cancelaciones frecuentes afectan tu permanencia.</div>
          <label htmlFor="motivo-accion" className="form-label">Motivo</label>
          <textarea id="motivo-accion" className="form-control" rows={3} maxLength={500} value={motivo}
            onChange={(e) => setMotivo(e.target.value)} aria-invalid={!!error} />
        </>) },
      pago: { titulo: "¿Recibiste la transferencia?", boton: "Sí, la recibí", cuerpo: (
        <>{resumen}<p className="small mb-0">Es solo un registro para ti: BioTour no recibe ni valida pagos.</p></>) },
      reembolso: { titulo: "¿Ya devolviste el dinero al viajero?", boton: "Sí, confirmar devolución", cuerpo: (
        <>{resumen}<p className="small mb-0">Según la política, corresponde devolver el {reserva.porcentaje_devolucion} % de lo
          pagado{reserva.monto_devolucion != null ? ` (${formatoCLP(reserva.monto_devolucion)} sobre el total de la reserva)` : ""} por
          transferencia. Confírmalo solo cuando la transferencia esté hecha.</p></>) },
    }[tipo];
    modal = (
      <ModalConfirmacion abierto titulo={config.titulo} textoConfirmar={config.boton} peligro={config.peligro}
        ocupado={ocupado} onConfirmar={confirmar} onCancelar={() => setAccion(null)}>
        {config.cuerpo}
        {error && <div className="alert alert-danger mt-2 mb-0" role="alert">{error}</div>}
      </ModalConfirmacion>
    );
  }

  return { abrir, modal, mensaje, setMensaje };
}
