import { useEffect, useState } from "react";
import Alerta from "../../components/comunes/Alerta";
import ModalConfirmacion from "../../components/comunes/ModalConfirmacion";
import Calificacion from "../../components/viajero/Calificacion";
import PoliticaCancelacion from "../../components/viajero/PoliticaCancelacion";
import usePanel from "../../hooks/usePanel";
import { obtenerCatalogos } from "../../services/catalogoService";
import { cambios as listarCambios, editarEmprendimiento, proponerCambio, proponerFoto } from "../../services/emprendedorService";
import { erroresPorCampo, formatoFecha, mensajeError } from "../../utils/formato";
import Icono from "../../components/comunes/Icono";

const TEXTOS = [
  { campo: "incluye", nombre: "Qué incluye" },
  { campo: "no_incluye", nombre: "Qué no incluye" },
  { campo: "normas", nombre: "Normas" },
  { campo: "restricciones", nombre: "Restricciones" },
  { campo: "requisitos_participacion", nombre: "Requisitos de participación" },
  { campo: "condiciones_seguridad", nombre: "Condiciones de seguridad" },
];
const INFO = [
  { campo: "nombre", nombre: "Nombre", tipo: "text" },
  { campo: "descripcion", nombre: "Descripción", tipo: "area" },
  { campo: "sector", nombre: "Sector (visible)", tipo: "text" },
  { campo: "direccion_exacta", nombre: "Dirección exacta (privada)", tipo: "text" },
  { campo: "indicaciones_acceso", nombre: "Cómo llegar (privado)", tipo: "area" },
  { campo: "accesibilidad_detalle", nombre: "Detalle de accesibilidad", tipo: "area" },
];
const BANCO = [
  { campo: "banco", nombre: "Banco" },
  { campo: "tipo_cuenta", nombre: "Tipo de cuenta" },
  { campo: "numero_cuenta", nombre: "Número de cuenta" },
  { campo: "titular", nombre: "Titular" },
  { campo: "rut_titular", nombre: "RUT del titular" },
];
const ICONO_CAMBIO = { PENDIENTE: "hourglass-split", APROBADA: "check-circle", RECHAZADA: "x-circle" };

function Seccion({ id, titulo, children, nota }) {
  return (
    <section className="card mb-4" aria-labelledby={id}>
      <div className="card-body">
        <h2 id={id} className="h4">{titulo}</h2>
        {nota && <p className="small text-body-secondary">{nota}</p>}
        {children}
      </div>
    </section>
  );
}

