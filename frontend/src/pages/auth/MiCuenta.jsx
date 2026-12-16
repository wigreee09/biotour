import { useState } from "react";
import { Navigate } from "react-router";
import Alerta from "../../components/comunes/Alerta";
import useAuth from "../../hooks/useAuth";
import { actualizarMe } from "../../services/authService";
import { mensajeError } from "../../utils/formato";

export default function MiCuenta() {
  const { usuario, setUsuario } = useAuth();
  if (usuario.rol === "VIAJERO") return <Navigate to="/perfil" replace />;
  return <FormularioCuenta usuario={usuario} setUsuario={setUsuario} />;
}

function FormularioCuenta({ usuario, setUsuario }) {
  const [form, setForm] = useState({ nombre: usuario.nombre, telefono: usuario.telefono || "" });
  const [mensaje, setMensaje] = useState(null);
  const [error, setError] = useState(null);

  async function guardar(e) {
    e.preventDefault();
    setMensaje(null);
    setError(null);
    try {
      setUsuario(await actualizarMe(form));
      setMensaje("Datos actualizados.");
    } catch (err) {
      setError(mensajeError(err));
    }
  }

  return (
    <main className="container py-5" style={{ maxWidth: 720 }}>
      <h1>Mi cuenta</h1>
      <Alerta tipo="success">{mensaje}</Alerta>
      <Alerta>{error}</Alerta>
      <form className="card card-body mb-4" onSubmit={guardar}>
        <p className="mb-2"><strong>Correo:</strong> {usuario.email}</p>
        <div className="mb-3">
          <label htmlFor="nombre" className="form-label">Nombre</label>
          <input id="nombre" className="form-control" value={form.nombre} onChange={(e) => setForm({ ...form, nombre: e.target.value })} />
        </div>
        <div className="mb-3">
          <label htmlFor="telefono" className="form-label">Teléfono</label>
          <input id="telefono" className="form-control" value={form.telefono} onChange={(e) => setForm({ ...form, telefono: e.target.value })} />
        </div>
        <button type="submit" className="btn btn-primary align-self-start">Guardar</button>
      </form>
    </main>
  );
}
