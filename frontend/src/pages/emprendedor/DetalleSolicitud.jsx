import { useCallback, useEffect, useState } from "react";
import { Link, useParams } from "react-router";
import Alerta from "../../components/comunes/Alerta";
import Cargando from "../../components/comunes/Cargando";
import EstadoBadge from "../../components/comunes/EstadoBadge";
import BotonesReserva from "../../components/emprendedor/BotonesReserva";
import useAccionesReserva from "../../components/emprendedor/useAccionesReserva";
import { solicitud } from "../../services/emprendedorService";
import { formatoCLP, formatoFecha, formatoRango, mensajeError } from "../../utils/formato";
import Icono from "../../components/comunes/Icono";

export default function DetalleSolicitud() {
  const { id } = useParams();
  const [s, setS] = useState(null);
  const [error, setError] = useState("");
  const cargar = useCallback(() => solicitud(id).then(setS).catch((e) => setError(mensajeError(e))), [id]);
  useEffect(() => { cargar(); }, [cargar]);
  const { abrir, modal, mensaje } = useAccionesReserva(cargar);

  if (error) return <Alerta>{error}</Alerta>;
  if (!s) return <Cargando />;

  return (
    <>
      <Link to="/emprendedor/solicitudes"><Icono nombre="arrow-left" className="me-1" />Solicitudes</Link>
      <div aria-live="polite"><Alerta tipo="success" className="mt-2">{mensaje}</Alerta></div>
      <div className="d-flex justify-content-between flex-wrap gap-2 mt-2">
        <div>
          <p className="small text-body-secondary mb-0">Reserva {s.codigo} · recibida el {formatoFecha(s.creada_en)}</p>
          <h1 className="mb-1">{s.viajero.nombre}</h1>
          <p>{s.modalidad.nombre} · {formatoRango(s.fecha_inicio, s.fecha_fin)} · {s.cantidad_personas} personas</p>
        </div>
        <div><EstadoBadge estado={s.estado} texto={s.estado_texto} /></div>
      </div>
      <div className="row g-4">
        <div className="col-lg-7">
          <section className="card mb-3" aria-labelledby="t-valor">
            <div className="card-body">
              <h2 id="t-valor" className="h5">Detalle del valor</h2>
              <dl className="row mb-0">
                <dt className="col-8 fw-normal">{s.modalidad.nombre} ({formatoCLP(s.precio_unitario)} {s.tipo_precio})</dt>
                <dd className="col-4 text-end">{formatoCLP(s.subtotal_modalidad)}</dd>
                {s.adicionales.map((a) => (
                  <div className="row m-0 p-0" key={a.nombre}>
                    <dt className="col-8 fw-normal ps-0">{a.nombre}{a.cantidad > 1 ? ` × ${a.cantidad}` : ""}</dt>
                    <dd className="col-4 text-end pe-0">{formatoCLP(a.subtotal)}</dd>
                  </div>
                ))}
                <dt className="col-8 border-top pt-2">Total</dt>
                <dd className="col-4 text-end border-top pt-2 bt-total">{formatoCLP(s.total_estimado)}</dd>
              </dl>
            </div>
          </section>
          {s.mensaje_viajero && (
            <section className="card mb-3"><div className="card-body">
              <h2 className="h5">Mensaje del viajero</h2>
              <p className="mb-0">“{s.mensaje_viajero}”</p>
            </div></section>
          )}
          {s.motivo_rechazo && <Alerta tipo="secondary">Motivo del rechazo: {s.motivo_rechazo}</Alerta>}
          {s.motivo_cancelacion && <Alerta tipo="secondary">Motivo de la cancelación: {s.motivo_cancelacion}</Alerta>}
        </div>
        <div className="col-lg-5">
          <div className="card"><div className="card-body d-grid gap-2">
            <p className="mb-1"><strong>Contacto:</strong> {s.viajero.correo || "se mostrará al aprobar la solicitud"}</p>
            <p className="mb-1 small">Política aplicada: {s.politica_cancelacion}</p>
            {s.estado_reembolso !== "NO_APLICA" && (
              <p className="mb-1 small">
                Devolución por cancelación: {s.estado_reembolso_texto} · {s.porcentaje_devolucion} %
                {s.monto_devolucion != null && <> ({formatoCLP(s.monto_devolucion)})</>}
              </p>
            )}
            <BotonesReserva s={s} abrir={abrir} />
          </div></div>
        </div>
      </div>
      {modal}
    </>
  );
}
