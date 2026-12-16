import { useState } from "react";
import { Link, Navigate, useLocation, useNavigate } from "react-router";
import Alerta from "../../components/comunes/Alerta";
import useAuth from "../../hooks/useAuth";
import { aceptarTerminos } from "../../services/authService";
import { mensajeError } from "../../utils/formato";

/** Se muestra la primera vez que el viajero entra a Reservas y cuando cambia la versión de los T&C (sección 3.3). */
export default function AceptarTerminos() {
  const { usuario, setUsuario } = useAuth();
  const navigate = useNavigate();
  const desde = useLocation().state?.desde;
  const [acepta, setAcepta] = useState(false);
  const [error, setError] = useState(null);
  if (!usuario) return <Navigate to="/login" replace />;

  async function enviar() {
    try {
      setUsuario(await aceptarTerminos("viajero", usuario.terminos_version_vigente, { declara_mayor_edad: true }));
      navigate(desde || "/perfil", { replace: true });
    } catch (err) {
      setError(mensajeError(err));
    }
  }

  return (
    <main className="container py-5" style={{ maxWidth: 560 }}>
      <h1>Términos para reservar</h1>
      <p>Para reservar en BioTour debes revisar y aceptar la versión {usuario.terminos_version_vigente} de los términos.</p>
      <Alerta>{error}</Alerta>
      <div className="form-check mb-3">
        <input id="acepta" type="checkbox" className="form-check-input" checked={acepta} onChange={(e) => setAcepta(e.target.checked)} />
        <label htmlFor="acepta" className="form-check-label">
          Soy mayor de 18 años y acepto los <Link to="/terminos/viajeros" target="_blank">Términos y condiciones para viajeros</Link>.
        </label>
      </div>
      <button type="button" className="btn btn-primary" disabled={!acepta} onClick={enviar}>Continuar</button>
    </main>
  );
}
