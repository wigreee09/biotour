import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router";
import Alerta from "../../components/comunes/Alerta";
import Cargando from "../../components/comunes/Cargando";
import EstadoBadge from "../../components/comunes/EstadoBadge";
import MensajeVacio from "../../components/comunes/MensajeVacio";
import { misReservas } from "../../services/reservasService";
import { formatoCLP, formatoRango, mensajeError } from "../../utils/formato";
import Icono from "../../components/comunes/Icono";

const FILTROS = [
  ["", "Todas"], ["PENDIENTE", "Pendientes"], ["ACEPTADA", "Aprobadas"], ["FINALIZADA", "Finalizadas"],
  ["RECHAZADA", "Rechazadas"], ["CANCELADA_VIAJERO", "Canceladas"],
];

export default function MisReservas() {
  const [params, setParams] = useSearchParams();
  const estado = FILTROS.some(([v]) => v === params.get("estado")) ? params.get("estado") : "";
  const setEstado = (v) => setParams(v ? { estado: v } : {});
  const [datos, setDatos] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    setDatos(null);
    misReservas(estado ? { estado } : {}).then(setDatos).catch((err) => setError(mensajeError(err)));
  }, [estado]);

  return (
    <main className="container py-4">
      <h1>Gestionar reservas</h1>
      <div className="d-flex gap-2 flex-wrap my-3" role="group" aria-label="Filtrar por estado">
        {FILTROS.map(([v, t]) => (
          <button key={v} type="button" className={`btn btn-sm ${estado === v ? "btn-primary" : "btn-outline-primary"}`}
            aria-pressed={estado === v} onClick={() => setEstado(v)}>{t}</button>
        ))}
      </div>
      <Alerta>{error}</Alerta>
      {!datos && !error && <Cargando />}
      {datos?.count === 0 && (
        <MensajeVacio titulo="No tienes reservas aquí">
          <Link to="/explorar" className="btn btn-accion mt-2">Explorar destinos</Link>
        </MensajeVacio>
      )}
      <ul className="list-unstyled">
        {datos?.results.map((r) => (
          <li key={r.id} className="card mb-3 bt-reserva">
            <div className="row g-0">
              <div className="col-4 col-md-2">
                {r.emprendimiento.portada && <img src={r.emprendimiento.portada.url} alt="" className="img-fluid h-100 object-fit-cover rounded-start" />}
              </div>
              <div className="col-8 col-md-10">
                <div className="card-body d-flex flex-column flex-md-row gap-2 justify-content-between">
                  <div>
                    <p className="small text-body-secondary mb-1">{r.codigo}</p>
                    <h2 className="h5 mb-1">{r.emprendimiento.nombre}</h2>
                    <p className="mb-1">{r.modalidad.nombre} · {formatoRango(r.fecha_inicio, r.fecha_fin)} · {r.cantidad_personas} pers.</p>
                    <p className="mb-1"><strong>{formatoCLP(r.total_estimado)}</strong></p>
                    <EstadoBadge estado={r.estado_visible} texto={r.estado_texto} />
                    {r.estado === "RECHAZADA" && r.motivo_rechazo && <p className="small mt-1 mb-0">Motivo: {r.motivo_rechazo}</p>}
                  </div>
                  <div className="d-flex flex-md-column gap-2 align-items-start align-items-md-end flex-wrap">
                    <Link to={`/mis-reservas/${r.id}`} className="btn btn-outline-primary btn-sm">Ver detalle</Link>
                    {r.puede_evaluar && <Link to={`/mis-reservas/${r.id}/evaluar`} className="btn btn-accion btn-sm">Evaluar experiencia</Link>}
                    {r.evaluada && <span className="small"><Icono nombre="check-circle" className="me-1" />Evaluada</span>}
                  </div>
                </div>
              </div>
            </div>
          </li>
        ))}
      </ul>
    </main>
  );
}
