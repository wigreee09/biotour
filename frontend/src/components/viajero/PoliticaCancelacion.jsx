const CLASE = { 100: "tramo-100", 50: "tramo-50", 0: "tramo-0" };

/** Política con tramos y barras de color (verde 100 %, dorado 50 %, gris 0 %). */
export default function PoliticaCancelacion({ politica, compacta = false }) {
  if (!politica) return null;
  return (
    <section className={`bt-politica politica-${politica.codigo?.toLowerCase()}`} aria-labelledby="titulo-politica">
      <h3 id="titulo-politica" className={compacta ? "h6" : "h5"}>
        Política de cancelación: <span className="bt-politica-nombre">{politica.nombre}</span>
      </h3>
      {!compacta && <p className="small mb-2">{politica.resumen}</p>}
      <ul className="list-unstyled mb-0">
        {politica.tramos.map((t) => (
          <li key={t.texto} className="mb-2">
            <div className="d-flex justify-content-between small">
              <span>{t.texto}</span>
              <strong>{t.porcentaje} % de devolución</strong>
            </div>
            <div className="bt-barra" aria-hidden="true">
              <div className={`bt-barra-relleno ${CLASE[t.porcentaje]}`} style={{ width: `${Math.max(t.porcentaje, 4)}%` }} />
            </div>
          </li>
        ))}
      </ul>
    </section>
  );
}
