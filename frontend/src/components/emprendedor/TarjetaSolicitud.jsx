import { Link } from "react-router";
import EstadoBadge from "../comunes/EstadoBadge";
import { formatoCLP, formatoRango } from "../../utils/formato";
import Icono from "../comunes/Icono";

export default function TarjetaSolicitud({ s, children }) {
  return (
    <article className={`card mb-3 bt-solicitud ${s.atrasada ? "atrasada" : ""}`} aria-labelledby={`sol-${s.id}`}>
      <div className="card-body d-flex flex-wrap gap-3 justify-content-between">
        <div>
          <p className="small text-body-secondary mb-1">{s.codigo}</p>
          <h3 id={`sol-${s.id}`} className="h5 mb-1">
            <Link to={`/emprendedor/solicitudes/${s.id}`}>{s.viajero.nombre}</Link>
          </h3>
          <p className="mb-1">{s.modalidad.nombre} · {formatoRango(s.fecha_inicio, s.fecha_fin)} · {s.cantidad_personas} pers.</p>
          <p className="mb-1 fw-semibold">{formatoCLP(s.total_estimado)}</p>
          <EstadoBadge estado={s.estado} texto={s.estado_texto} />
          {s.atrasada && (
            <span className="bt-badge bt-estado-rechazada ms-2">
              <Icono nombre="exclamation-triangle" className="me-1" />{s.horas_sin_respuesta} h sin respuesta
            </span>
          )}
          {s.estado_reembolso === "PENDIENTE" && (
            <span className="bt-badge bt-estado-pendiente ms-2">Cancelación por resolver: devolver {s.porcentaje_devolucion} %</span>
          )}
        </div>
        <div className="d-flex flex-column gap-2 align-items-stretch justify-content-center">{children}</div>
      </div>
    </article>
  );
}
