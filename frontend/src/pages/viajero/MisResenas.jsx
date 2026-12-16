import { useEffect, useState } from "react";
import { Link } from "react-router";
import Alerta from "../../components/comunes/Alerta";
import Cargando from "../../components/comunes/Cargando";
import MensajeVacio from "../../components/comunes/MensajeVacio";
import Estrellas from "../../components/viajero/Estrellas";
import { misEvaluaciones, misReservas } from "../../services/reservasService";
import { formatoFecha, formatoRango, mensajeError } from "../../utils/formato";
import Icono from "../../components/comunes/Icono";

const ESTADO = {
  PENDIENTE: { texto: "En revisión por BioTour", clase: "bt-estado-pendiente", icono: "hourglass-split" },
  PUBLICADA: { texto: "Publicada", clase: "bt-estado-aceptada", icono: "check-circle" },
  RECHAZADA: { texto: "No publicada", clase: "bt-estado-rechazada", icono: "x-circle" },
};

/** Mis reseñas: experiencias por evaluar y reseñas ya escritas. */
export default function MisResenas() {
  const [porEvaluar, setPorEvaluar] = useState(null);
  const [resenas, setResenas] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([misReservas({ estado: "FINALIZADA" }), misEvaluaciones()])
      .then(([fin, evs]) => { setPorEvaluar(fin.results.filter((r) => r.puede_evaluar)); setResenas(evs); })
      .catch((e) => setError(mensajeError(e)));
  }, []);

  if (error) return <main className="container py-4"><Alerta>{error}</Alerta></main>;
  if (!resenas) return <main className="container py-4"><Cargando /></main>;

  return (
    <main id="contenido" className="container py-4">
      <h1>Mis reseñas</h1>
      <p>Tus reseñas ayudan a otros viajeros y a los emprendedores a mejorar. BioTour revisa cada una antes de publicarla.</p>

      <section aria-labelledby="t-pendientes" className="mb-5">
        <h2 id="t-pendientes" className="h4">Por evaluar</h2>
        {!porEvaluar.length ? (
          <p className="text-body-secondary">No tienes experiencias por evaluar. Puedes evaluar hasta 30 días después de terminada tu estadía.</p>
        ) : (
          <ul className="list-group">
            {porEvaluar.map((r) => (
              <li key={r.id} className="list-group-item d-flex justify-content-between flex-wrap gap-2 align-items-center">
                <span><strong>{r.emprendimiento.nombre}</strong> · {r.modalidad.nombre}<br />
                  <span className="small">{formatoRango(r.fecha_inicio, r.fecha_fin)}</span></span>
                <Link to={`/mis-reservas/${r.id}/evaluar`} className="btn btn-accion">Evaluar experiencia</Link>
              </li>
            ))}
          </ul>
        )}
      </section>

      <section aria-labelledby="t-escritas">
        <h2 id="t-escritas" className="h4">Reseñas escritas</h2>
        {!resenas.length ? (
          <MensajeVacio titulo="Aún no has escrito reseñas">Cuando termines un viaje podrás contarnos cómo te fue.</MensajeVacio>
        ) : resenas.map((e) => {
          const est = ESTADO[e.estado_moderacion] || { texto: e.estado_texto, clase: "" };
          return (
            <article key={e.id} className="card mb-3" aria-labelledby={`r-${e.id}`}>
              <div className="card-body">
                <div className="d-flex justify-content-between flex-wrap gap-2">
                  <h3 id={`r-${e.id}`} className="h6 mb-1">{e.emprendimiento} <span className="text-body-secondary small">· {e.reserva}</span></h3>
                  <span className="small">{formatoFecha(e.creada_en)}</span>
                </div>
                <Estrellas valor={e.calificacion_general} />
                {e.comentario && <p className="mt-2 mb-2">“{e.comentario}”</p>}
                <span className={`bt-badge ${est.clase}`}><Icono nombre={est.icono} className="me-1" />{est.texto}</span>
                {e.estado_moderacion === "RECHAZADA" && e.motivo_moderacion && <p className="small mt-2 mb-0">Motivo: {e.motivo_moderacion}</p>}
              </div>
            </article>
          );
        })}
      </section>
    </main>
  );
}
