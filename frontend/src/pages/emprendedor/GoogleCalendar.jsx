import { useEffect, useState } from "react";
import Alerta from "../../components/comunes/Alerta";
import Cargando from "../../components/comunes/Cargando";
import ModalConfirmacion from "../../components/comunes/ModalConfirmacion";
import usePanel from "../../hooks/usePanel";
import { enlaceIcs, regenerarIcs } from "../../services/emprendedorService";
import { mensajeError } from "../../utils/formato";
import Icono from "../../components/comunes/Icono";

/** Enlace ICS para suscribirse desde Google Calendar (sección 9.5, RF-15). */
export default function GoogleCalendar() {
  const { emp } = usePanel();
  const [datos, setDatos] = useState(null);
  const [error, setError] = useState("");
  const [aviso, setAviso] = useState("");
  const [confirmar, setConfirmar] = useState(false);
  const [ocupado, setOcupado] = useState(false);

  useEffect(() => { enlaceIcs(emp.id).then(setDatos).catch((e) => setError(mensajeError(e))); }, [emp.id]);

  async function copiar() {
    try {
      await navigator.clipboard.writeText(datos.url);
      setAviso("Enlace copiado.");
    } catch {
      setAviso("No se pudo copiar automáticamente: selecciona el enlace y cópialo.");
    }
  }

  async function regenerar() {
    setOcupado(true);
    try {
      setDatos(await regenerarIcs(emp.id));
      setAviso("Nuevo enlace generado. El anterior dejó de funcionar: actualízalo en Google Calendar.");
    } catch (e) {
      setError(mensajeError(e));
    } finally {
      setOcupado(false);
      setConfirmar(false);
    }
  }

  if (error) return <Alerta>{error}</Alerta>;
  if (!datos) return <Cargando />;

  return (
    <>
      <h1>Conectar con Google Calendar</h1>
      <p>Ve tus reservas aprobadas y días bloqueados de <strong>{emp.nombre}</strong> en tu Google Calendar, junto a tus otros compromisos.</p>
      <div aria-live="polite"><Alerta tipo="success">{aviso}</Alerta></div>
      <section className="card mb-4" aria-labelledby="t-enlace">
        <div className="card-body">
          <h2 id="t-enlace" className="h5">Tu enlace privado</h2>
          <div className="input-group">
            <label htmlFor="url-ics" className="visually-hidden">Enlace del calendario</label>
            <input id="url-ics" className="form-control font-monospace small" readOnly value={datos.url} onFocus={(e) => e.target.select()} />
            <button type="button" className="btn btn-primary" onClick={copiar}>Copiar enlace</button>
          </div>
          <p className="small mt-2 mb-0">
            <Icono nombre="lock" className="me-1" />No compartas este enlace. Incluye solo código de reserva, modalidad, cantidad de personas y nombre abreviado del viajero (sin correos ni teléfonos).
          </p>
        </div>
      </section>
      <section className="card mb-4" aria-labelledby="t-pasos">
        <div className="card-body">
          <h2 id="t-pasos" className="h5">Cómo agregarlo (una sola vez)</h2>
          <ol className="mb-0">
            <li>Copia el enlace de arriba.</li>
            <li>Abre <strong>Google Calendar</strong> en un computador.</li>
            <li>En el panel izquierdo, junto a «Otros calendarios», presiona <strong>+</strong> y elige <strong>Desde URL</strong>.</li>
            <li>Pega el enlace y presiona <strong>Agregar calendario</strong>.</li>
          </ol>
          <p className="small text-body-secondary mt-2 mb-0">Google actualiza los calendarios suscritos cada algunas horas: un cambio puede tardar en aparecer. BioTour siempre tiene la información al día.</p>
        </div>
      </section>
      <section aria-labelledby="t-regenerar">
        <h2 id="t-regenerar" className="h5">¿Compartiste el enlace por error?</h2>
        <button type="button" className="btn btn-outline-danger" onClick={() => setConfirmar(true)}>Generar un enlace nuevo</button>
      </section>
      <ModalConfirmacion abierto={confirmar} titulo="¿Generar un enlace nuevo?" textoConfirmar="Generar enlace nuevo" peligro
        ocupado={ocupado} onCancelar={() => setConfirmar(false)} onConfirmar={regenerar}>
        El enlace actual dejará de funcionar de inmediato y tendrás que agregar el nuevo en Google Calendar.
      </ModalConfirmacion>
    </>
  );
}
