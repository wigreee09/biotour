import { Link } from "react-router";
import { formatoCLP } from "../../utils/formato";
import Calificacion from "./Calificacion";

export default function TarjetaEmprendimiento({ emprendimiento: e }) {
  return (
    <article className="card bt-tarjeta h-100">
      <Link to={`/emprendimientos/${e.id}`} className="text-decoration-none text-reset d-flex flex-column h-100">
        {e.portada ? (
          <img src={e.portada.url} alt={e.portada.texto_alternativo} className="card-img-top bt-tarjeta-img" loading="lazy" />
        ) : (
          <div className="card-img-top bt-tarjeta-img bt-sin-foto" aria-hidden="true" />
        )}
        <div className="card-body d-flex flex-column">
          <span className="bt-chip mb-2">{e.categoria_nombre}</span>
          <h2 className="h5 card-title mb-1">{e.nombre}</h2>
          <p className="small text-body-secondary mb-2">
            {e.comuna_nombre}{e.sector ? ` · ${e.sector}` : ""}
          </p>
          <div className="mb-2"><Calificacion calificacion={e.calificacion} compacta /></div>
          <p className="mt-auto mb-0">
            Desde <strong className="bt-precio">{formatoCLP(e.precio_desde)}</strong>{" "}
            <span className="small text-body-secondary">{e.tipo_precio_desde}</span>
          </p>
        </div>
      </Link>
    </article>
  );
}
