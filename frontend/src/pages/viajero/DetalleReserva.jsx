import { useCallback, useEffect, useState } from "react";
import { Link, useLocation, useParams } from "react-router";
import Alerta from "../../components/comunes/Alerta";
import Cargando from "../../components/comunes/Cargando";
import EstadoBadge from "../../components/comunes/EstadoBadge";
import ModalConfirmacion from "../../components/comunes/ModalConfirmacion";
import PoliticaCancelacion from "../../components/viajero/PoliticaCancelacion";
import { cancelarReserva, detalleReserva, simularCancelacion } from "../../services/reservasService";
import { formatoCLP, formatoFecha, formatoRango, mensajeError } from "../../utils/formato";
import Icono from "../../components/comunes/Icono";

export default function DetalleReserva() {
  const { id } = useParams();
  const recienCreada = useLocation().state?.recienCreada;
  const [r, setR] = useState(null);
  const [error, setError] = useState(null);
  const [simulacion, setSimulacion] = useState(null);
  const [motivo, setMotivo] = useState("");
  const [cancelando, setCancelando] = useState(false);
  const [aviso, setAviso] = useState(recienCreada ? "¡Solicitud enviada! Te avisaremos cuando el emprendedor responda." : null);

  const cargar = useCallback(() => detalleReserva(id).then(setR).catch((err) => setError(mensajeError(err))), [id]);
  useEffect(() => {
    cargar();
  }, [cargar]);

  async function abrirCancelacion() {
    try {
      setSimulacion(await simularCancelacion(id));
    } catch (err) {
      setError(mensajeError(err));
    }
  }
  async function confirmarCancelacion() {
    setCancelando(true);
    try {
      setR(await cancelarReserva(id, motivo));
      setAviso("La reserva fue cancelada.");
      setSimulacion(null);
    } catch (err) {
      setError(mensajeError(err));
      setSimulacion(null);
    } finally {
      setCancelando(false);
    }
  }

  if (!r) return error ? <main className="container py-5"><Alerta>{error}</Alerta></main> : <Cargando />;
  const p = r.datos_privados;
  return (
    <main className="container py-4" style={{ maxWidth: 960 }}>
      <nav className="small mb-2"><Link to="/mis-reservas"><Icono nombre="arrow-left" className="me-1" />Mis reservas</Link></nav>
      <Alerta tipo="success">{aviso}</Alerta>
      <Alerta>{error}</Alerta>
      <div className="d-flex justify-content-between align-items-start flex-wrap gap-2">
        <div>
          <p className="small text-body-secondary mb-1">Reserva {r.codigo}</p>
          <h1 className="mb-1">{r.emprendimiento.nombre}</h1>
          <p>{r.modalidad.nombre} · {formatoRango(r.fecha_inicio, r.fecha_fin)} · {r.cantidad_personas} personas</p>
        </div>
        <EstadoBadge estado={r.estado_visible} texto={r.estado_texto} />
      </div>

      {r.estado === "RECHAZADA" && <Alerta tipo="warning">Motivo del rechazo: {r.motivo_rechazo || "No informado."}</Alerta>}
      {r.estado.startsWith("CANCELADA") && (
        <Alerta tipo="secondary">
          Cancelada el {formatoFecha(r.cancelada_en)}.{r.motivo_cancelacion ? ` Motivo: ${r.motivo_cancelacion}.` : ""}
          {r.porcentaje_devolucion != null && ` Devolución correspondiente: ${r.porcentaje_devolucion} %.`}
          {r.estado_reembolso !== "NO_APLICA" && ` Estado del reembolso: ${r.estado_reembolso_texto}.`}
        </Alerta>
      )}

      <div className="row g-4">
        <div className="col-md-7">
          {p ? (
            <section className="card card-body mb-3 bt-datos-revelados">
              <h2 className="h4">Datos para tu viaje</h2>
              <h3 className="h6 mt-2 mb-1">Dirección</h3>
              <p className="mb-1">{p.direccion_exacta}</p>
              {p.latitud && p.longitud && (
                <p><a href={`https://www.google.com/maps?q=${p.latitud},${p.longitud}`} target="_blank" rel="noreferrer">Ver en el mapa</a></p>
              )}
              {p.indicaciones_acceso && <><h3 className="h6 mb-1">Cómo llegar</h3><p>{p.indicaciones_acceso}</p></>}
              <h3 className="h6 mb-1">Contacto del emprendedor</h3>
              <p>{p.contacto.nombre} · <a href={`tel:${p.contacto.telefono}`}>{p.contacto.telefono}</a> · <a href={`mailto:${p.contacto.correo}`}>{p.contacto.correo}</a></p>
              {p.datos_bancarios && (
                <>
                  <h3 className="h6 mb-1">Datos para la transferencia</h3>
                  <dl className="row small mb-2">
                    <dt className="col-5">Banco</dt><dd className="col-7">{p.datos_bancarios.banco}</dd>
                    <dt className="col-5">Tipo de cuenta</dt><dd className="col-7">{p.datos_bancarios.tipo_cuenta}</dd>
                    <dt className="col-5">Número</dt><dd className="col-7">{p.datos_bancarios.numero_cuenta}</dd>
                    <dt className="col-5">Titular</dt><dd className="col-7">{p.datos_bancarios.titular}</dd>
                    <dt className="col-5">RUT</dt><dd className="col-7">{p.datos_bancarios.rut_titular}</dd>
                  </dl>
                  <div className="alert bt-aviso small mb-0"><Icono nombre="exclamation-triangle" className="me-1" />Verifica los datos antes de transferir y guarda tu comprobante. BioTour no recibe pagos.</div>
                </>
              )}
            </section>
          ) : r.estado === "PENDIENTE" && (
            <div className="alert bt-aviso">La ubicación exacta y los datos de contacto se mostrarán cuando el emprendedor apruebe tu solicitud.</div>
          )}

          <section className="card card-body mb-3">
            <h2 className="h5">Detalle del valor</h2>
            <dl className="mb-0">
              <div className="d-flex justify-content-between"><dt className="fw-normal">{r.modalidad.nombre} ({formatoCLP(r.precio_unitario)} {r.tipo_precio})</dt><dd className="mb-1">{formatoCLP(r.subtotal_modalidad)}</dd></div>
              {r.adicionales.map((a) => (
                <div key={a.nombre} className="d-flex justify-content-between"><dt className="fw-normal">{a.nombre}{a.cantidad > 1 ? ` × ${a.cantidad}` : ""}</dt><dd className="mb-1">{formatoCLP(a.subtotal)}</dd></div>
              ))}
              <div className="d-flex justify-content-between border-top pt-2"><dt>Total (impuestos incluidos)</dt><dd className="mb-0 bt-total">{formatoCLP(r.total_estimado)}</dd></div>
            </dl>
          </section>
          {r.mensaje_viajero && <p className="small"><strong>Tu mensaje:</strong> {r.mensaje_viajero}</p>}
        </div>
        <div className="col-md-5">
          <section className="card card-body mb-3">
            <PoliticaCancelacion politica={r.politica} compacta />
            <p className="small text-body-secondary mb-0 mt-2">Esta es la política vigente cuando solicitaste: no cambia aunque el emprendedor la modifique después.</p>
          </section>
          <div className="d-grid gap-2">
            {r.puede_evaluar && <Link to={`/mis-reservas/${r.id}/evaluar`} className="btn btn-accion">Evaluar experiencia</Link>}
            {r.puede_cancelar && <button type="button" className="btn btn-outline-danger" onClick={abrirCancelacion}>Cancelar reserva</button>}
          </div>
        </div>
      </div>

      <ModalConfirmacion abierto={!!simulacion} titulo="¿Cancelar esta reserva?" peligro textoConfirmar="Sí, cancelar"
        onCancelar={() => setSimulacion(null)} onConfirmar={confirmarCancelacion} ocupado={cancelando}>
        <p>{simulacion?.mensaje}</p>
        {simulacion?.porcentaje_devolucion > 0 && <p className="small">El reembolso lo realiza el emprendedor por transferencia directa.</p>}
        <label htmlFor="motivo" className="form-label">Motivo (opcional)</label>
        <textarea id="motivo" className="form-control" rows={2} value={motivo} onChange={(e) => setMotivo(e.target.value)} />
      </ModalConfirmacion>
    </main>
  );
}
