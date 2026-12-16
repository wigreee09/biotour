import { useEffect, useState } from "react";
import Alerta from "../../components/comunes/Alerta";
import ModalConfirmacion from "../../components/comunes/ModalConfirmacion";
import usePanel from "../../hooks/usePanel";
import { obtenerCatalogos } from "../../services/catalogoService";
import * as srv from "../../services/emprendedorService";
import { erroresPorCampo, formatoCLP, mensajeError } from "../../utils/formato";
import Icono from "../../components/comunes/Icono";

const VACIA_MOD = { nombre: "", descripcion: "", caracteristicas: "", precio: "", tipo_precio: "POR_NOCHE",
  capacidad_minima: 1, capacidad_maxima: "", duracion_minutos: "", hora_inicio: "", activo: true };
const VACIO_ADI = { nombre: "", descripcion: "", precio: "", tipo_cobro: "POR_RESERVA", cantidad_maxima: "", activo: true, modalidades: [] };

function Campo({ id, etiqueta, error, children, ayuda, className = "col-md-6" }) {
  return (
    <div className={className}>
      <label htmlFor={id} className="form-label">{etiqueta}</label>
      {children}
      {ayuda && <div className="form-text">{ayuda}</div>}
      {error && <div className="invalid-feedback d-block" id={`${id}-error`}>{error}</div>}
    </div>
  );
}

/** Limpia "" → null en números/horas opcionales antes de enviar. */
function limpiar(datos, opcionales) {
  const r = { ...datos };
  for (const c of opcionales) if (r[c] === "") r[c] = null;
  delete r.id; delete r.fotos; delete r.tipo_precio_nombre; delete r.tipo_cobro_nombre;
  return r;
}

