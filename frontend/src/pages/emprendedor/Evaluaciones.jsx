import { useCallback, useEffect, useState } from "react";
import Alerta from "../../components/comunes/Alerta";
import Cargando from "../../components/comunes/Cargando";
import MensajeVacio from "../../components/comunes/MensajeVacio";
import ModalConfirmacion from "../../components/comunes/ModalConfirmacion";
import Calificacion from "../../components/viajero/Calificacion";
import Estrellas from "../../components/viajero/Estrellas";
import usePanel from "../../hooks/usePanel";
import { evaluaciones, responderEvaluacion, solicitarRevision } from "../../services/emprendedorService";
import { CRITERIOS } from "../../utils/estados";
import { formatoFecha, mensajeError } from "../../utils/formato";
import Icono from "../../components/comunes/Icono";

const ESTADO_RESPUESTA = {
  PENDIENTE: { texto: "En revisión", icono: "hourglass-split" },
  PUBLICADA: { texto: "Publicada", icono: "check-circle" },
  RECHAZADA: { texto: "No publicada", icono: "x-circle" },
};

export default function Evaluaciones() {
  const { emp } = usePanel();
  const [lista, setLista] = useState(null);
  const [error, setError] = useState("");
  const [aviso, setAviso] = useState("");
  const [dialogo, setDialogo] = useState(null); // {tipo: "responder"|"revision", e}
  const [texto, setTexto] = useState("");
  const [errorDialogo, setErrorDialogo] = useState("");
  const [ocupado, setOcupado] = useState(false);

  const cargar = useCallback(() => evaluaciones()
    .then((l) => setLista(l.filter((e) => e.emprendimiento_id === emp.id)))
    .catch((e) => setError(mensajeError(e))), [emp.id]);
  useEffect(() => { cargar(); }, [cargar]);

  async function enviar() {
    setOcupado(true);
    setErrorDialogo("");
    try {
      const r = dialogo.tipo === "responder"
        ? await responderEvaluacion(dialogo.e.id, texto)
        : await solicitarRevision(dialogo.e.id, texto);
      setAviso(r.mensaje);
      setDialogo(null);
      cargar();
    } catch (e) {
      setErrorDialogo(Object.values(e?.response?.data?.detalle || {})[0]?.[0] || mensajeError(e));
    } finally {
      setOcupado(false);
    }
  }

  if (error) return <Alerta>{error}</Alerta>;
  if (!lista) return <Cargando />;

  return (
    <>
      <h1>Evaluaciones recibidas</h1>
      <p><Calificacion calificacion={emp.calificacion} /></p>
      <p className="small text-body-secondary">
        Solo ves las evaluaciones que BioTour ya publicó. Puedes responder con respeto (BioTour revisa la respuesta)
        o pedir una revisión si crees que una evaluación no cumple las reglas.
      </p>
      <div aria-live="polite"><Alerta tipo="success">{aviso}</Alerta></div>
      {lista.length === 0 ? <MensajeVacio titulo="Aún no tienes evaluaciones publicadas" /> : lista.map((e) => (
        <article key={e.id} className="card mb-3" aria-labelledby={`ev-${e.id}`}>
          <div className="card-body">
            <div className="d-flex justify-content-between flex-wrap gap-2">
              <h2 id={`ev-${e.id}`} className="h6 mb-1">{e.viajero} · {e.modalidad} · <span className="text-body-secondary">{e.reserva}</span></h2>
              <span className="small">{formatoFecha(e.creada_en)}</span>
            </div>
            <Estrellas valor={e.calificacion_general} />
            {e.comentario && <p className="mt-2 mb-2">“{e.comentario}”</p>}
            <ul className="list-inline small mb-2">
              {CRITERIOS.filter((c) => e.criterios[c.campo]).map((c) => (
                <li key={c.campo} className="list-inline-item">{c.nombre}: {e.criterios[c.campo]}/5</li>
              ))}
            </ul>
            {e.respuesta_prestador && (
              <div className="bt-respuesta p-2 mb-2">
                <p className="small fw-semibold mb-1">Tu respuesta{ESTADO_RESPUESTA[e.respuesta_estado] && <> · <Icono nombre={ESTADO_RESPUESTA[e.respuesta_estado].icono} className="me-1" />{ESTADO_RESPUESTA[e.respuesta_estado].texto}</>}</p>
                <p className="small mb-0">{e.respuesta_prestador}</p>
              </div>
            )}
            {e.revision_solicitada && <p className="small mb-2"><Icono nombre="search" className="me-1" />Pediste revisión: {e.motivo_revision}</p>}
            <div className="d-flex gap-2">
              <button type="button" className="btn btn-sm btn-outline-primary" onClick={() => { setTexto(e.respuesta_prestador || ""); setErrorDialogo(""); setDialogo({ tipo: "responder", e }); }}>
                {e.respuesta_prestador ? "Editar respuesta" : "Responder"}
              </button>
              {!e.revision_solicitada && (
                <button type="button" className="btn btn-sm btn-link" onClick={() => { setTexto(""); setErrorDialogo(""); setDialogo({ tipo: "revision", e }); }}>Solicitar revisión</button>
              )}
            </div>
          </div>
        </article>
      ))}
      <ModalConfirmacion abierto={!!dialogo} titulo={dialogo?.tipo === "responder" ? "Responder evaluación" : "Solicitar revisión a BioTour"}
        textoConfirmar="Enviar" ocupado={ocupado} onCancelar={() => setDialogo(null)} onConfirmar={enviar}>
        <label htmlFor="texto-ev" className="form-label">
          {dialogo?.tipo === "responder" ? "Tu respuesta pública" : "¿Por qué crees que esta evaluación no cumple las reglas?"}
        </label>
        <textarea id="texto-ev" className={`form-control ${errorDialogo ? "is-invalid" : ""}`} rows={4} maxLength={2000}
          value={texto} onChange={(ev) => setTexto(ev.target.value)} aria-describedby="texto-ev-ayuda" />
        <div id="texto-ev-ayuda" className="form-text">{texto.length}/2000</div>
        {errorDialogo && <div className="invalid-feedback d-block">{errorDialogo}</div>}
      </ModalConfirmacion>
    </>
  );
}
