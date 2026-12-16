import { useEffect, useState } from "react";
import { Link, useLocation } from "react-router";
import Alerta from "../../components/comunes/Alerta";
import EstadoBadge from "../../components/comunes/EstadoBadge";
import useAuth from "../../hooks/useAuth";
import { actualizarMe } from "../../services/authService";
import { misEvaluaciones, misReservas } from "../../services/reservasService";
import { erroresPorCampo, formatoRango, mensajeError } from "../../utils/formato";
import Icono from "../../components/comunes/Icono";

function Indicador({ valor, texto, a, alerta }) {
  return (
    <Link to={a} className={`card h-100 text-decoration-none bt-indicador ${alerta ? "alerta" : ""}`}>
      <div className="card-body">
        <p className="display-6 mb-0">{valor ?? "—"}</p>
        <p className="mb-0">{texto}</p>
      </div>
    </Link>
  );
}

/** Perfil del viajero: lo primero que ve al iniciar sesión. */
export default function Perfil() {
  const { usuario, setUsuario } = useAuth();
  const continuar = useLocation().state?.continuar;
  const [resumen, setResumen] = useState(null);
  const [editando, setEditando] = useState(false);
  const [form, setForm] = useState({ nombre: usuario.nombre, telefono: usuario.telefono || "" });
  const [errores, setErrores] = useState({});
  const [aviso, setAviso] = useState({ tipo: "success", texto: "" });

  useEffect(() => {
    Promise.all([misReservas({ estado: "PENDIENTE" }), misReservas({ estado: "ACEPTADA" }),
      misReservas({ estado: "FINALIZADA" }), misEvaluaciones()])
      .then(([pend, acep, fin, evs]) => setResumen({
        pendientes: pend.count,
        proximas: acep.results,
        porEvaluar: fin.results.filter((r) => r.puede_evaluar).length,
        resenas: evs.length,
      }))
      .catch(() => setResumen({ pendientes: null, proximas: [], porEvaluar: null, resenas: null }));
  }, []);

  async function guardar(e) {
    e.preventDefault();
    setErrores({});
    try {
      setUsuario(await actualizarMe(form));
      setAviso({ tipo: "success", texto: "Tus datos se actualizaron." });
      setEditando(false);
    } catch (err) {
      setErrores(erroresPorCampo(err));
      setAviso({ tipo: "danger", texto: mensajeError(err, "Revisa los campos marcados.") });
    }
  }

  return (
    <main id="contenido" className="container py-4">
      <h1 className="mb-1">Hola, {usuario.nombre.split(" ")[0]}</h1>
      <p className="lead">Este es tu perfil de viajero en BioTour.</p>

      {continuar && (
        <div className="alert bt-aviso d-flex flex-wrap justify-content-between align-items-center gap-2" role="status">
          <span><Icono nombre="compass" className="me-1" />Estabas por hacer una reserva.</span>
          <Link to={continuar} className="btn btn-accion">Continuar mi reserva</Link>
        </div>
      )}
      <div aria-live="polite"><Alerta tipo={aviso.tipo}>{aviso.texto}</Alerta></div>

      <div className="row g-3 mb-4">
        <div className="col-6 col-lg-3"><Indicador valor={resumen?.pendientes} texto="Solicitudes esperando respuesta" a="/mis-reservas?estado=PENDIENTE" /></div>
        <div className="col-6 col-lg-3"><Indicador valor={resumen?.proximas.length} texto="Reservas confirmadas" a="/mis-reservas?estado=ACEPTADA" /></div>
        <div className="col-6 col-lg-3"><Indicador valor={resumen?.porEvaluar} texto="Experiencias por evaluar" a="/mis-resenas" alerta={resumen?.porEvaluar > 0} /></div>
        <div className="col-6 col-lg-3"><Indicador valor={resumen?.resenas} texto="Reseñas escritas" a="/mis-resenas" /></div>
      </div>

      <div className="row g-4">
        <section className="col-lg-7" aria-labelledby="t-proximas">
          <div className="d-flex justify-content-between align-items-center mb-2">
            <h2 id="t-proximas" className="h4 mb-0">Tus próximos viajes</h2>
            <Link to="/explorar" className="btn btn-accion btn-sm">Buscar experiencias</Link>
          </div>
          {resumen && !resumen.proximas.length && (
            <p className="text-body-secondary">Aún no tienes reservas confirmadas. ¡Explora alojamientos y experiencias del Biobío!</p>
          )}
          <ul className="list-group">
            {resumen?.proximas.map((r) => (
              <li key={r.id} className="list-group-item d-flex justify-content-between flex-wrap gap-2 align-items-center">
                <span><strong>{r.emprendimiento.nombre}</strong> · {r.modalidad.nombre}<br />
                  <span className="small">{formatoRango(r.fecha_inicio, r.fecha_fin)} · {r.cantidad_personas} pers.</span></span>
                <span className="d-flex gap-2 align-items-center">
                  <EstadoBadge estado={r.estado_visible} texto={r.estado_texto} />
                  <Link to={`/mis-reservas/${r.id}`}>Ver</Link>
                </span>
              </li>
            ))}
          </ul>
        </section>

        <section className="col-lg-5" aria-labelledby="t-datos">
          <div className="card"><div className="card-body">
            <h2 id="t-datos" className="h4">Mis datos</h2>
            {!editando ? (
              <>
                <dl className="mb-3">
                  <dt>Nombre</dt><dd>{usuario.nombre}</dd>
                  <dt>Correo</dt><dd>{usuario.email}</dd>
                  <dt>Teléfono</dt><dd>{usuario.telefono || <span className="text-body-secondary">Sin registrar</span>}</dd>
                </dl>
                <p className="small text-body-secondary">El emprendedor verá tu nombre y, cuando apruebe tu reserva, tu correo para coordinar.</p>
                <button type="button" className="btn btn-outline-primary" onClick={() => setEditando(true)}>Editar mis datos</button>
              </>
            ) : (
              <form onSubmit={guardar} noValidate>
                <div className="mb-3">
                  <label htmlFor="p-nombre" className="form-label">Nombre</label>
                  <input id="p-nombre" className={`form-control ${errores.nombre ? "is-invalid" : ""}`} value={form.nombre}
                    onChange={(e) => setForm({ ...form, nombre: e.target.value })} autoComplete="name" />
                  {errores.nombre && <div className="invalid-feedback">{errores.nombre}</div>}
                </div>
                <div className="mb-3">
                  <label htmlFor="p-telefono" className="form-label">Teléfono</label>
                  <input id="p-telefono" type="tel" className={`form-control ${errores.telefono ? "is-invalid" : ""}`} value={form.telefono}
                    onChange={(e) => setForm({ ...form, telefono: e.target.value })} autoComplete="tel" placeholder="+569…" />
                  {errores.telefono && <div className="invalid-feedback">{errores.telefono}</div>}
                </div>
                <p className="small">El correo no se puede cambiar.</p>
                <div className="d-flex gap-2">
                  <button type="submit" className="btn btn-primary">Guardar</button>
                  <button type="button" className="btn btn-outline-secondary" onClick={() => setEditando(false)}>Cancelar</button>
                </div>
              </form>
            )}
          </div></div>
        </section>
      </div>
    </main>
  );
}