export default function Modalidades() {
  const { emp, recargar } = usePanel();
  const [catalogos, setCatalogos] = useState(null);
  const [form, setForm] = useState(null); // {tipo: "modalidad"|"adicional", datos}
  const [errores, setErrores] = useState({});
  const [aviso, setAviso] = useState({ tipo: "success", texto: "" });
  const [ocupado, setOcupado] = useState(false);
  const [eliminar, setEliminar] = useState(null);
  const experiencia = emp.tipo === "EXPERIENCIA";

  useEffect(() => { obtenerCatalogos().then(setCatalogos).catch(() => {}); }, []);

  function abrir(tipo, datos) {
    setErrores({});
    setAviso({ texto: "" });
    setForm({ tipo, datos: datos ? { ...datos, hora_inicio: datos.hora_inicio?.slice(0, 5) || "" } : (tipo === "modalidad" ? VACIA_MOD : VACIO_ADI) });
  }

  const set = (campo) => (e) => setForm({ ...form, datos: { ...form.datos, [campo]: e.target.type === "checkbox" ? e.target.checked : e.target.value } });

  async function guardar(e) {
    e.preventDefault();
    setOcupado(true);
    const { tipo, datos } = form;
    try {
      if (tipo === "modalidad") {
        const d = limpiar(datos, ["capacidad_maxima", "duracion_minutos", "hora_inicio"]);
        if (datos.id) await srv.editarModalidad(emp.id, datos.id, d); else await srv.crearModalidad(emp.id, d);
      } else {
        const d = limpiar(datos, ["cantidad_maxima"]);
        if (datos.id) await srv.editarAdicional(emp.id, datos.id, d); else await srv.crearAdicional(emp.id, d);
      }
      setAviso({ tipo: "success", texto: `${tipo === "modalidad" ? "Modalidad" : "Servicio adicional"} guardado y publicado.` });
      setForm(null);
      recargar();
    } catch (err) {
      setErrores(erroresPorCampo(err));
      setAviso({ tipo: "danger", texto: mensajeError(err, "Revisa los campos marcados.") });
    } finally {
      setOcupado(false);
    }
  }

  async function alternarActivo(tipo, x) {
    try {
      if (tipo === "modalidad") await srv.editarModalidad(emp.id, x.id, { activo: !x.activo });
      else await srv.editarAdicional(emp.id, x.id, { activo: !x.activo });
      setAviso({ tipo: "success", texto: `${x.nombre} ${x.activo ? "desactivado: ya no se ofrece" : "activado"}.` });
      recargar();
    } catch (err) {
      setAviso({ tipo: "danger", texto: mensajeError(err) });
    }
  }

  async function confirmarEliminar() {
    setOcupado(true);
    try {
      if (eliminar.tipo === "modalidad") await srv.eliminarModalidad(emp.id, eliminar.x.id);
      else await srv.eliminarAdicional(emp.id, eliminar.x.id);
      setAviso({ tipo: "success", texto: `${eliminar.x.nombre} eliminado.` });
      recargar();
    } catch (err) {
      setAviso({ tipo: "danger", texto: mensajeError(err) });
    } finally {
      setOcupado(false);
      setEliminar(null);
    }
  }

  const err = (c) => (errores[c] ? "is-invalid" : "");
  const d = form?.datos;

  return (
    <>
      <h1>Modalidades y adicionales</h1>
      <p>Las <strong>modalidades</strong> son las opciones que el viajero elige (ej.: cabaña para 4, circuito de 300 m). Los <strong>adicionales</strong> se suman al total (ej.: tinaja, desayuno). Los cambios se publican de inmediato; las reservas ya hechas mantienen su precio.</p>
      <div aria-live="polite"><Alerta tipo={aviso.tipo}>{aviso.texto}</Alerta></div>

      {form && (
        <form className="card mb-4 bt-formulario" onSubmit={guardar} noValidate aria-labelledby="t-form">
          <div className="card-body">
            <h2 id="t-form" className="h4">{d.id ? "Editar" : "Nueva"} {form.tipo === "modalidad" ? "modalidad" : "servicio adicional"}</h2>
            <div className="row g-3">
              <Campo id="f-nombre" etiqueta="Nombre *" error={errores.nombre}>
                <input id="f-nombre" className={`form-control ${err("nombre")}`} required maxLength={120} value={d.nombre} onChange={set("nombre")} />
              </Campo>
              <Campo id="f-precio" etiqueta="Precio (CLP, impuestos incluidos) *" error={errores.precio} className="col-md-3">
                <input id="f-precio" type="number" min={0} step={500} className={`form-control ${err("precio")}`} value={d.precio} onChange={set("precio")} />
              </Campo>
              {form.tipo === "modalidad" ? (
                <>
                  <Campo id="f-tipo" etiqueta="Se cobra" error={errores.tipo_precio} className="col-md-3">
                    <select id="f-tipo" className="form-select" value={d.tipo_precio} onChange={set("tipo_precio")}>
                      {(catalogos?.tipos_precio || []).map((t) => <option key={t.valor} value={t.valor}>{t.nombre}</option>)}
                    </select>
                  </Campo>
                  <Campo id="f-min" etiqueta="Mínimo de personas" error={errores.capacidad_minima} className="col-md-3">
                    <input id="f-min" type="number" min={1} className={`form-control ${err("capacidad_minima")}`} value={d.capacidad_minima} onChange={set("capacidad_minima")} />
                  </Campo>
                  <Campo id="f-max" etiqueta="Máximo de personas *" error={errores.capacidad_maxima} className="col-md-3">
                    <input id="f-max" type="number" min={1} className={`form-control ${err("capacidad_maxima")}`} value={d.capacidad_maxima ?? ""} onChange={set("capacidad_maxima")} />
                  </Campo>
                  {experiencia && (
                    <>
                      <Campo id="f-dur" etiqueta="Duración (minutos)" error={errores.duracion_minutos} className="col-md-3">
                        <input id="f-dur" type="number" min={1} className="form-control" value={d.duracion_minutos ?? ""} onChange={set("duracion_minutos")} />
                      </Campo>
                      <Campo id="f-hora" etiqueta="Hora de inicio" error={errores.hora_inicio} className="col-md-3">
                        <input id="f-hora" type="time" className="form-control" value={d.hora_inicio} onChange={set("hora_inicio")} />
                      </Campo>
                    </>
                  )}
                  <Campo id="f-car" etiqueta="Características" ayuda="Ej.: 2 dormitorios, baño privado, estufa a leña." className="col-12">
                    <textarea id="f-car" rows={2} className="form-control" value={d.caracteristicas} onChange={set("caracteristicas")} />
                  </Campo>
                </>
              ) : (
                <>
                  <Campo id="f-cobro" etiqueta="Se cobra" className="col-md-3">
                    <select id="f-cobro" className="form-select" value={d.tipo_cobro} onChange={set("tipo_cobro")}>
                      {(catalogos?.tipos_cobro || []).map((t) => <option key={t.valor} value={t.valor}>{t.nombre}</option>)}
                    </select>
                  </Campo>
                  {d.tipo_cobro === "POR_UNIDAD" && (
                    <Campo id="f-cant" etiqueta="Cantidad máxima *" error={errores.cantidad_maxima} className="col-md-3">
                      <input id="f-cant" type="number" min={1} className={`form-control ${err("cantidad_maxima")}`} value={d.cantidad_maxima ?? ""} onChange={set("cantidad_maxima")} />
                    </Campo>
                  )}
                  <fieldset className="col-12">
                    <legend className="form-label">Disponible para</legend>
                    {emp.modalidades.map((m) => (
                      <div className="form-check form-check-inline" key={m.id}>
                        <input id={`f-mod-${m.id}`} type="checkbox" className="form-check-input" checked={d.modalidades.includes(m.id)}
                          onChange={(e) => setForm({ ...form, datos: { ...d, modalidades: e.target.checked ? [...d.modalidades, m.id] : d.modalidades.filter((x) => x !== m.id) } })} />
                        <label htmlFor={`f-mod-${m.id}`} className="form-check-label">{m.nombre}</label>
                      </div>
                    ))}
                    {errores.modalidades && <div className="invalid-feedback d-block">{errores.modalidades}</div>}
                  </fieldset>
                </>
              )}
              <Campo id="f-desc" etiqueta="Descripción" className="col-12">
                <textarea id="f-desc" rows={2} className="form-control" value={d.descripcion} onChange={set("descripcion")} />
              </Campo>
            </div>
            <div className="d-flex gap-2 mt-3">
              <button type="submit" className="btn btn-primary" disabled={ocupado}>{ocupado ? "Guardando…" : "Guardar y publicar"}</button>
              <button type="button" className="btn btn-outline-secondary" onClick={() => setForm(null)}>Cancelar</button>
            </div>
          </div>
        </form>
      )}

      <section aria-labelledby="t-mod" className="mb-5">
        <div className="d-flex justify-content-between align-items-center mb-2">
          <h2 id="t-mod" className="h4 mb-0">Modalidades</h2>
          <button type="button" className="btn btn-accion" onClick={() => abrir("modalidad")}>+ Nueva modalidad</button>
        </div>
        <div className="table-responsive">
          <table className="table align-middle">
            <thead><tr><th scope="col">Nombre</th><th scope="col">Precio</th><th scope="col">Personas</th><th scope="col">Estado</th><th scope="col"><span className="visually-hidden">Acciones</span></th></tr></thead>
            <tbody>
              {emp.modalidades.map((m) => (
                <tr key={m.id} className={m.activo ? "" : "text-body-secondary"}>
                  <td>{m.nombre}</td>
                  <td>{formatoCLP(m.precio)} <span className="small">{m.tipo_precio_nombre}</span></td>
                  <td>{m.capacidad_minima}–{m.capacidad_maxima ?? "?"}</td>
                  <td><Icono nombre={m.activo ? "check-circle" : "pause-circle"} className="me-1" />{m.activo ? "Activa" : "Inactiva"}</td>
                  <td className="text-end text-nowrap">
                    <button type="button" className="btn btn-sm btn-outline-primary me-1" onClick={() => abrir("modalidad", m)}>Editar</button>
                    <button type="button" className="btn btn-sm btn-outline-secondary me-1" onClick={() => alternarActivo("modalidad", m)}>{m.activo ? "Desactivar" : "Activar"}</button>
                    <button type="button" className="btn btn-sm btn-link text-danger" onClick={() => setEliminar({ tipo: "modalidad", x: m })} aria-label={`Eliminar ${m.nombre}`}>Eliminar</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section aria-labelledby="t-adi">
        <div className="d-flex justify-content-between align-items-center mb-2">
          <h2 id="t-adi" className="h4 mb-0">Servicios adicionales</h2>
          <button type="button" className="btn btn-accion" onClick={() => abrir("adicional")} disabled={!emp.modalidades.length}>+ Nuevo adicional</button>
        </div>
        {!emp.adicionales.length ? <p className="text-body-secondary">No ofreces servicios adicionales.</p> : (
          <div className="table-responsive">
            <table className="table align-middle">
              <thead><tr><th scope="col">Nombre</th><th scope="col">Precio</th><th scope="col">Para</th><th scope="col">Estado</th><th scope="col"><span className="visually-hidden">Acciones</span></th></tr></thead>
              <tbody>
                {emp.adicionales.map((a) => (
                  <tr key={a.id} className={a.activo ? "" : "text-body-secondary"}>
                    <td>{a.nombre}</td>
                    <td>{formatoCLP(a.precio)} <span className="small">{a.tipo_cobro_nombre}</span></td>
                    <td className="small">{a.modalidades.length === emp.modalidades.length ? "Todas" : emp.modalidades.filter((m) => a.modalidades.includes(m.id)).map((m) => m.nombre).join(", ") || "Ninguna"}</td>
                    <td><Icono nombre={a.activo ? "check-circle" : "pause-circle"} className="me-1" />{a.activo ? "Activo" : "Inactivo"}</td>
                    <td className="text-end text-nowrap">
                      <button type="button" className="btn btn-sm btn-outline-primary me-1" onClick={() => abrir("adicional", a)}>Editar</button>
                      <button type="button" className="btn btn-sm btn-outline-secondary me-1" onClick={() => alternarActivo("adicional", a)}>{a.activo ? "Desactivar" : "Activar"}</button>
                      <button type="button" className="btn btn-sm btn-link text-danger" onClick={() => setEliminar({ tipo: "adicional", x: a })} aria-label={`Eliminar ${a.nombre}`}>Eliminar</button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      <ModalConfirmacion abierto={!!eliminar} titulo={`¿Eliminar ${eliminar?.x.nombre}?`} textoConfirmar="Eliminar" peligro ocupado={ocupado}
        onCancelar={() => setEliminar(null)} onConfirmar={confirmarEliminar}>
        Si ya tiene reservas no se podrá eliminar: en ese caso, desactívalo para dejar de ofrecerlo.
      </ModalConfirmacion>
    </>
  );
}
