import { useState } from "react";
import { Link, Navigate, useNavigate } from "react-router";
import Alerta from "../../components/comunes/Alerta";
import useAuth from "../../hooks/useAuth";
import { aceptarCompromisoCalidad, aceptarTerminos, cambiarPassword } from "../../services/authService";
import { tokens } from "../../services/tokens";
import { erroresPorCampo, mensajeError } from "../../utils/formato";
import { RECURSOS } from "../../utils/rutas";

const RANGOS = [
  ["4,5 a 5,0", "Excelente", "Activo destacado"],
  ["4,0 a 4,4", "Muy bueno", "Activo"],
  ["3,0 a 3,9", "Bueno", "En observación"],
  ["Menos de 3,0 (con 5 o más evaluaciones)", "Regular / Deficiente", "Suspendido"],
];

/** Primer ingreso del prestador: contraseña → T&C de prestadores → Compromiso con la calidad (CP-06). */
export default function BienvenidaPrestador() {
  const { usuario, setUsuario } = useAuth();
  const navigate = useNavigate();
  const [pass, setPass] = useState({ actual: "", nueva: "", nueva2: "" });
  const [acepta, setAcepta] = useState(false);
  const [errores, setErrores] = useState({});
  const [error, setError] = useState(null);
  if (!usuario) return <Navigate to="/login" replace />;
  if (usuario.rol !== "EMPRENDEDOR") return <Navigate to="/" replace />;

  const paso = usuario.debe_cambiar_password ? 1 : usuario.requiere_aceptar_terminos ? 2 : usuario.requiere_compromiso_calidad ? 3 : 4;
  if (paso === 4) return <Navigate to="/emprendedor" replace />;

  async function ejecutar(fn) {
    setError(null);
    setErrores({});
    try {
      await fn();
      setAcepta(false);
    } catch (err) {
      setErrores(erroresPorCampo(err));
      setError(mensajeError(err));
    }
  }

  const guardarPassword = (e) => {
    e.preventDefault();
    ejecutar(async () => {
      const datos = await cambiarPassword(pass);
      tokens.setAccess(datos.access);
      tokens.setRefresh(datos.refresh);
      setUsuario(datos.usuario);
    });
  };
  const aceptarTyC = () => ejecutar(async () => setUsuario(await aceptarTerminos("prestador", usuario.terminos_version_vigente)));
  const aceptarCalidad = () => ejecutar(async () => {
    setUsuario(await aceptarCompromisoCalidad());
    navigate("/emprendedor", { replace: true });
  });

  return (
    <main className="container py-5" style={{ maxWidth: 720 }}>
      <h1>Bienvenido/a a BioTour, {usuario.nombre.split(" ")[0]}</h1>
      <ol className="bt-pasos list-unstyled d-flex gap-3 flex-wrap my-4" aria-label="Pasos del primer ingreso">
        {["Cambia tu contraseña", "Términos para prestadores", "Compromiso con la calidad"].map((t, i) => (
          <li key={t} className={`bt-paso ${paso === i + 1 ? "actual" : paso > i + 1 ? "hecho" : ""}`} aria-current={paso === i + 1 ? "step" : undefined}>
            <span className="num">{String(i + 1).padStart(2, "0")}</span> {t}
          </li>
        ))}
      </ol>
      <Alerta>{error}</Alerta>

      {paso === 1 && (
        <form className="card card-body" onSubmit={guardarPassword}>
          <p>Por seguridad, reemplaza la contraseña temporal que te entregó BioTour.</p>
          {[["actual", "Contraseña temporal", "current-password"], ["nueva", "Nueva contraseña", "new-password"], ["nueva2", "Repite la nueva contraseña", "new-password"]].map(([c, e, ac]) => (
            <div className="mb-3" key={c}>
              <label htmlFor={c} className="form-label">{e}</label>
              <input id={c} type="password" autoComplete={ac} className={`form-control ${errores[c] ? "is-invalid" : ""}`}
                value={pass[c]} onChange={(ev) => setPass({ ...pass, [c]: ev.target.value })} />
              {errores[c] && <div className="invalid-feedback">{errores[c]}</div>}
            </div>
          ))}
          <button type="submit" className="btn btn-primary">Guardar y continuar</button>
        </form>
      )}

      {paso === 2 && (
        <div className="card card-body">
          <p>Lee los <a href={`${RECURSOS}/legal/BioTour_Terminos_y_Condiciones_Prestadores.pdf`} target="_blank" rel="noreferrer">Términos y condiciones para prestadores turísticos (v{usuario.terminos_version_vigente}, PDF)</a>.</p>
          <div className="form-check mb-3">
            <input id="tyc" type="checkbox" className="form-check-input" checked={acepta} onChange={(e) => setAcepta(e.target.checked)} />
            <label htmlFor="tyc" className="form-check-label">He leído y acepto los Términos y condiciones para prestadores.</label>
          </div>
          <button type="button" className="btn btn-primary" disabled={!acepta} onClick={aceptarTyC}>Continuar</button>
        </div>
      )}

      {paso === 3 && (
        <div className="card card-body">
          <h2 className="h4">Compromiso con la calidad</h2>
          <p>En BioTour las calificaciones de los viajeros determinan tu permanencia en la plataforma.</p>
          <div className="table-responsive">
            <table className="table table-sm">
              <thead><tr><th>Promedio</th><th>Rango</th><th>Estado</th></tr></thead>
              <tbody>{RANGOS.map((r) => <tr key={r[0]}>{r.map((c) => <td key={c}>{c}</td>)}</tr>)}</tbody>
            </table>
          </div>
          <p className="small">Si tu promedio baja de 3,0 con al menos 5 evaluaciones, BioTour revisará tu caso y podrá suspender tu suscripción.</p>
          <div className="form-check mb-3">
            <input id="calidad" type="checkbox" className="form-check-input" checked={acepta} onChange={(e) => setAcepta(e.target.checked)} />
            <label htmlFor="calidad" className="form-check-label">
              Declaro haber leído y comprendido los estándares de calidad y las condiciones de permanencia en BioTour.
            </label>
          </div>
          <button type="button" className="btn btn-primary" disabled={!acepta} onClick={aceptarCalidad}>Continuar</button>
        </div>
      )}
      <p className="mt-3 small"><Link to="/terminos/prestadores">Ver términos en la web</Link></p>
    </main>
  );
}
