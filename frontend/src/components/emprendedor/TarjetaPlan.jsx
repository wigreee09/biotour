import { formatoCLP } from "../../utils/formato";
import Icono from "../comunes/Icono";

const ESTILO = { 1: "plan-presencia", 2: "plan-impulso", 3: "plan-medida" };

/** Tarjeta de un plan BioTour (los 3 planes de la sección 1.2). */
export default function TarjetaPlan({ plan, pendiente = false, onElegir }) {
  const titulo = `plan-${plan.id}`;
  let boton;
  if (plan.es_actual) {
    boton = <span className="bt-plan-boton actual"><Icono nombre="check-circle" className="me-1" />Tu plan actual</span>;
  } else if (pendiente) {
    boton = <span className="bt-plan-boton actual"><Icono nombre="hourglass-split" className="me-1" />Solicitud en revisión</span>;
  } else {
    boton = (
      <button type="button" className="bt-plan-boton" onClick={() => onElegir(plan)} aria-describedby={titulo}>
        {plan.a_convenir ? "Conversemos" : "Cambiarme a este plan"}
      </button>
    );
  }
  return (
    <article className={`bt-plan ${ESTILO[plan.numero] || "plan-presencia"} ${plan.es_actual ? "es-actual" : ""}`} aria-labelledby={titulo}>
      <header className="bt-plan-cabecera">
        <span className="bt-plan-numero">Plan {plan.numero}</span>
        <h3 id={titulo} className="bt-plan-nombre">{plan.nombre}</h3>
        <p className="mb-0">{plan.descripcion}</p>
      </header>
      <ul className="bt-plan-beneficios">
        {plan.beneficios.map((b) => (
          <li key={b.titulo}><strong>{b.titulo}</strong>{b.detalle && <span className="d-block small">{b.detalle}</span>}</li>
        ))}
      </ul>
      <footer className="bt-plan-pie">
        <p className="bt-plan-precio">
          {plan.a_convenir ? "A convenir" : formatoCLP(plan.precio_mensual)}
          <span className="d-block small">{plan.a_convenir ? "Armemos tu plan ideal" : "mensual"}</span>
        </p>
        {boton}
      </footer>
    </article>
  );
}
