import { ETIQUETAS_ESTRELLAS } from "../../utils/estados";

/** Selector de 1 a 5 estrellas usable con teclado (radios nativos). */
export default function SelectorEstrellas({ nombre, valor, onChange, etiqueta, mostrarTexto = true, tamano = "grande" }) {
  return (
    <fieldset className={`bt-selector-estrellas ${tamano}`}>
      <legend className="form-label mb-1">{etiqueta}</legend>
      <div className="d-flex align-items-center gap-1 flex-wrap">
        {[1, 2, 3, 4, 5].map((n) => (
          <label key={n} className={`estrella ${n <= (valor || 0) ? "llena" : ""}`} title={ETIQUETAS_ESTRELLAS[n]}>
            <input type="radio" name={nombre} value={n} checked={valor === n} onChange={() => onChange(n)}
              className="visually-hidden" aria-label={`${n} de 5 estrellas: ${ETIQUETAS_ESTRELLAS[n]}`} />
            <i className="bi bi-star-fill" aria-hidden="true" />
          </label>
        ))}
        {mostrarTexto && (
          <span className="ms-2 small" aria-live="polite">{valor ? ETIQUETAS_ESTRELLAS[valor] : "Sin calificar"}</span>
        )}
      </div>
    </fieldset>
  );
}
