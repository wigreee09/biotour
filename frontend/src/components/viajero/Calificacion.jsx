import { CLASE_RANGO } from "../../utils/estados";
import { formatoPromedio } from "../../utils/formato";
import Icono from "../comunes/Icono";

/** "(estrella) 4,7 · Excelente · 3 evaluaciones" o "Nuevo en BioTour" (sección 7.15 J). */
export default function Calificacion({ calificacion, compacta = false }) {
  if (!calificacion || !calificacion.cantidad) {
    return (
      <span className="bt-nuevo" title="Sin evaluaciones todavía">
        <Icono nombre="stars" className="me-1" />Nuevo en BioTour
        {!compacta && <span className="d-block small text-body-secondary">Sin evaluaciones todavía</span>}
      </span>
    );
  }
  const { promedio, rango, cantidad } = calificacion;
  return (
    <span className="bt-calificacion" aria-label={`${formatoPromedio(promedio)} de 5 estrellas, ${rango}, ${cantidad} evaluaciones`}>
      <i className="bi bi-star-fill bt-estrella" aria-hidden="true" />{" "}
      <strong>{formatoPromedio(promedio)}</strong> ·{" "}
      <span className={`bt-rango ${CLASE_RANGO[rango] || ""}`}>{rango}</span> ·{" "}
      {cantidad} {cantidad === 1 ? "evaluación" : "evaluaciones"}
    </span>
  );
}
