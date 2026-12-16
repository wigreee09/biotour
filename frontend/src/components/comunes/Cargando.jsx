export default function Cargando({ texto = "Cargando…" }) {
  return (
    <div className="d-flex align-items-center gap-2 py-5 justify-content-center" role="status" aria-live="polite">
      <div className="spinner-border spinner-border-sm text-success" aria-hidden="true" />
      <span>{texto}</span>
    </div>
  );
}
