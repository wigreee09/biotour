import { Link } from "react-router";

export default function Footer() {
  return (
    <footer className="bt-footer py-4 mt-auto">
      <div className="container small d-flex flex-column flex-md-row gap-2 justify-content-between">
        <span>BioTour · Turismo sustentable en la Región del Biobío</span>
        <nav aria-label="Legal" className="d-flex gap-3 flex-wrap">
          <Link to="/terminos/viajeros">Términos para viajeros</Link>
          <Link to="/terminos/prestadores">Términos para prestadores</Link>
          <Link to="/privacidad">Privacidad</Link>
        </nav>
      </div>
    </footer>
  );
}
