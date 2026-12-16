import { formatoCLP } from "../../utils/formato";

/** Casillas de servicios adicionales compatibles con la modalidad elegida. */
export default function SelectorAdicionales({ adicionales, seleccion, onChange }) {
  if (!adicionales.length) return <p className="small text-body-secondary">Esta modalidad no tiene servicios adicionales.</p>;
  const cambiar = (id, cantidad) => onChange({ ...seleccion, [id]: cantidad });
  return (
    <fieldset>
      <legend className="form-label">Servicios adicionales (opcionales)</legend>
      {adicionales.map((a) => {
        const marcado = (seleccion[a.id] || 0) > 0;
        return (
          <div key={a.id} className="d-flex align-items-center gap-2 mb-2 flex-wrap">
            <div className="form-check flex-grow-1">
              <input className="form-check-input" type="checkbox" id={`adic-${a.id}`} checked={marcado}
                onChange={(e) => cambiar(a.id, e.target.checked ? 1 : 0)} />
              <label className="form-check-label" htmlFor={`adic-${a.id}`}>
                {a.nombre} <span className="text-body-secondary small">· {formatoCLP(a.precio)} {a.tipo_cobro_nombre}</span>
              </label>
            </div>
            {marcado && a.tipo_cobro === "POR_UNIDAD" && (
              <label className="d-flex align-items-center gap-1 small">
                Cantidad
                <input type="number" className="form-control form-control-sm" style={{ width: 70 }} min="1"
                  max={a.cantidad_maxima || 99} value={seleccion[a.id]}
                  onChange={(e) => cambiar(a.id, Math.max(1, Number(e.target.value) || 1))} />
              </label>
            )}
          </div>
        );
      })}
    </fieldset>
  );
}
