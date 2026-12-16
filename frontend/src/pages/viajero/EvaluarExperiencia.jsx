import { useEffect, useState } from "react";
import { Link, useParams } from "react-router";
import Alerta from "../../components/comunes/Alerta";
import Cargando from "../../components/comunes/Cargando";
import SelectorEstrellas from "../../components/viajero/SelectorEstrellas";
import { detalleReserva, evaluarReserva } from "../../services/reservasService";
import { CRITERIOS } from "../../utils/estados";
import { erroresPorCampo, formatoRango, mensajeError } from "../../utils/formato";

/** "¿Cómo fue tu experiencia?" (información de BioTour, punto 7). */
export default function EvaluarExperiencia() {
  const { id } = useParams();
  const [r, setR] = useState(null);
  const [form, setForm] = useState({ calificacion_general: null, comentario: "" });
  const [error, setError] = useState(null);
  const [enviada, setEnviada] = useState(null);
  const [enviando, setEnviando] = useState(false);

  useEffect(() => {
    detalleReserva(id).then(setR).catch((err) => setError(mensajeError(err)));
  }, [id]);

  async function enviar(e) {
    e.preventDefault();
    setEnviando(true);
    setError(null);
    try {
      const datos = Object.fromEntries(Object.entries(form).filter(([, v]) => v !== null && v !== ""));
      setEnviada((await evaluarReserva(id, datos)).mensaje);
    } catch (err) {
      const campos = erroresPorCampo(err);
      setError(Object.keys(campos).length ? Object.values(campos).join(" ") : mensajeError(err));
    } finally {
      setEnviando(false);
    }
  }

  if (!r) return error ? <main className="container py-5"><Alerta>{error}</Alerta></main> : <Cargando />;
  if (enviada) {
    return (
      <main className="container py-5 text-center" style={{ maxWidth: 640 }}>
        <h1>¡Gracias por tu evaluación!</h1>
        <p className="lead">{enviada}</p>
        <Link to="/mis-reservas" className="btn btn-primary">Volver a mis reservas</Link>
      </main>
    );
  }
  if (!r.puede_evaluar) {
    return (
      <main className="container py-5" style={{ maxWidth: 640 }}>
        <Alerta tipo="warning">
          {r.evaluada ? "Ya evaluaste esta reserva." : "Puedes evaluar una reserva aprobada una vez finalizada, dentro de los 30 días siguientes."}
        </Alerta>
        <Link to="/mis-reservas">Volver a mis reservas</Link>
      </main>
    );
  }

  return (
    <main className="container py-4" style={{ maxWidth: 720 }}>
      <h1>¿Cómo fue tu experiencia?</h1>
      <p>{r.emprendimiento.nombre} · {r.modalidad.nombre} · {formatoRango(r.fecha_inicio, r.fecha_fin)}</p>
      <Alerta>{error}</Alerta>
      <form className="card card-body" onSubmit={enviar}>
        <h2 className="h5">1. Calificación general <span className="text-danger" aria-hidden="true">*</span></h2>
        <SelectorEstrellas nombre="general" etiqueta="¿Cómo evaluarías tu experiencia en general? (obligatorio)" valor={form.calificacion_general}
          onChange={(v) => setForm({ ...form, calificacion_general: v })} />

        <h2 className="h5 mt-4">2. Cuéntanos un poco más <span className="small fw-normal">(opcional)</span></h2>
        <div className="row">
          {CRITERIOS.map((c) => (
            <div key={c.campo} className="col-md-6 mb-2">
              <SelectorEstrellas nombre={c.campo} etiqueta={c.nombre} valor={form[c.campo] || null} tamano="chica" mostrarTexto={false}
                onChange={(v) => setForm({ ...form, [c.campo]: v })} />
            </div>
          ))}
        </div>

        <h2 className="h5 mt-4">3. Comparte tu experiencia <span className="small fw-normal">(opcional)</span></h2>
        <label htmlFor="comentario" className="visually-hidden">Comentario</label>
        <textarea id="comentario" className="form-control" rows={4} maxLength={2000} value={form.comentario}
          onChange={(e) => setForm({ ...form, comentario: e.target.value })} placeholder="¿Qué fue lo que más te gustó? ¿Qué se podría mejorar?" />
        <div className="form-text">{form.comentario.length}/2000</div>

        <div className="alert bt-aviso small mt-3">Recuerda evaluar con honestidad, responsabilidad y respeto. Tu evaluación será revisada por BioTour antes de publicarse.</div>
        <button type="submit" className="btn btn-accion" disabled={!form.calificacion_general || enviando}>
          {enviando ? "Enviando…" : "Publicar evaluación"}
        </button>
      </form>
    </main>
  );
}
