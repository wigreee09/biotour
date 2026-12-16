import { useEffect, useMemo, useState } from "react";
import { useNavigate, useParams, useSearchParams } from "react-router";
import Alerta from "../../components/comunes/Alerta";
import Cargando from "../../components/comunes/Cargando";
import Calificacion from "../../components/viajero/Calificacion";
import ListaResenas from "../../components/viajero/ListaResenas";
import PoliticaCancelacion from "../../components/viajero/PoliticaCancelacion";
import ResumenTotal from "../../components/viajero/ResumenTotal";
import SelectorAdicionales from "../../components/viajero/SelectorAdicionales";
import useAuth from "../../hooks/useAuth";
import { obtenerDisponibilidad, obtenerEmprendimiento, obtenerEvaluaciones } from "../../services/catalogoService";
import { cotizar } from "../../services/reservasService";
import { CRITERIOS } from "../../utils/estados";
import { formatoCLP, formatoFecha, formatoPromedio, hoyISO, mensajeError } from "../../utils/formato";
import Icono from "../../components/comunes/Icono";

function Bloque({ titulo, texto }) {
  if (!texto) return null;
  return (
    <div className="mb-3">
      <h3 className="h6 mb-1">{titulo}</h3>
      <p className="mb-0" style={{ whiteSpace: "pre-line" }}>{texto}</p>
    </div>
  );
}

