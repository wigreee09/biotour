/** Ícono de Bootstrap Icons (decorativo: el texto al lado ya dice lo que significa). */
export default function Icono({ nombre, className = "" }) {
  return <i className={`bi bi-${nombre} ${className}`.trim()} aria-hidden="true" />;
}
