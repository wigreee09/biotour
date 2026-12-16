import { formatoCLP } from "../../utils/formato";

/** Desglose calculado por el backend (el frontend nunca define el total). */
export default function ResumenTotal({ modalidad, cotizacion, personas }) {
  if (!cotizacion) return null;
  const unidad = modalidad.tipo_precio.includes("NOCHE") ? `${cotizacion.noches} ${cotizacion.noches === 1 ? "noche" : "noches"}` : "";
  return (
    <div className="bt-resumen" aria-live="polite">
      <dl className="mb-0">
        <div className="d-flex justify-content-between">
          <dt className="fw-normal">
            {modalidad.nombre} <span className="small text-body-secondary">({formatoCLP(modalidad.precio)} {modalidad.tipo_precio_nombre}
            {modalidad.tipo_precio.includes("PERSONA") ? ` × ${personas} pers.` : ""}{unidad ? ` × ${unidad}` : ""})</span>
          </dt>
          <dd className="mb-1">{formatoCLP(cotizacion.subtotal_modalidad)}</dd>
        </div>
        {cotizacion.adicionales.map((a) => (
          <div key={a.id} className="d-flex justify-content-between">
            <dt className="fw-normal">{a.nombre}{a.cantidad > 1 ? ` × ${a.cantidad}` : ""}</dt>
            <dd className="mb-1">{formatoCLP(a.subtotal)}</dd>
          </div>
        ))}
        <div className="d-flex justify-content-between border-top pt-2 mt-1">
          <dt>Total (impuestos incluidos)</dt>
          <dd className="mb-0 bt-total">{formatoCLP(cotizacion.total_estimado)}</dd>
        </div>
      </dl>
    </div>
  );
}
