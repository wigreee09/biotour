import { Link } from "react-router";

export default function NoEncontrado() {
  return (
    <main className="container py-5 text-center">
      <h1>Página no encontrada</h1>
      <p>La dirección que buscas no existe.</p>
      <Link to="/" className="btn btn-primary">Volver al inicio</Link>
    </main>
  );
}
