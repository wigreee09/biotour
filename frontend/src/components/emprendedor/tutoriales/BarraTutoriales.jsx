import { useEffect, useRef, useState } from "react";
import Icono from "../../comunes/Icono";
import EscenaTutorial from "./EscenaTutorial";
import { TUTORIALES } from "./datos";

/** Barra al final del panel con tutoriales animados paso a paso. */
export default function BarraTutoriales() {
  const [abierto, setAbierto] = useState(null); // tutorial elegido
  const [paso, setPaso] = useState(0);
  const [repeticion, setRepeticion] = useState(0);
  const dialogo = useRef(null);
  const origen = useRef(null);

  useEffect(() => {
    if (!abierto) return undefined;
    dialogo.current?.focus();
    const alTeclear = (e) => {
      if (e.key === "Escape") cerrar();
      if (e.key === "ArrowRight") setPaso((p) => Math.min(p + 1, abierto.pasos.length - 1));
      if (e.key === "ArrowLeft") setPaso((p) => Math.max(p - 1, 0));
    };
    document.addEventListener("keydown", alTeclear);
    return () => document.removeEventListener("keydown", alTeclear);
  }, [abierto]);

  function abrir(t, e) {
    origen.current = e.currentTarget;
    setAbierto(t);
    setPaso(0);
  }

  function cerrar() {
    setAbierto(null);
    origen.current?.focus();
  }

  const actual = abierto?.pasos[paso];
  const ultimo = abierto && paso === abierto.pasos.length - 1;

  return (
    <>
      <nav className="bt-tutoriales" aria-label="Tutoriales">
        <div className="bt-tutoriales-titulo">
          <Icono nombre="mortarboard" className="me-2" />
          <span><strong>Aprende a usar BioTour</strong><span className="d-none d-md-inline"> · tutoriales de 1 minuto</span></span>
        </div>
        <ul className="bt-tutoriales-lista">
          {TUTORIALES.map((t) => (
            <li key={t.id}>
              <button type="button" className="bt-tutorial-chip" onClick={(e) => abrir(t, e)}>
                <Icono nombre={t.icono} className="me-2" />{t.titulo}
              </button>
            </li>
          ))}
        </ul>
      </nav>

      {abierto && (
        <div className="bt-modal-fondo" onMouseDown={(e) => e.target === e.currentTarget && cerrar()}>
          <div className="bt-modal bt-tutorial card shadow" role="dialog" aria-modal="true" aria-labelledby="tut-titulo"
            tabIndex={-1} ref={dialogo}>
            <div className="card-body">
              <div className="d-flex justify-content-between align-items-start gap-2">
                <div>
                  <p className="small text-body-secondary mb-0">Tutorial · paso {paso + 1} de {abierto.pasos.length}</p>
                  <h2 id="tut-titulo" className="h4 mb-0">{abierto.titulo}</h2>
                </div>
                <button type="button" className="btn-close" aria-label="Cerrar tutorial" onClick={cerrar} />
              </div>

              <div className="bt-tutorial-progreso" aria-hidden="true">
                {abierto.pasos.map((_, i) => <span key={i} className={i <= paso ? "hecho" : ""} />)}
              </div>

              <EscenaTutorial paso={actual} repeticion={repeticion} />

              <div key={paso} className="bt-tutorial-texto" aria-live="polite">
                <h3 className="h5 mb-1"><span className="bt-tutorial-num">{paso + 1}</span>{actual.titulo}</h3>
                <p className="mb-0">{actual.texto}</p>
              </div>

              <div className="d-flex justify-content-between align-items-center flex-wrap gap-2 mt-3">
                <button type="button" className="btn btn-link px-0" onClick={() => setRepeticion((r) => r + 1)}>
                  <Icono nombre="arrow-repeat" className="me-1" />Ver de nuevo
                </button>
                <div className="d-flex gap-2">
                  <button type="button" className="btn btn-outline-secondary" disabled={paso === 0} onClick={() => setPaso(paso - 1)}>
                    Anterior
                  </button>
                  {ultimo ? (
                    <button type="button" className="btn btn-primary" onClick={cerrar}>Entendido</button>
                  ) : (
                    <button type="button" className="btn btn-primary" onClick={() => setPaso(paso + 1)}>Siguiente</button>
                  )}
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
