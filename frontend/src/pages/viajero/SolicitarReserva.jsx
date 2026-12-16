import { useEffect, useState } from "react";
import { Link, useNavigate, useParams, useSearchParams } from "react-router";
import Alerta from "../../components/comunes/Alerta";
import Cargando from "../../components/comunes/Cargando";
import PoliticaCancelacion from "../../components/viajero/PoliticaCancelacion";
import ResumenTotal from "../../components/viajero/ResumenTotal";
import { obtenerEmprendimiento } from "../../services/catalogoService";
import { cotizar, crearSolicitud } from "../../services/reservasService";
import { formatoRango, mensajeError } from "../../utils/formato";
import Icono from "../../components/comunes/Icono";

const PASOS = ["Explora", "Tu cuenta", "Revisa y solicita", "Recibe una respuesta"];

function leerAdicionales(texto) {
  return Object.fromEntries((texto || "").split(",").filter(Boolean).map((p) => p.split(":").map(Number)));
}

/** "Un paso más cerca de tu viaje" (sección 10.2). */
export default function SolicitarReserva() {
  const { modalidadId } = useParams();
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const [emp, setEmp] = useState(null);
  const [cot, setCot] = useState(null);
  const [error, setError] = useState(null);
  const [mensaje, setMensaje] = useState("");
  const [checks, setChecks] = useState({ precio: false, politica: false, confirmacion: false });
  const [enviando, setEnviando] = useState(false);

  const fechaInicio = params.get("fecha_inicio");
  const fechaFin = params.get("fecha_fin");
  const personas = Number(params.get("personas"));
  const adicionales = leerAdicionales(params.get("adicionales"));
  const adicionalesTexto = params.get("adicionales");

  useEffect(() => {
    obtenerEmprendimiento(params.get("emp")).then(setEmp).catch((err) => setError(mensajeError(err)));
    cotizar({ modalidadId, fechaInicio, fechaFin, personas, adicionales: leerAdicionales(adicionalesTexto) })
      .then((c) => {
        setCot(c);
        if (!c.disponible) setError("Las fechas elegidas ya no están disponibles. Vuelve a la ficha y elige otras.");
      })
      .catch((err) => setError(mensajeError(err)));
  }, [modalidadId, fechaInicio, fechaFin, personas, adicionalesTexto, params]);

  const modalidad = emp?.modalidades.find((m) => m.id === Number(modalidadId));
  const todo = checks.precio && checks.politica && checks.confirmacion;

  async function enviar() {
    setEnviando(true);
    setError(null);
    try {
      const r = await crearSolicitud({
        modalidad_id: Number(modalidadId), fecha_inicio: fechaInicio, fecha_fin: fechaFin || null,
        cantidad_personas: personas,
        adicionales: Object.entries(adicionales).map(([id, cantidad]) => ({ id: Number(id), cantidad })),
        mensaje_viajero: mensaje, acepta_politica_cancelacion: checks.politica,
      });
      navigate(`/mis-reservas/${r.id}`, { replace: true, state: { recienCreada: true } });
    } catch (err) {
      const det = err.response?.data?.detalle;
      setError(det && Object.keys(det).length ? Object.values(det).flat().join(" ") : mensajeError(err));
    } finally {
      setEnviando(false);
    }
  }

  if (!emp || !cot) return error ? <main className="container py-5"><Alerta>{error}</Alerta></main> : <Cargando />;
  if (!modalidad) return <main className="container py-5"><Alerta>La modalidad ya no está disponible.</Alerta></main>;

  const marcar = (c) => (e) => setChecks({ ...checks, [c]: e.target.checked });
  return (
    <main className="container py-4" style={{ maxWidth: 900 }}>
      <h1>Un paso más cerca de tu viaje</h1>
      <ol className="bt-pasos list-unstyled d-flex gap-3 flex-wrap my-3" aria-label="Pasos de la reserva">
        {PASOS.map((p, i) => (
          <li key={p} className={`bt-paso ${i === 2 ? "actual" : i < 2 ? "hecho" : ""}`} aria-current={i === 2 ? "step" : undefined}>
            <span className="num">0{i + 1}</span> {p}
          </li>
        ))}
      </ol>
      <Alerta>{error}</Alerta>
      <div className="row g-4">
        <div className="col-md-7">
          <section className="card card-body mb-3">
            <h2 className="h4 mb-1">{emp.nombre}</h2>
            <p className="mb-2">{emp.comuna_nombre}{emp.sector ? ` · ${emp.sector}` : ""}</p>
            <dl className="row mb-0">
              <dt className="col-5">Opción</dt><dd className="col-7">{modalidad.nombre}</dd>
              <dt className="col-5">{emp.tipo === "ALOJAMIENTO" ? "Fechas" : "Fecha"}</dt><dd className="col-7">{formatoRango(cot.fecha_inicio, cot.fecha_fin)}</dd>
              <dt className="col-5">Personas</dt><dd className="col-7">{personas}</dd>
            </dl>
          </section>
          <section className="card card-body mb-3"><ResumenTotal modalidad={modalidad} cotizacion={cot} personas={personas} /></section>
          <section className="card card-body mb-3"><PoliticaCancelacion politica={emp.politica} compacta /></section>
          <div className="mb-3">
            <label htmlFor="mensaje" className="form-label">Mensaje para el emprendedor (opcional)</label>
            <textarea id="mensaje" className="form-control" maxLength={500} rows={3} value={mensaje} onChange={(e) => setMensaje(e.target.value)}
              placeholder="Ej.: llegaremos cerca de las 18:00." />
            <div className="form-text">{mensaje.length}/500</div>
          </div>
        </div>
        <div className="col-md-5">
          <div className="card card-body bt-panel-reserva">
            <div className="alert bt-aviso small">
              <strong>Enviar una solicitud no garantiza la disponibilidad.</strong> El emprendedor debe confirmarla.
            </div>
            <div className="alert alert-light small border">
              <Icono nombre="credit-card" className="me-1" /><strong>No pagarás ahora:</strong> el pago se coordina por transferencia directa con el emprendedor una vez aceptada.
            </div>
            {[["precio", "He revisado el precio y las condiciones."], ["politica", "He leído la política de cancelación."],
              ["confirmacion", "Entiendo que el emprendedor debe confirmar la solicitud."]].map(([c, t]) => (
              <div className="form-check mb-2" key={c}>
                <input id={`chk-${c}`} type="checkbox" className="form-check-input" checked={checks[c]} onChange={marcar(c)} />
                <label htmlFor={`chk-${c}`} className="form-check-label">{t}</label>
              </div>
            ))}
            <button type="button" className="btn btn-accion w-100 mt-2" disabled={!todo || enviando || !cot.disponible} onClick={enviar}>
              {enviando ? "Enviando…" : "Enviar solicitud"}
            </button>
            <Link to={`/emprendimientos/${emp.id}`} className="btn btn-link mt-1">Volver a la ficha</Link>
          </div>
        </div>
      </div>
    </main>
  );
}
