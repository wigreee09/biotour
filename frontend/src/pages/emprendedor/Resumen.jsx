import { useEffect, useState } from "react";
import { Link } from "react-router";
import Alerta from "../../components/comunes/Alerta";
import Cargando from "../../components/comunes/Cargando";
import Calificacion from "../../components/viajero/Calificacion";
import useAuth from "../../hooks/useAuth";
import { resumen } from "../../services/emprendedorService";
import { formatoFecha, mensajeError } from "../../utils/formato";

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

export default function Resumen() {
  const { usuario } = useAuth();
  const [datos, setDatos] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => { resumen().then(setDatos).catch((e) => setError(mensajeError(e))); }, []);

  if (error) return <Alerta>{error}</Alerta>;
  if (!datos) return <Cargando />;

  return (
    <>
      <h1>Hola, {usuario.nombre.split(" ")[0]}</h1>
      <p className="lead">Esto es lo que necesita tu atención hoy.</p>

      {datos.pendientes_atrasadas > 0 && (
        <Alerta tipo="warning">
          Tienes {datos.pendientes_atrasadas} solicitud(es) con más de 48 horas sin respuesta.{" "}
          <Link to="/emprendedor/solicitudes">Respóndelas ahora</Link>: el viajero está esperando.
        </Alerta>
      )}

      <div className="row g-3 mb-4">
        <div className="col-sm-6 col-lg-4"><Indicador valor={datos.pendientes} texto="Solicitudes por aprobar" a="/emprendedor/solicitudes" alerta={datos.pendientes > 0} /></div>
        <div className="col-sm-6 col-lg-4"><Indicador valor={datos.reembolsos_pendientes} texto="Solicitudes de cancelación" a="/emprendedor/solicitudes?vista=cancelaciones" alerta={datos.reembolsos_pendientes > 0} /></div>
        <div className="col-sm-6 col-lg-4"><Indicador valor={datos.cambios_pendientes} texto="Cambios en revisión" a="/emprendedor/emprendimiento" /></div>
      </div>

      <div className="row g-4">
        <section className="col-lg-8" aria-labelledby="t-estado">
          <h2 id="t-estado" className="h4">Tu estado en BioTour</h2>
          {datos.emprendimientos.map((e) => (
            <div key={e.id} className="card mb-2">
              <div className="card-body">
                <p className="fw-semibold mb-1">{e.nombre}</p>
                <Calificacion calificacion={e.calificacion} />
                <p className="small mb-0 mt-1">Publicación: {e.estado_nombre} · Permanencia: {e.permanencia}</p>
              </div>
            </div>
          ))}
          {datos.suscripcion && (
            <p className="small">
              Plan {datos.suscripcion.plan} · {datos.suscripcion.estado_nombre} · vence el{" "}
              {formatoFecha(datos.suscripcion.proximo_vencimiento)}. <Link to="/emprendedor/plan">Ver plan</Link>
            </p>
          )}
        </section>
      </div>
    </>
  );
}