export default function MiEmprendimiento() {
  const { emp, recargar } = usePanel();
  const [catalogos, setCatalogos] = useState(null);
  const [directo, setDirecto] = useState({});
  const [info, setInfo] = useState({});
  const [banco, setBanco] = useState({});
  const [foto, setFoto] = useState({ archivo: null, alt: "" });
  const [historial, setHistorial] = useState([]);
  const [errores, setErrores] = useState({});
  const [aviso, setAviso] = useState({ tipo: "success", texto: "" });
  const [ocupado, setOcupado] = useState("");
  const [confirmarPausa, setConfirmarPausa] = useState(false);
  const [eliminarFoto, setEliminarFoto] = useState(null);

  useEffect(() => { obtenerCatalogos().then(setCatalogos).catch(() => {}); }, []);
  useEffect(() => {
    setDirecto({
      hora_ingreso: emp.hora_ingreso?.slice(0, 5) || "", hora_salida: emp.hora_salida?.slice(0, 5) || "",
      politica_cancelacion: emp.politica.codigo,
      ...Object.fromEntries(TEXTOS.map((t) => [t.campo, emp[t.campo] || ""])),
    });
    setInfo(Object.fromEntries(INFO.map((t) => [t.campo, emp[t.campo] || ""])));
  }, [emp]);
  const cargarHistorial = () => listarCambios().then((l) => setHistorial(l.filter((c) => c.emprendimiento_id === emp.id && c.tipo !== "CAMBIO_PLAN"))).catch(() => {});
  useEffect(() => { cargarHistorial(); }, [emp.id]); // eslint-disable-line react-hooks/exhaustive-deps

  async function ejecutar(nombre, fn, exito) {
    setOcupado(nombre);
    setErrores({});
    setAviso({ texto: "" });
    try {
      await fn();
      setAviso({ tipo: "success", texto: exito });
      await recargar();
      cargarHistorial();
      return true;
    } catch (e) {
      setErrores(erroresPorCampo(e));
      setAviso({ tipo: "danger", texto: mensajeError(e, "Revisa los campos marcados.") });
      return false;
    } finally {
      setOcupado("");
      window.scrollTo({ top: 0, behavior: "smooth" });
    }
  }

  const guardarDirecto = (e) => {
    e.preventDefault();
    const datos = { ...directo };
    if (emp.tipo !== "ALOJAMIENTO") { delete datos.hora_ingreso; delete datos.hora_salida; }
    for (const h of ["hora_ingreso", "hora_salida"]) if (datos[h] === "") datos[h] = null;
    ejecutar("directo", () => editarEmprendimiento(emp.id, datos),
      datos.politica_cancelacion !== emp.politica.codigo
        ? "Cambios guardados. La nueva política aplica solo a las solicitudes nuevas."
        : "Cambios guardados y publicados.");
  };

  const proponerInfo = (e) => {
    e.preventDefault();
    const cambiados = Object.fromEntries(Object.entries(info).filter(([k, v]) => v !== (emp[k] || "")));
    if (!Object.keys(cambiados).length) { setAviso({ tipo: "info", texto: "No modificaste ningún dato." }); return; }
    ejecutar("info", () => proponerCambio({ emprendimiento_id: emp.id, tipo: "INFORMACION_PUBLICA", datos_nuevos: cambiados }),
      "Propuesta enviada. BioTour la revisará; mientras tanto, tu ficha muestra los datos actuales.");
  };

  const proponerBanco = async (e) => {
    e.preventDefault();
    const datos = Object.fromEntries(Object.entries(banco).filter(([, v]) => v.trim()));
    if (!Object.keys(datos).length) { setAviso({ tipo: "info", texto: "Completa al menos un dato bancario." }); return; }
    if (await ejecutar("banco", () => proponerCambio({ emprendimiento_id: emp.id, tipo: "DATOS_BANCARIOS", datos_nuevos: datos }),
      "Datos bancarios enviados a revisión. Se guardan cifrados.")) setBanco({});
  };

  const subirFoto = async (e) => {
    e.preventDefault();
    const fd = new FormData();
    fd.append("emprendimiento_id", emp.id);
    if (foto.archivo) fd.append("imagen", foto.archivo);
    fd.append("texto_alternativo", foto.alt);
    if (await ejecutar("foto", () => proponerFoto(fd), "Foto enviada a revisión.")) {
      setFoto({ archivo: null, alt: "" });
      e.target.reset();
    }
  };

  const pausado = emp.estado === "DESACTIVADO";
  const puedePausar = ["PUBLICADO", "DESACTIVADO"].includes(emp.estado);

  return (
    <>
      <div className="d-flex justify-content-between flex-wrap gap-2 align-items-start">
        <div>
          <h1 className="mb-1">{emp.nombre}</h1>
          <p className="mb-1">{emp.categoria_nombre} · {emp.comuna_nombre} · <Calificacion calificacion={emp.calificacion} compacta /></p>
          <p className="small">Publicación: <strong>{emp.estado_nombre}</strong> · Permanencia: <strong>{emp.permanencia_nombre}</strong>. {emp.permanencia_explicacion}</p>
        </div>
        <div className="d-flex gap-2">
          <a className="btn btn-outline-primary" href={`/emprendimientos/${emp.id}`} target="_blank" rel="noreferrer">Ver mi ficha pública <Icono nombre="box-arrow-up-right" className="small ms-1" /></a>
          {puedePausar && (
            <button type="button" className={`btn ${pausado ? "btn-primary" : "btn-outline-danger"}`} onClick={() => setConfirmarPausa(true)}>
              {pausado ? "Reactivar publicación" : "Pausar publicación"}
            </button>
          )}
        </div>
      </div>
      <div aria-live="polite"><Alerta tipo={aviso.tipo}>{aviso.texto}</Alerta></div>

      <Seccion id="t-directo" titulo="Condiciones y política" nota="Estos cambios se publican de inmediato.">
        <form onSubmit={guardarDirecto} noValidate>
          {emp.tipo === "ALOJAMIENTO" && (
            <div className="row g-3 mb-3">
              {[["hora_ingreso", "Hora de ingreso (check-in)"], ["hora_salida", "Hora de salida (check-out)"]].map(([c, n]) => (
                <div className="col-sm-6 col-lg-3" key={c}>
                  <label htmlFor={c} className="form-label">{n}</label>
                  <input id={c} type="time" className={`form-control ${errores[c] ? "is-invalid" : ""}`} value={directo[c] || ""}
                    onChange={(e) => setDirecto({ ...directo, [c]: e.target.value })} />
                  {errores[c] && <div className="invalid-feedback">{errores[c]}</div>}
                </div>
              ))}
            </div>
          )}
          <div className="row g-3">
            {TEXTOS.map((t) => (
              <div className="col-md-6" key={t.campo}>
                <label htmlFor={t.campo} className="form-label">{t.nombre}</label>
                <textarea id={t.campo} rows={3} className="form-control" value={directo[t.campo] || ""}
                  onChange={(e) => setDirecto({ ...directo, [t.campo]: e.target.value })} />
              </div>
            ))}
          </div>
          <fieldset className="mt-4">
            <legend className="form-label">Política de cancelación</legend>
            <p className="small text-body-secondary">Las reservas ya solicitadas conservan la política que tenían al solicitarse.</p>
            <div className="row g-3">
              {(catalogos?.politicas || []).map((p) => (
                <div className="col-md-4" key={p.valor}>
                  <label className={`card h-100 bt-opcion-politica ${directo.politica_cancelacion === p.valor ? "elegida" : ""}`}>
                    <div className="card-body">
                      <input type="radio" name="politica" className="form-check-input me-2" value={p.valor}
                        checked={directo.politica_cancelacion === p.valor}
                        onChange={() => setDirecto({ ...directo, politica_cancelacion: p.valor })} />
                      <PoliticaCancelacion politica={{ ...p, codigo: p.valor }} compacta />
                    </div>
                  </label>
                </div>
              ))}
            </div>
          </fieldset>
          <button type="submit" className="btn btn-primary mt-3" disabled={ocupado === "directo"}>
            {ocupado === "directo" ? "Guardando…" : "Guardar y publicar"}
          </button>
        </form>
      </Seccion>

      <Seccion id="t-info" titulo="Información del emprendimiento" nota="Por seguridad, estos cambios los aprueba BioTour antes de publicarse.">
        <form onSubmit={proponerInfo} noValidate>
          <div className="row g-3">
            {INFO.map((t) => (
              <div className={t.tipo === "area" ? "col-12" : "col-md-6"} key={t.campo}>
                <label htmlFor={`info-${t.campo}`} className="form-label">{t.nombre}</label>
                {t.tipo === "area" ? (
                  <textarea id={`info-${t.campo}`} rows={3} className="form-control" value={info[t.campo] || ""}
                    onChange={(e) => setInfo({ ...info, [t.campo]: e.target.value })} />
                ) : (
                  <input id={`info-${t.campo}`} className="form-control" value={info[t.campo] || ""}
                    onChange={(e) => setInfo({ ...info, [t.campo]: e.target.value })} />
                )}
              </div>
            ))}
          </div>
          <button type="submit" className="btn btn-outline-primary mt-3" disabled={ocupado === "info"}>Enviar propuesta de cambio</button>
        </form>
      </Seccion>

      <Seccion id="t-fotos" titulo="Fotografías" nota="JPG, PNG o WebP de hasta 5 MB. BioTour aprueba cada foto antes de publicarla.">
        <div className="row g-2 mb-3">
          {emp.fotos.map((f) => (
            <div className="col-6 col-md-3" key={f.id}>
              <figure className="mb-0">
                <img src={f.url} alt={f.texto_alternativo} className="img-fluid rounded bt-foto-mini" />
                <figcaption className="small d-flex justify-content-between">
                  {f.es_portada ? "Portada" : ""}
                  <button type="button" className="btn btn-link btn-sm text-danger p-0" onClick={() => setEliminarFoto(f)}>Quitar</button>
                </figcaption>
              </figure>
            </div>
          ))}
          {!emp.fotos.length && <p className="text-body-secondary">Aún no tienes fotos publicadas.</p>}
        </div>
        <form onSubmit={subirFoto} className="row g-2 align-items-end" noValidate>
          <div className="col-md-5">
            <label htmlFor="foto-archivo" className="form-label">Nueva foto</label>
            <input id="foto-archivo" type="file" accept="image/jpeg,image/png,image/webp" className={`form-control ${errores.imagen ? "is-invalid" : ""}`}
              onChange={(e) => setFoto({ ...foto, archivo: e.target.files[0] || null })} />
            {errores.imagen && <div className="invalid-feedback">{errores.imagen}</div>}
          </div>
          <div className="col-md-5">
            <label htmlFor="foto-alt" className="form-label">Describe la foto (para personas ciegas)</label>
            <input id="foto-alt" className="form-control" maxLength={200} value={foto.alt} placeholder="Ej.: Cabaña de madera junto al bosque"
              onChange={(e) => setFoto({ ...foto, alt: e.target.value })} />
          </div>
          <div className="col-md-2"><button type="submit" className="btn btn-outline-primary w-100" disabled={!foto.archivo || ocupado === "foto"}>Enviar</button></div>
        </form>
      </Seccion>

      <Seccion id="t-banco" titulo="Datos bancarios" nota="Se muestran al viajero solo cuando apruebas su reserva. Por seguridad no se muestran aquí; los cambios los aprueba BioTour y se guardan cifrados.">
        <form onSubmit={proponerBanco} className="row g-3" noValidate autoComplete="off">
          {BANCO.map((b) => (
            <div className="col-md-4" key={b.campo}>
              <label htmlFor={`banco-${b.campo}`} className="form-label">{b.nombre}</label>
              <input id={`banco-${b.campo}`} className="form-control" value={banco[b.campo] || ""}
                onChange={(e) => setBanco({ ...banco, [b.campo]: e.target.value })} />
            </div>
          ))}
          <div className="col-12"><button type="submit" className="btn btn-outline-primary" disabled={ocupado === "banco"}>Enviar nuevos datos</button></div>
        </form>
      </Seccion>

      <Seccion id="t-historial" titulo="Mis propuestas de cambio">
        {historial.length === 0 ? <p className="text-body-secondary mb-0">No has enviado propuestas.</p> : (
          <div className="table-responsive">
            <table className="table table-sm align-middle mb-0">
              <thead><tr><th scope="col">Fecha</th><th scope="col">Tipo</th><th scope="col">Cambios</th><th scope="col">Estado</th></tr></thead>
              <tbody>
                {historial.map((c) => (
                  <tr key={c.id}>
                    <td>{formatoFecha(c.creado_en)}</td>
                    <td>{c.tipo_texto}</td>
                    <td className="small">{Object.keys(c.datos_nuevos).join(", ")}</td>
                    <td>{ICONO_CAMBIO[c.estado] && <Icono nombre={ICONO_CAMBIO[c.estado]} className="me-1" />}{c.estado_texto}{c.comentario_admin && <div className="small">{c.comentario_admin}</div>}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Seccion>

      <ModalConfirmacion abierto={confirmarPausa} titulo={pausado ? "¿Reactivar tu publicación?" : "¿Pausar tu publicación?"}
        textoConfirmar={pausado ? "Reactivar" : "Pausar"} peligro={!pausado} ocupado={ocupado === "pausa"}
        onCancelar={() => setConfirmarPausa(false)}
        onConfirmar={async () => {
          await ejecutar("pausa", () => editarEmprendimiento(emp.id, { estado: pausado ? "PUBLICADO" : "DESACTIVADO" }),
            pausado ? "Tu emprendimiento vuelve a aparecer en BioTour." : "Tu emprendimiento ya no aparece en las búsquedas.");
          setConfirmarPausa(false);
        }}>
        {pausado ? "Volverás a aparecer en las búsquedas y podrás recibir solicitudes."
          : "Dejarás de aparecer en las búsquedas y no recibirás solicitudes nuevas. Tus reservas aprobadas se mantienen."}
      </ModalConfirmacion>
      <ModalConfirmacion abierto={!!eliminarFoto} titulo="¿Quitar esta foto?" textoConfirmar="Solicitar quitarla" peligro
        ocupado={ocupado === "quitar"} onCancelar={() => setEliminarFoto(null)}
        onConfirmar={async () => {
          const fd = new FormData();
          fd.append("emprendimiento_id", emp.id);
          fd.append("eliminar_foto_id", eliminarFoto.id);
          await ejecutar("quitar", () => proponerFoto(fd), "Solicitud enviada: BioTour quitará la foto.");
          setEliminarFoto(null);
        }}>
        BioTour revisará la solicitud antes de quitarla de tu ficha.
      </ModalConfirmacion>
    </>
  );
}
