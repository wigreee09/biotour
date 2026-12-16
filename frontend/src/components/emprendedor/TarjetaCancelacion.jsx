import { Link } from "react-router";
import Icono from "../comunes/Icono";
import { formatoCLP, formatoFecha, formatoRango } from "../../utils/formato";

/** Solicitud de cancelación: quién canceló, por qué y cuánto corresponde devolver. */
export default function TarjetaCancelacion({ s, abrir }) {
  const porViajero = s.estado === "CANCELADA_VIAJERO";
  return (
    <article className="card mb-3 bt-solicitud bt-cancelacion" aria-labelledby={`can-${s.id}`}>
      <div className="card-body">
        <div className="d-flex flex-wrap gap-3 justify-content-between">
          <div>
            <p className="small text-body-secondary mb-1">
              {s.codigo}{s.cancelada_en && <> · cancelada el {formatoFecha(s.cancelada_en)}</>}
            </p>
            <h3 id={`can-${s.id}`} className="h5 mb-1">
              <Link to={`/emprendedor/solicitudes/${s.id}`}>{s.viajero.nombre}</Link>
            </h3>
            <p className="mb-2">{s.modalidad.nombre} · {formatoRango(s.fecha_inicio, s.fecha_fin)} · {s.cantidad_personas} pers.</p>
            <span className="bt-badge bt-estado-pendiente">
              <Icono nombre={porViajero ? "person" : "shop"} className="me-1" />
              {porViajero ? "El viajero solicitó cancelar" : "Cancelaste tú esta reserva"}
            </span>
          </div>
          <div className="bt-devolucion text-md-end">
            <p className="small text-body-secondary mb-0">A devolver ({s.porcentaje_devolucion} %)</p>
            <p className="bt-total mb-1">{s.monto_devolucion != null ? formatoCLP(s.monto_devolucion) : "—"}</p>
            <p className="small text-body-secondary mb-2">de {formatoCLP(s.total_estimado)} · política {s.politica_cancelacion}</p>
            <button type="button" className="btn btn-accion" onClick={() => abrir("reembolso", s)}>
              <Icono nombre="check2-circle" className="me-1" />Confirmar devolución
            </button>
          </div>
        </div>
        {s.motivo_cancelacion && (
          <p className="bt-respuesta small mb-0 mt-3"><strong>Motivo:</strong> {s.motivo_cancelacion}</p>
        )}
        {!s.pago_recibido && (
          <p className="small text-body-secondary mb-0 mt-2">
            <Icono nombre="info-circle" className="me-1" />No marcaste el pago como recibido: si el viajero no alcanzó a
            transferir, no hay nada que devolver y puedes confirmar igual.
          </p>
        )}
      </div>
    </article>
  );
}
