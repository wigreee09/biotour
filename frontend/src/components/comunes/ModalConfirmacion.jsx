import { useEffect, useRef } from "react";

/** Modal accesible sin JS de Bootstrap (evita los diálogos nativos del navegador). */
export default function ModalConfirmacion({ abierto, titulo, children, textoConfirmar = "Confirmar",
  textoCancelar = "Volver", onConfirmar, onCancelar, ocupado = false, peligro = false }) {
  const ref = useRef(null);
  useEffect(() => {
    if (abierto) ref.current?.focus();
  }, [abierto]);
  if (!abierto) return null;
  return (
    <div className="bt-modal-fondo" onKeyDown={(e) => e.key === "Escape" && onCancelar()}>
      <div className="bt-modal card shadow" role="dialog" aria-modal="true" aria-labelledby="modal-titulo" tabIndex={-1} ref={ref}>
        <div className="card-body">
          <h2 id="modal-titulo" className="h4">{titulo}</h2>
          <div className="my-3">{children}</div>
          <div className="d-flex gap-2 justify-content-end flex-wrap">
            <button type="button" className="btn btn-outline-secondary" onClick={onCancelar} disabled={ocupado}>
              {textoCancelar}
            </button>
            <button type="button" className={`btn ${peligro ? "btn-danger" : "btn-primary"}`} onClick={onConfirmar} disabled={ocupado}>
              {ocupado ? "Procesando…" : textoConfirmar}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