export default function FichaEmprendimiento() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const modalidadPedida = Number(params.get("modalidad")); // botón "Reservar" de la ficha del Portal
  const { usuario } = useAuth();
  const [emp, setEmp] = useState(null);
  const [error, setError] = useState(null);
  const [resenas, setResenas] = useState([]);
  const [modalidadId, setModalidadId] = useState(null);
  const [reserva, setReserva] = useState({ fecha_inicio: "", fecha_fin: "", personas: 2, adicionales: {} });
  const [noDisponibles, setNoDisponibles] = useState([]);
  const [cotizacion, setCotizacion] = useState(null);
  const [errorCot, setErrorCot] = useState(null);

  const elegir = (m) => {
    setModalidadId(m.id);
    setReserva((r) => ({ ...r, personas: Math.min(Math.max(r.personas, m.capacidad_minima), m.capacidad_maxima), adicionales: {} }));
    setTimeout(() => document.getElementById("panel-reserva")?.scrollIntoView({ behavior: "smooth" }), 50);
  };

  useEffect(() => {
    obtenerEmprendimiento(id).then((e) => {
      setEmp(e);
      const pedida = e.modalidades.find((m) => m.id === modalidadPedida);
      if (pedida) elegir(pedida);
    }).catch((err) => setError(mensajeError(err, "No encontramos este emprendimiento.")));
    obtenerEvaluaciones(id).then((d) => setResenas(d.results)).catch(() => {});
  }, [id, modalidadPedida]);

  const modalidad = emp?.modalidades.find((m) => m.id === modalidadId);
  const esAlojamiento = emp?.tipo === "ALOJAMIENTO";
  const adicionalesCompatibles = useMemo(
    () => (emp && modalidad ? emp.adicionales.filter((a) => a.modalidades.includes(modalidad.id)) : []),
    [emp, modalidad],
  );

  useEffect(() => {
    if (!modalidadId) return;
    obtenerDisponibilidad(modalidadId, hoyISO(), hoyISO(120)).then((d) => setNoDisponibles(d.no_disponibles)).catch(() => {});
  }, [modalidadId]);

  // Total en vivo: el backend calcula (RF-11, CP-10).
  const listo = modalidad && reserva.fecha_inicio && (!esAlojamiento || reserva.fecha_fin) && reserva.personas;
  useEffect(() => {
    if (!listo) {
      setCotizacion(null);
      setErrorCot(null);
      return;
    }
    let vigente = true;
    const t = setTimeout(() => {
      cotizar({ modalidadId: modalidad.id, fechaInicio: reserva.fecha_inicio, fechaFin: reserva.fecha_fin,
        personas: reserva.personas, adicionales: reserva.adicionales })
        .then((c) => { if (vigente) { setCotizacion(c); setErrorCot(c.disponible ? null : "Esas fechas no están disponibles para esta modalidad."); } })
        .catch((err) => {
          if (!vigente) return;
          setCotizacion(null);
          const det = err.response?.data?.detalle;
          setErrorCot(det ? Object.values(det).flat().join(" ") : mensajeError(err));
        });
    }, 300);
    return () => { vigente = false; clearTimeout(t); };
  }, [listo, modalidad, reserva]);

  if (error) return <main className="container py-5"><Alerta>{error}</Alerta></main>;
  if (!emp) return <Cargando />;

  const solicitar = () => {
    const params = new URLSearchParams({
      emp: emp.id, fecha_inicio: reserva.fecha_inicio, personas: reserva.personas,
      ...(esAlojamiento ? { fecha_fin: reserva.fecha_fin } : {}),
      adicionales: Object.entries(reserva.adicionales).filter(([, c]) => c > 0).map(([i, c]) => `${i}:${c}`).join(","),
    });
    const destino = `/reservar/${modalidad.id}?${params}`;
    if (!usuario) navigate("/login", { state: { desde: destino } });
    else navigate(destino);
  };

  const portada = emp.fotos[0];
  return (
    <main className="container py-4">
      <nav aria-label="Ruta" className="small mb-2"><a href="/app/explorar" onClick={(e) => { e.preventDefault(); navigate(-1); }}><Icono nombre="arrow-left" className="me-1" />Volver</a></nav>
      <header className="mb-3">
        <span className="bt-chip">{emp.categoria_nombre}</span>
        <h1 className="mt-2 mb-1">{emp.nombre}</h1>
        <p className="mb-1">{emp.comuna_nombre}{emp.sector ? ` · ${emp.sector}` : ""}</p>
        <Calificacion calificacion={emp.calificacion} compacta />
      </header>

      <div className="bt-galeria mb-4">
        {portada && <img src={portada.url} alt={portada.texto_alternativo} className="principal" />}
        {emp.fotos.slice(1, 3).map((f) => <img key={f.id} src={f.url} alt={f.texto_alternativo} />)}
      </div>

      <div className="row g-4">
        <div className="col-lg-7">
          <section className="mb-4">
            <p style={{ whiteSpace: "pre-line" }}>{emp.descripcion}</p>
            {emp.actividades.length > 0 && (
              <p className="d-flex flex-wrap gap-2">{emp.actividades.map((a) => <span key={a} className="bt-chip suave">{a}</span>)}</p>
            )}
            {emp.accesible && <p className="small"><Icono nombre="universal-access" className="me-1" />Accesible{emp.accesibilidad_detalle ? `: ${emp.accesibilidad_detalle}` : ""}</p>}
            <div className="alert bt-aviso small" role="note">
              <Icono nombre="geo-alt" className="me-1" />La ubicación exacta y los datos de contacto se comparten cuando el emprendedor confirma tu reserva.
            </div>
          </section>

          <section className="mb-4" aria-labelledby="titulo-modalidades">
            <h2 id="titulo-modalidades" className="h3">Elige tu {esAlojamiento ? "alojamiento" : "experiencia"}</h2>
            <div className="row g-3">
              {emp.modalidades.map((m) => (
                <div key={m.id} className="col-sm-6">
                  <article className={`card h-100 bt-modalidad ${m.id === modalidadId ? "elegida" : ""}`}>
                    {m.fotos[0] && <img src={m.fotos[0].url} alt={m.fotos[0].texto_alternativo} className="card-img-top" loading="lazy" />}
                    <div className="card-body d-flex flex-column">
                      <h3 className="h5">{m.nombre}</h3>
                      <p className="small mb-2">{m.descripcion}</p>
                      <ul className="small list-unstyled mb-2">
                        <li><Icono nombre="people" className="me-1" />{m.capacidad_minima === m.capacidad_maxima ? m.capacidad_maxima : `${m.capacidad_minima} a ${m.capacidad_maxima}`} personas</li>
                        {m.duracion_minutos && <li><Icono nombre="clock" className="me-1" />{m.duracion_minutos} minutos{m.hora_inicio ? ` · inicio ${m.hora_inicio.slice(0, 5)}` : ""}</li>}
                      </ul>
                      <p className="mt-auto mb-2"><strong className="bt-precio">{formatoCLP(m.precio)}</strong> <span className="small">{m.tipo_precio_nombre}</span></p>
                      <button type="button" className={`btn ${m.id === modalidadId ? "btn-primary" : "btn-outline-primary"}`}
                        aria-pressed={m.id === modalidadId} onClick={() => elegir(m)}>
                        {m.id === modalidadId ? "Seleccionada" : "Elegir"}
                      </button>
                    </div>
                  </article>
                </div>
              ))}
            </div>
          </section>

          <section className="mb-4">
            <h2 className="h3">Detalles</h2>
            {esAlojamiento && <Bloque titulo="Horarios" texto={`Ingreso desde las ${emp.hora_ingreso.slice(0, 5)} · Salida hasta las ${emp.hora_salida.slice(0, 5)}`} />}
            <Bloque titulo="Incluye" texto={emp.incluye} />
            <Bloque titulo="No incluye" texto={emp.no_incluye} />
            <Bloque titulo="Restricciones" texto={emp.restricciones} />
            <Bloque titulo="Requisitos para participar" texto={emp.requisitos_participacion} />
            <Bloque titulo="Seguridad" texto={emp.condiciones_seguridad} />
            <Bloque titulo="Normas" texto={emp.normas} />
          </section>

          <section className="mb-4 card card-body"><PoliticaCancelacion politica={emp.politica} /></section>

          <section className="mb-4" aria-labelledby="titulo-calif">
            <h2 id="titulo-calif" className="h3">Calificaciones</h2>
            {emp.calificacion.cantidad ? (
              <>
                <p className="fs-5"><Calificacion calificacion={emp.calificacion} compacta /></p>
                <ul className="list-unstyled row small">
                  {CRITERIOS.filter((c) => emp.calificacion.criterios[c.campo] != null).map((c) => (
                    <li key={c.campo} className="col-sm-6 mb-1">{c.nombre}: <strong>{formatoPromedio(emp.calificacion.criterios[c.campo])}</strong></li>
                  ))}
                </ul>
                <ListaResenas resenas={resenas} />
              </>
            ) : <Calificacion calificacion={emp.calificacion} />}
          </section>
        </div>

        <aside className="col-lg-5">
          <div id="panel-reserva" className="card card-body bt-panel-reserva">
            <h2 className="h4">Solicita tu reserva</h2>
            {!modalidad ? (
              <p className="mb-0">Elige una opción para ver la disponibilidad y el total.</p>
            ) : (
              <>
                <p className="mb-3"><strong>{modalidad.nombre}</strong> · {formatoCLP(modalidad.precio)} {modalidad.tipo_precio_nombre}</p>
                <div className="row g-2 mb-2">
                  <div className={esAlojamiento ? "col-6" : "col-12"}>
                    <label htmlFor="r-inicio" className="form-label">{esAlojamiento ? "Llegada" : "Fecha"}</label>
                    <input id="r-inicio" type="date" className="form-control" min={hoyISO()} max={hoyISO(365)} value={reserva.fecha_inicio}
                      onChange={(e) => setReserva({ ...reserva, fecha_inicio: e.target.value })} />
                  </div>
                  {esAlojamiento && (
                    <div className="col-6">
                      <label htmlFor="r-fin" className="form-label">Salida</label>
                      <input id="r-fin" type="date" className="form-control" min={reserva.fecha_inicio || hoyISO(1)} value={reserva.fecha_fin}
                        onChange={(e) => setReserva({ ...reserva, fecha_fin: e.target.value })} />
                    </div>
                  )}
                </div>
                {noDisponibles.length > 0 && (
                  <p className="small text-body-secondary">
                    Fechas no disponibles próximamente: {noDisponibles.slice(0, 8).map(formatoFecha).join(", ")}{noDisponibles.length > 8 ? "…" : ""}
                  </p>
                )}
                <div className="mb-3">
                  <label htmlFor="r-personas" className="form-label">Personas</label>
                  <input id="r-personas" type="number" className="form-control" min={modalidad.capacidad_minima} max={modalidad.capacidad_maxima}
                    value={reserva.personas} onChange={(e) => setReserva({ ...reserva, personas: Number(e.target.value) })} />
                </div>
                <SelectorAdicionales adicionales={adicionalesCompatibles} seleccion={reserva.adicionales}
                  onChange={(adicionales) => setReserva({ ...reserva, adicionales })} />
                <Alerta tipo="warning" className="small mt-2">{errorCot}</Alerta>
                {cotizacion?.disponible && <ResumenTotal modalidad={modalidad} cotizacion={cotizacion} personas={reserva.personas} />}
                <button type="button" className="btn btn-accion w-100 mt-3" disabled={!cotizacion || !cotizacion.disponible} onClick={solicitar}>
                  Solicitar reserva
                </button>
                <p className="small text-body-secondary mt-2 mb-0">No pagarás ahora. El emprendedor debe confirmar tu solicitud.</p>
              </>
            )}
          </div>
        </aside>
      </div>
    </main>
  );
}
