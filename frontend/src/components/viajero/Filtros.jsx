import { useState } from "react";
import { hoyISO } from "../../utils/formato";

const CAMPOS = ["q", "comuna", "categoria", "actividad", "personas", "fecha_inicio", "fecha_fin",
  "precio_max", "calificacion_min", "politica", "accesible", "orden"];

/** Filtros del catálogo. Los valores viven en la URL (se pueden compartir). */
export default function Filtros({ catalogos, valores, onAplicar }) {
  const [form, setForm] = useState(() => Object.fromEntries(CAMPOS.map((c) => [c, valores[c] || ""])));
  const cambiar = (e) => {
    const { name, value, type, checked } = e.target;
    setForm({ ...form, [name]: type === "checkbox" ? (checked ? "1" : "") : value });
  };
  const enviar = (e) => {
    e.preventDefault();
    onAplicar(form);
  };
  const limpiar = () => {
    const vacio = Object.fromEntries(CAMPOS.map((c) => [c, ""]));
    setForm(vacio);
    onAplicar(vacio);
  };

  return (
    <form className="bt-filtros card card-body" onSubmit={enviar} aria-label="Filtros de búsqueda">
      <div className="mb-3">
        <label htmlFor="f-q" className="form-label">Buscar</label>
        <input id="f-q" name="q" className="form-control" placeholder="Cabaña, río, canopy…" value={form.q} onChange={cambiar} />
      </div>
      <div className="mb-3">
        <label htmlFor="f-comuna" className="form-label">Comuna</label>
        <select id="f-comuna" name="comuna" className="form-select" value={form.comuna} onChange={cambiar}>
          <option value="">Todas</option>
          {catalogos?.comunas.map((c) => <option key={c.valor} value={c.valor}>{c.nombre}</option>)}
        </select>
      </div>
      <div className="mb-3">
        <label htmlFor="f-categoria" className="form-label">Tipo de experiencia</label>
        <select id="f-categoria" name="categoria" className="form-select" value={form.categoria} onChange={cambiar}>
          <option value="">Todas</option>
          {catalogos?.categorias.map((c) => <option key={c.valor} value={c.valor}>{c.nombre}</option>)}
        </select>
      </div>
      <div className="mb-3">
        <label htmlFor="f-actividad" className="form-label">Actividad</label>
        <select id="f-actividad" name="actividad" className="form-select" value={form.actividad} onChange={cambiar}>
          <option value="">Todas</option>
          {catalogos?.actividades.map((a) => <option key={a.valor} value={a.valor}>{a.nombre}</option>)}
        </select>
      </div>
      <div className="row g-2 mb-3">
        <div className="col-6">
          <label htmlFor="f-inicio" className="form-label">Desde</label>
          <input id="f-inicio" type="date" name="fecha_inicio" min={hoyISO()} className="form-control" value={form.fecha_inicio} onChange={cambiar} />
        </div>
        <div className="col-6">
          <label htmlFor="f-fin" className="form-label">Hasta</label>
          <input id="f-fin" type="date" name="fecha_fin" min={form.fecha_inicio || hoyISO()} className="form-control" value={form.fecha_fin} onChange={cambiar} />
        </div>
      </div>
      <div className="row g-2 mb-3">
        <div className="col-6">
          <label htmlFor="f-personas" className="form-label">Personas</label>
          <input id="f-personas" type="number" min="1" max="30" name="personas" className="form-control" value={form.personas} onChange={cambiar} />
        </div>
        <div className="col-6">
          <label htmlFor="f-precio" className="form-label">Precio máx.</label>
          <input id="f-precio" type="number" min="0" step="1000" name="precio_max" className="form-control" value={form.precio_max} onChange={cambiar} />
        </div>
      </div>
      <div className="mb-3">
        <label htmlFor="f-calif" className="form-label">Calificación mínima</label>
        <select id="f-calif" name="calificacion_min" className="form-select" value={form.calificacion_min} onChange={cambiar}>
          <option value="">Cualquiera</option>
          <option value="4.5">4,5 o más (Excelente)</option>
          <option value="4">4,0 o más</option>
          <option value="3">3,0 o más</option>
        </select>
      </div>
      <div className="mb-3">
        <label htmlFor="f-politica" className="form-label">Política de cancelación</label>
        <select id="f-politica" name="politica" className="form-select" value={form.politica} onChange={cambiar}>
          <option value="">Cualquiera</option>
          {catalogos?.politicas.map((p) => <option key={p.valor} value={p.valor}>{p.nombre}</option>)}
        </select>
      </div>
      <div className="form-check mb-3">
        <input id="f-accesible" type="checkbox" name="accesible" className="form-check-input" checked={form.accesible === "1"} onChange={cambiar} />
        <label htmlFor="f-accesible" className="form-check-label">Accesible</label>
      </div>
      <div className="d-grid gap-2">
        <button type="submit" className="btn btn-primary">Aplicar filtros</button>
        <button type="button" className="btn btn-link" onClick={limpiar}>Limpiar</button>
      </div>
    </form>
  );
}
