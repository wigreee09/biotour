import { useCallback, useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router";
import { marcarLeida, marcarTodas, notificaciones } from "../../services/notificacionesService";
import { formatoFecha } from "../../utils/formato";
import Icono from "./Icono";

const INTERVALO_MS = 60000;

/** Campana de notificaciones (sección 9.4): se actualiza cada minuto. */
export default function Campana() {
  const [datos, setDatos] = useState({ no_leidas: 0, resultados: [] });
  const [abierta, setAbierta] = useState(false);
  const ref = useRef(null);
  const navigate = useNavigate();

  const cargar = useCallback(() => {
    notificaciones().then(setDatos).catch(() => {});
  }, []);

  useEffect(() => {
    cargar();
    const t = setInterval(cargar, INTERVALO_MS);
    return () => clearInterval(t);
  }, [cargar]);

  useEffect(() => {
    if (!abierta) return undefined;
    const cerrar = (e) => !ref.current?.contains(e.target) && setAbierta(false);
    document.addEventListener("mousedown", cerrar);
    return () => document.removeEventListener("mousedown", cerrar);
  }, [abierta]);

  async function abrir(n) {
    setAbierta(false);
    if (!n.leida) await marcarLeida(n.id).catch(() => {});
    cargar();
    if (n.enlace) navigate(n.enlace);
  }

  async function todas() {
    await marcarTodas().catch(() => {});
    cargar();
  }

  const n = datos.no_leidas;
  return (
    <div className="bt-campana position-relative" ref={ref} onKeyDown={(e) => e.key === "Escape" && setAbierta(false)}>
      <button type="button" className="btn btn-sm btn-outline-light position-relative" aria-expanded={abierta}
        aria-label={n ? `Notificaciones: ${n} sin leer` : "Notificaciones"} onClick={() => setAbierta(!abierta)}>
        <Icono nombre="bell" />
        {n > 0 && <span className="bt-campana-contador" aria-hidden="true">{n > 9 ? "9+" : n}</span>}
      </button>
      {abierta && (
        <div className="bt-campana-panel card shadow">
          <div className="card-header d-flex justify-content-between align-items-center">
            <strong>Notificaciones</strong>
            {n > 0 && <button type="button" className="btn btn-link btn-sm p-0" onClick={todas}>Marcar todas como leídas</button>}
          </div>
          {datos.resultados.length === 0 ? (
            <p className="p-3 mb-0 text-body-secondary">No tienes notificaciones.</p>
          ) : (
            <ul className="list-unstyled mb-0">
              {datos.resultados.map((x) => (
                <li key={x.id}>
                  <button type="button" className={`bt-notif ${x.leida ? "" : "nueva"}`} onClick={() => abrir(x)}>
                    <span className="fw-semibold d-block">{!x.leida && <span className="visually-hidden">Nueva: </span>}{x.titulo}</span>
                    <span className="small d-block">{x.mensaje}</span>
                    <span className="small text-body-secondary">{formatoFecha(x.creado_en)}</span>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
    </div>
  );
}
