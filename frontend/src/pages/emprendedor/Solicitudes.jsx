import { useCallback, useEffect, useState } from "react";
import { useSearchParams } from "react-router";
import Alerta from "../../components/comunes/Alerta";
import Cargando from "../../components/comunes/Cargando";
import MensajeVacio from "../../components/comunes/MensajeVacio";
import BotonesReserva from "../../components/emprendedor/BotonesReserva";
import TarjetaCancelacion from "../../components/emprendedor/TarjetaCancelacion";
import TarjetaSolicitud from "../../components/emprendedor/TarjetaSolicitud";
import useAccionesReserva from "../../components/emprendedor/useAccionesReserva";
import usePanel from "../../hooks/usePanel";
import { solicitudes } from "../../services/emprendedorService";
import { mensajeError } from "../../utils/formato";

const VISTAS = [
  { id: "pendientes", api: "pendientes", texto: "Por aprobar", vacio: "No tienes solicitudes por aprobar. ¡Estás al día!" },
  { id: "aprobadas", api: "proximas", texto: "Reservas aprobadas", vacio: "No tienes reservas aprobadas por realizar." },
  { id: "cancelaciones", api: "reembolsos", texto: "Solicitudes de cancelación", vacio: "No tienes solicitudes de cancelación por resolver." },
  { id: "todas", api: "todas", texto: "Historial", vacio: "Aún no recibes solicitudes." },
];

export default function Solicitudes() {
  const { emp } = usePanel();
  const [params, setParams] = useSearchParams();
  const info = VISTAS.find((v) => v.id === params.get("vista")) || VISTAS[0];
  const vista = info.id;
  const [lista, setLista] = useState(null);
  const [error, setError] = useState("");

  const cargar = useCallback(() => {
    setLista(null);
    solicitudes({ vista: info.api, emprendimiento_id: emp.id }).then(setLista).catch((e) => setError(mensajeError(e)));
  }, [info.api, emp.id]);

  useEffect(() => { cargar(); }, [cargar]);
  const { abrir, modal, mensaje } = useAccionesReserva(cargar);

  return (
    <>
      <h1>Solicitudes y reservas</h1>
      <div className="d-flex flex-wrap gap-2 mb-3" role="group" aria-label="Filtrar solicitudes">
        {VISTAS.map((v) => (
          <button key={v.id} type="button" aria-pressed={vista === v.id}
            className={`btn btn-sm ${vista === v.id ? "btn-primary" : "btn-outline-primary"}`}
            onClick={() => setParams({ vista: v.id })}>{v.texto}</button>
        ))}
      </div>
      <div aria-live="polite"><Alerta tipo="success">{mensaje}</Alerta></div>
      <Alerta>{error}</Alerta>
      {vista === "pendientes" && (
        <p className="small text-body-secondary">Responde dentro de 48 horas: las más antiguas aparecen primero.</p>
      )}
      {vista === "cancelaciones" && (
        <p className="small text-body-secondary">
          Reservas que el viajero canceló (o que cancelaste tú). Devuelve el monto que indica la política por transferencia
          y luego confírmalo aquí: el viajero recibirá un aviso.
        </p>
      )}
      {!lista ? <Cargando /> : lista.length === 0 ? <MensajeVacio titulo={info.vacio} /> : lista.map((s) => (
        vista === "cancelaciones"
          ? <TarjetaCancelacion key={s.id} s={s} abrir={abrir} />
          : <TarjetaSolicitud key={s.id} s={s}><BotonesReserva s={s} abrir={abrir} /></TarjetaSolicitud>
      ))}
      {modal}
    </>
  );
}
