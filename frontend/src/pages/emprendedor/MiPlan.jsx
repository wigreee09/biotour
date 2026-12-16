import { useCallback, useEffect, useRef, useState } from "react";
import { useSearchParams } from "react-router";
import Alerta from "../../components/comunes/Alerta";
import Cargando from "../../components/comunes/Cargando";
import ModalConfirmacion from "../../components/comunes/ModalConfirmacion";
import TarjetaPlan from "../../components/emprendedor/TarjetaPlan";
import * as srv from "../../services/emprendedorService";
import { erroresPorCampo, formatoCLP, formatoFecha, mensajeError } from "../../utils/formato";
import Icono from "../../components/comunes/Icono";

const PESTANAS = [
  { id: "actual", texto: "Mi plan actual" },
  { id: "cambiar", texto: "Cambiar plan" },
  { id: "pagos", texto: "Pagos" },
];

export default function MiPlan() {
  const [params, setParams] = useSearchParams();
  const pestana = PESTANAS.some((p) => p.id === params.get("tab")) ? params.get("tab") : "actual";
  const [s, setS] = useState(undefined);
  const [catalogo, setCatalogo] = useState(null);
  const [error, setError] = useState("");
  const [aviso, setAviso] = useState({ tipo: "success", texto: "" });
  const [elegido, setElegido] = useState(null);
  const [comentario, setComentario] = useState("");
  const [errorModal, setErrorModal] = useState("");
  const [confirmar, setConfirmar] = useState(null); // "no-renovar" | "renovar" | "cancelar-solicitud"
  const [ocupado, setOcupado] = useState(false);
  const refs = useRef({});

  const cargar = useCallback(() => Promise.all([srv.suscripcion(), srv.planes()])
    .then(([sus, cat]) => { setS(sus); setCatalogo(cat); })
    .catch((e) => setError(mensajeError(e))), []);
  useEffect(() => { cargar(); }, [cargar]);

  function irA(id) {
    setParams({ tab: id });
    setAviso({ texto: "" });
  }

  function teclas(e, i) {
    const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
    if (!d) return;
    const sig = PESTANAS[(i + d + PESTANAS.length) % PESTANAS.length].id;
    irA(sig);
    refs.current[sig]?.focus();
  }

  async function enviarCambio() {
    setOcupado(true);
    setErrorModal("");
    try {
      const r = await srv.solicitarCambioPlan(elegido.id, comentario);
      setAviso({ tipo: "success", texto: r.mensaje });
      setElegido(null);
      await cargar();
    } catch (e) {
      setErrorModal(Object.values(erroresPorCampo(e))[0] || mensajeError(e));
    } finally {
      setOcupado(false);
    }
  }

  async function ejecutarConfirmacion() {
    setOcupado(true);
    try {
      if (confirmar === "no-renovar") await srv.noRenovar();
      if (confirmar === "renovar") await srv.renovar();
      if (confirmar === "cancelar-solicitud") await srv.cancelarCambioPlan();
      setAviso({ tipo: "success", texto: {
        "no-renovar": "Listo: tu plan no se renovará al vencer.",
        renovar: "Listo: tu plan se renovará automáticamente.",
        "cancelar-solicitud": "Cancelaste tu solicitud de cambio de plan.",
      }[confirmar] });
      await cargar();
    } catch (e) {
      setAviso({ tipo: "danger", texto: mensajeError(e) });
    } finally {
      setOcupado(false);
      setConfirmar(null);
    }
  }

  if (error) return <Alerta>{error}</Alerta>;
  if (s === undefined || !catalogo) return <Cargando />;

  const pendiente = catalogo.solicitud_pendiente;
  const actual = s?.plan;
  const whatsapp = catalogo.whatsapp
    ? `https://wa.me/${catalogo.whatsapp}?text=${encodeURIComponent("Hola BioTour, quiero conversar sobre el plan «BioTour a tu Medida».")}`
    : null;

  return (
    <>
      <h1>Mi plan</h1>
      <p className="text-body-secondary">BioTour cobra una suscripción mensual fija y <strong>no cobra comisión</strong> por tus reservas.</p>

      <div className="nav nav-tabs mb-3" role="tablist" aria-label="Mi plan">
        {PESTANAS.map((p, i) => (
          <button key={p.id} id={`tab-${p.id}`} type="button" role="tab" ref={(el) => { refs.current[p.id] = el; }}
            aria-selected={pestana === p.id} aria-controls={`panel-${p.id}`} tabIndex={pestana === p.id ? 0 : -1}
            className={`nav-link ${pestana === p.id ? "active" : ""}`} onClick={() => irA(p.id)} onKeyDown={(e) => teclas(e, i)}>
            {p.texto}
          </button>
        ))}
      </div>

      <div aria-live="polite"><Alerta tipo={aviso.tipo}>{aviso.texto}</Alerta></div>
      {pendiente && (
        <div className="alert bt-aviso d-flex flex-wrap justify-content-between align-items-center gap-2">
          <span><Icono nombre="hourglass-split" className="me-1" />Solicitaste cambiarte a <strong>{pendiente.plan}</strong> el {formatoFecha(pendiente.creado_en)}. BioTour te contactará para confirmarlo.</span>
          <button type="button" className="btn btn-sm btn-outline-danger" onClick={() => setConfirmar("cancelar-solicitud")}>Cancelar solicitud</button>
        </div>
      )}

      {pestana === "actual" && (
        <section id="panel-actual" role="tabpanel" aria-labelledby="tab-actual">
          {!s ? (
            <div className="card"><div className="card-body">
              <h2 className="h4">Aún no tienes un plan activo</h2>
              <p>Elige un plan para que tu emprendimiento aparezca en BioTour.</p>
              <button type="button" className="btn btn-primary" onClick={() => irA("cambiar")}>Ver planes</button>
            </div></div>
          ) : (
            <div className="row g-4">
              <div className="col-lg-5"><TarjetaPlan plan={actual} /></div>
              <div className="col-lg-7">
                <div className="card"><div className="card-body">
                  <h2 className="h4">Detalle de tu suscripción</h2>
                  <dl className="row mb-3">
                    <dt className="col-sm-5">Estado</dt><dd className="col-sm-7">{s.estado_nombre}</dd>
                    <dt className="col-sm-5">Valor acordado</dt><dd className="col-sm-7">{formatoCLP(s.precio_acordado)} mensual</dd>
                    <dt className="col-sm-5">Activo desde</dt><dd className="col-sm-7">{formatoFecha(s.fecha_activacion)}</dd>
                    <dt className="col-sm-5">Próximo vencimiento</dt><dd className="col-sm-7">{formatoFecha(s.proximo_vencimiento)}</dd>
                    <dt className="col-sm-5">Renovación</dt>
                    <dd className="col-sm-7">{s.renovacion_automatica ? "Automática cada mes" : `Termina el ${formatoFecha(s.proximo_vencimiento)}`}</dd>
                  </dl>
                  <p className="small text-body-secondary">El pago se hace en línea desde «Mi membresía». Si no pagas al vencer, tu membresía queda con pago pendiente.</p>
                  <div className="d-flex flex-wrap gap-2">
                    {s.puede_pagar && <a className="btn btn-primary" href="/membresias/mi-membresia/">Pagar mi plan</a>}
                    <button type="button" className={`btn ${s.puede_pagar ? "btn-outline-primary" : "btn-primary"}`} onClick={() => irA("cambiar")}>Cambiar de plan</button>
                    {s.renovacion_automatica ? (
                      <button type="button" className="btn btn-outline-danger" onClick={() => setConfirmar("no-renovar")}>No renovar al vencimiento</button>
                    ) : (
                      <button type="button" className="btn btn-outline-primary" onClick={() => setConfirmar("renovar")}>Volver a renovar automáticamente</button>
                    )}
                  </div>
                </div></div>
              </div>
            </div>
          )}
        </section>
      )}

      {pestana === "cambiar" && (
        <section id="panel-cambiar" role="tabpanel" aria-labelledby="tab-cambiar">
          <p>Elige el plan que más te acomode. BioTour confirma el cambio contigo y el nuevo valor rige desde tu próximo período.</p>
          <div className="row g-4">
            {catalogo.planes.map((p) => (
              <div className="col-lg-4" key={p.id}>
                <TarjetaPlan plan={p} pendiente={pendiente?.plan_id === p.id}
                  onElegir={(x) => { setElegido(x); setComentario(""); setErrorModal(""); }} />
              </div>
            ))}
          </div>
        </section>
      )}

      {pestana === "pagos" && (
        <section id="panel-pagos" role="tabpanel" aria-labelledby="tab-pagos">
          {!s?.pagos.length ? <p className="text-body-secondary">Sin pagos registrados.</p> : (
            <div className="table-responsive">
              <table className="table">
                <caption className="small">Pagos registrados por BioTour.</caption>
                <thead><tr><th scope="col">Período</th><th scope="col">Monto</th><th scope="col">Pagado el</th><th scope="col">Medio</th></tr></thead>
                <tbody>
                  {s.pagos.map((p) => (
                    <tr key={p.periodo_desde}>
                      <td>{formatoFecha(p.periodo_desde)} – {formatoFecha(p.periodo_hasta)}</td>
                      <td>{formatoCLP(p.monto)}</td><td>{formatoFecha(p.fecha_pago)}</td><td className="text-capitalize">{p.medio}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      )}

      <ModalConfirmacion abierto={!!elegido} ocupado={ocupado} onCancelar={() => setElegido(null)} onConfirmar={enviarCambio}
        titulo={elegido?.a_convenir ? "Conversemos tu plan a medida" : `¿Cambiarte a ${elegido?.nombre}?`}
        textoConfirmar={elegido?.a_convenir ? "Quiero que me contacten" : "Solicitar cambio"}>
        {elegido && (
          <>
            {elegido.a_convenir ? (
              <p>Cuéntanos qué necesitas y BioTour te contactará para armar tu plan y acordar el valor.</p>
            ) : (
              <p>
                Pasarás de <strong>{actual ? `${actual.nombre} (${formatoCLP(s.precio_acordado)})` : "sin plan"}</strong> a{" "}
                <strong>{elegido.nombre} ({formatoCLP(elegido.precio_mensual)} mensual)</strong>.
                BioTour confirmará el cambio contigo y el nuevo valor regirá desde tu próximo período.
              </p>
            )}
            <label htmlFor="comentario-plan" className="form-label">{elegido.a_convenir ? "¿Qué te gustaría lograr?" : "Comentario (opcional)"}</label>
            <textarea id="comentario-plan" className="form-control" rows={3} maxLength={1000} value={comentario}
              onChange={(e) => setComentario(e.target.value)} />
            {elegido.a_convenir && whatsapp && (
              <p className="mt-2 mb-0 small">¿Prefieres hablar ahora? <a href={whatsapp} target="_blank" rel="noreferrer">Escríbenos por WhatsApp <Icono nombre="box-arrow-up-right" className="small" /></a></p>
            )}
            {errorModal && <div className="alert alert-danger mt-2 mb-0" role="alert">{errorModal}</div>}
          </>
        )}
      </ModalConfirmacion>
      <ModalConfirmacion abierto={!!confirmar} ocupado={ocupado} onCancelar={() => setConfirmar(null)} onConfirmar={ejecutarConfirmacion}
        peligro={confirmar !== "renovar"}
        titulo={{ "no-renovar": "¿No renovar tu plan?", renovar: "¿Volver a renovar automáticamente?", "cancelar-solicitud": "¿Cancelar tu solicitud de cambio?" }[confirmar] || ""}
        textoConfirmar={{ "no-renovar": "No renovar", renovar: "Sí, renovar", "cancelar-solicitud": "Cancelar solicitud" }[confirmar]}>
        {confirmar === "no-renovar" && s && `Seguirás publicado hasta el ${formatoFecha(s.proximo_vencimiento)}. Después tu emprendimiento dejará de aparecer en BioTour.`}
        {confirmar === "renovar" && "Tu plan seguirá vigente cada mes mientras registres el pago."}
        {confirmar === "cancelar-solicitud" && "Mantendrás tu plan actual."}
      </ModalConfirmacion>
    </>
  );
}
