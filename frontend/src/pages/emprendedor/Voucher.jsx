import { useEffect, useState } from "react";
import { Link, useParams } from "react-router";
import logo from "../../assets/imagenes/logo-biotour.jpg";
import Alerta from "../../components/comunes/Alerta";
import Cargando from "../../components/comunes/Cargando";
import EstadoBadge from "../../components/comunes/EstadoBadge";
import Icono from "../../components/comunes/Icono";
import { solicitud } from "../../services/emprendedorService";
import { formatoCLP, formatoFecha, mensajeError } from "../../utils/formato";

const ESTADOS_CON_VOUCHER = ["ACEPTADA", "FINALIZADA"];

/** Voucher de una reserva aprobada: para revisar, imprimir o guardar como PDF. */
export default function Voucher() {
  const { id } = useParams();
  const [s, setS] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => { solicitud(id).then(setS).catch((e) => setError(mensajeError(e))); }, [id]);

  if (error) return <Alerta>{error}</Alerta>;
  if (!s) return <Cargando />;

  const volver = (
    <Link to={`/emprendedor/solicitudes/${s.id}`} className="bt-no-imprimir">
      <Icono nombre="arrow-left" className="me-1" />Volver a la reserva
    </Link>
  );

  if (!ESTADOS_CON_VOUCHER.includes(s.estado)) {
    return (
      <>
        {volver}
        <Alerta tipo="secondary" className="mt-3">El voucher está disponible solo para reservas aprobadas.</Alerta>
      </>
    );
  }

  return (
    <>
      <div className="d-flex justify-content-between align-items-center flex-wrap gap-2 mb-3 bt-no-imprimir">
        {volver}
        <button type="button" className="btn btn-primary" onClick={() => window.print()}>
          <Icono nombre="printer" className="me-1" />Imprimir o guardar PDF
        </button>
      </div>

      <article className="bt-voucher" aria-labelledby="t-voucher">
        <header className="bt-voucher-cabecera">
          <img src={logo} alt="BioTour" className="bt-voucher-logo" />
          <div className="text-end">
            <p className="small mb-0 text-uppercase">Voucher de reserva</p>
            <h1 id="t-voucher" className="bt-voucher-codigo">{s.codigo}</h1>
          </div>
        </header>

        <div className="bt-voucher-cuerpo">
          <div className="d-flex justify-content-between flex-wrap gap-2 mb-3">
            <div>
              <p className="small text-body-secondary mb-0">Emprendimiento</p>
              <p className="h5 mb-0">{s.emprendimiento.nombre}</p>
              <p className="mb-0">{s.modalidad.nombre}</p>
            </div>
            <div><EstadoBadge estado={s.estado} texto={s.estado_texto} /></div>
          </div>

          <div className="bt-voucher-fechas">
            <div>
              <p className="small text-body-secondary mb-0">Llegada / inicio</p>
              <p className="fw-semibold mb-0">{formatoFecha(s.fecha_inicio)}</p>
            </div>
            <Icono nombre="arrow-right" className="text-body-secondary" />
            <div>
              <p className="small text-body-secondary mb-0">Salida / término</p>
              <p className="fw-semibold mb-0">{formatoFecha(s.fecha_fin)}</p>
            </div>
            <div className="ms-auto text-end">
              <p className="small text-body-secondary mb-0">Personas</p>
              <p className="fw-semibold mb-0">{s.cantidad_personas}</p>
            </div>
          </div>

          <div className="row g-3 mt-1">
            <div className="col-sm-6">
              <p className="small text-body-secondary mb-0">Viajero</p>
              <p className="mb-0 fw-semibold">{s.viajero.nombre}</p>
              {s.viajero.correo && <p className="mb-0 small">{s.viajero.correo}</p>}
            </div>
            <div className="col-sm-6">
              <p className="small text-body-secondary mb-0">Pago</p>
              <p className="mb-0">{s.pago_recibido ? "Transferencia recibida" : "Por transferencia directa (pendiente)"}</p>
            </div>
          </div>

          <table className="table table-sm mt-3 mb-0 bt-voucher-tabla">
            <caption className="visually-hidden">Detalle del valor</caption>
            <tbody>
              <tr>
                <th scope="row" className="fw-normal">{s.modalidad.nombre} ({formatoCLP(s.precio_unitario)} {s.tipo_precio})</th>
                <td className="text-end">{formatoCLP(s.subtotal_modalidad)}</td>
              </tr>
              {s.adicionales.map((a) => (
                <tr key={a.nombre}>
                  <th scope="row" className="fw-normal">{a.nombre}{a.cantidad > 1 ? ` × ${a.cantidad}` : ""}</th>
                  <td className="text-end">{formatoCLP(a.subtotal)}</td>
                </tr>
              ))}
              <tr className="bt-voucher-total">
                <th scope="row">Total</th>
                <td className="text-end">{formatoCLP(s.total_estimado)}</td>
              </tr>
            </tbody>
          </table>
        </div>

        <footer className="bt-voucher-pie">
          <p className="mb-1">Política de cancelación: {s.politica_cancelacion}</p>
          <p className="mb-0">Emitido por BioTour · Turismo sustentable en la Región del Biobío. BioTour no recibe pagos:
            el pago se coordina directamente con el emprendedor.</p>
        </footer>
      </article>
    </>
  );
}
