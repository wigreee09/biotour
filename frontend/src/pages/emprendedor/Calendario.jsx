import { addMonths, format, getDay, parseISO } from "date-fns";
import { es } from "date-fns/locale";
import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router";
import Alerta from "../../components/comunes/Alerta";
import Cargando from "../../components/comunes/Cargando";
import usePanel from "../../hooks/usePanel";
import { bloquear, calendarioMes, habilitar } from "../../services/emprendedorService";
import { mensajeError } from "../../utils/formato";
import Icono from "../../components/comunes/Icono";

const SEMANA = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"];
const LEYENDA = {
  LIBRE: { texto: "Disponible", clase: "libre" },
  BLOQUEADA: { texto: "Bloqueado por ti", clase: "bloqueada" },
  RESERVADA: { texto: "Reservado", clase: "reservada" },
};

function describir(d) {
  let t = LEYENDA[d.estado].texto;
  if (d.reserva) t += ` (${d.reserva.codigo}, ${d.reserva.viajero})`;
  if (d.pendientes) t += `, ${d.pendientes} solicitud(es) pendiente(s)`;
  if (d.pasado) t += ", día pasado";
  return t;
}

/** Calendario por modalidad (sección 7.15 H): seleccionar días y bloquear / habilitar. */
export default function Calendario() {
  const { emp } = usePanel();
  const activas = emp.modalidades;
  const [modalidadId, setModalidadId] = useState(activas[0]?.id);
  const [mes, setMes] = useState(() => format(new Date(), "yyyy-MM"));
  const [datos, setDatos] = useState(null);
  const [seleccion, setSeleccion] = useState(new Set());
  const [error, setError] = useState("");
  const [mensaje, setMensaje] = useState("");
  const [ocupado, setOcupado] = useState(false);

  const cargar = useCallback(() => {
    if (!modalidadId) return;
    setDatos(null);
    calendarioMes(modalidadId, mes).then(setDatos).catch((e) => setError(mensajeError(e)));
  }, [modalidadId, mes]);

  useEffect(() => { cargar(); setSeleccion(new Set()); }, [cargar]);

  if (!activas.length) {
    return <Alerta tipo="info">Primero crea una modalidad en <Link to="/emprendedor/modalidades">Modalidades y adicionales</Link>.</Alerta>;
  }

  function alternar(d) {
    if (d.pasado || d.estado === "RESERVADA") return;
    const s = new Set(seleccion);
    if (s.has(d.fecha)) s.delete(d.fecha); else s.add(d.fecha);
    setSeleccion(s);
  }

  async function aplicar(accion) {
    setOcupado(true);
    setError("");
    setMensaje("");
    try {
      const fechas = [...seleccion].sort();
      if (accion === "bloquear") {
        const r = await bloquear(modalidadId, fechas);
        setMensaje(`${r.bloqueados} día(s) bloqueado(s).` + (r.solicitudes_afectadas.length
          ? ` Atención: ${r.solicitudes_afectadas.join(", ")} tiene(n) solicitudes pendientes en esos días; recházalas si no podrás recibirlas.`
          : ""));
      } else {
        const r = await habilitar(modalidadId, fechas);
        setMensaje(`${r.habilitados} día(s) habilitado(s).`);
      }
      setSeleccion(new Set());
      cargar();
    } catch (e) {
      setError(mensajeError(e));
    } finally {
      setOcupado(false);
    }
  }

  const primero = parseISO(`${mes}-01`);
  const huecos = (getDay(primero) + 6) % 7; // semana parte en lunes
  const elegidos = datos?.dias.filter((d) => seleccion.has(d.fecha)) || [];
  const puedeBloquear = elegidos.some((d) => d.estado === "LIBRE");
  const puedeHabilitar = elegidos.some((d) => d.estado === "BLOQUEADA");

  return (
    <>
      <h1>Calendario</h1>
      <p>Marca los días que <strong>no</strong> puedes recibir viajeros. Los días reservados se marcan solos al aprobar una solicitud.</p>
      <div className="d-flex flex-wrap gap-3 align-items-end mb-3">
        <div>
          <label htmlFor="cal-modalidad" className="form-label mb-1">Modalidad</label>
          <select id="cal-modalidad" className="form-select" value={modalidadId} onChange={(e) => setModalidadId(Number(e.target.value))}>
            {activas.map((m) => <option key={m.id} value={m.id}>{m.nombre}{m.activo ? "" : " (inactiva)"}</option>)}
          </select>
        </div>
        <div className="btn-group" role="group" aria-label="Cambiar mes">
          <button type="button" className="btn btn-outline-primary" onClick={() => setMes(format(addMonths(primero, -1), "yyyy-MM"))} aria-label="Mes anterior">‹</button>
          <span className="btn btn-outline-primary disabled text-capitalize bt-mes" aria-live="polite">{format(primero, "MMMM yyyy", { locale: es })}</span>
          <button type="button" className="btn btn-outline-primary" onClick={() => setMes(format(addMonths(primero, 1), "yyyy-MM"))} aria-label="Mes siguiente">›</button>
        </div>
      </div>
      <div aria-live="polite"><Alerta tipo="success">{mensaje}</Alerta></div>
      <Alerta>{error}</Alerta>
      {!datos ? <Cargando /> : (
        <div className="bt-calendario" role="grid" aria-label={`Calendario de ${format(primero, "MMMM yyyy", { locale: es })}`}>
          {SEMANA.map((d) => <div key={d} className="bt-cal-cabecera" role="columnheader">{d}</div>)}
          {Array.from({ length: huecos }, (_, i) => <div key={`h${i}`} aria-hidden="true" />)}
          {datos.dias.map((d) => {
            const sel = seleccion.has(d.fecha);
            const etiqueta = `${format(parseISO(d.fecha), "d 'de' MMMM", { locale: es })}: ${describir(d)}`;
            const pend = d.pendientes > 0 && <span className="pend" aria-hidden="true">{d.pendientes}</span>;
            if (d.estado === "RESERVADA") {
              return (
                <Link key={d.fecha} role="gridcell" to={`/emprendedor/solicitudes/${d.reserva.id}`} aria-label={etiqueta}
                  className={`bt-dia reservada ${d.pasado ? "pasado" : ""}`}>
                  <span className="numero">{Number(d.fecha.slice(8))}</span>
                  <span className="etiqueta">{d.reserva.codigo.slice(-3)}</span>{pend}
                </Link>
              );
            }
            return (
              <button key={d.fecha} type="button" role="gridcell" aria-selected={sel} disabled={d.pasado} aria-label={etiqueta}
                className={`bt-dia ${LEYENDA[d.estado].clase} ${sel ? "seleccionado" : ""} ${d.pasado ? "pasado" : ""}`}
                onClick={() => alternar(d)}>
                <span className="numero">{Number(d.fecha.slice(8))}</span>
                {d.estado === "BLOQUEADA" && <span className="etiqueta" aria-hidden="true"><Icono nombre="x-lg" /></span>}
                {pend}
              </button>
            );
          })}
        </div>
      )}
      <ul className="list-inline small mt-2" aria-label="Leyenda">
        <li className="list-inline-item"><span className="bt-muestra libre" /> Disponible</li>
        <li className="list-inline-item"><span className="bt-muestra bloqueada" /> <Icono nombre="x-lg" /> Bloqueado por ti</li>
        <li className="list-inline-item"><span className="bt-muestra reservada" /> Reservado (código)</li>
        <li className="list-inline-item"><span className="bt-pend-muestra">1</span> Solicitudes pendientes</li>
      </ul>
      <div className="bt-barra-acciones d-flex flex-wrap gap-2 align-items-center">
        <span>{seleccion.size} día(s) seleccionado(s)</span>
        <button type="button" className="btn btn-danger" disabled={!puedeBloquear || ocupado} onClick={() => aplicar("bloquear")}>Bloquear días</button>
        <button type="button" className="btn btn-primary" disabled={!puedeHabilitar || ocupado} onClick={() => aplicar("habilitar")}>Habilitar días</button>
        {seleccion.size > 0 && <button type="button" className="btn btn-link" onClick={() => setSeleccion(new Set())}>Limpiar selección</button>}
      </div>
    </>
  );
}
