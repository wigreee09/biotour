import { formatoFecha } from "../../utils/formato";
import Estrellas from "./Estrellas";

export default function ListaResenas({ resenas }) {
  if (!resenas.length) return null;
  return (
    <ul className="list-unstyled">
      {resenas.map((r) => (
        <li key={r.id} className="bt-resena py-3 border-bottom">
          <div className="d-flex justify-content-between flex-wrap gap-2">
            <strong>{r.viajero}</strong>
            <span className="small text-body-secondary">{r.modalidad} · {formatoFecha(r.fecha)}</span>
          </div>
          <Estrellas valor={r.calificacion_general} />
          {/* Texto plano: React escapa el contenido (sin dangerouslySetInnerHTML). */}
          {r.comentario && <p className="mb-1 mt-1">{r.comentario}</p>}
          {r.respuesta && (
            <div className="bt-respuesta small mt-2">
              <strong>Respuesta del emprendedor:</strong> {r.respuesta}
            </div>
          )}
        </li>
      ))}
    </ul>
  );
}
