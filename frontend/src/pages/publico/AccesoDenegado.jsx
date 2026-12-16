import { Link } from "react-router";

export default function AccesoDenegado() {
  return (
    <main className="container py-5 text-center">
      <h1>Acceso denegado</h1>
      <p>No tienes permiso para ver esta página con tu tipo de cuenta.</p>
      <Link to="/" className="btn btn-primary">Volver al inicio</Link>
    </main>
  );
}
