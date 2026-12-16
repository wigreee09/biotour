import { useEffect, useState } from "react";
import { useSearchParams } from "react-router";
import Alerta from "../../components/comunes/Alerta";
import Cargando from "../../components/comunes/Cargando";
import MensajeVacio from "../../components/comunes/MensajeVacio";
import Filtros from "../../components/viajero/Filtros";
import TarjetaEmprendimiento from "../../components/viajero/TarjetaEmprendimiento";
import { buscarEmprendimientos, obtenerCatalogos } from "../../services/catalogoService";
import { mensajeError } from "../../utils/formato";

export default function Explorar() {
  const [params, setParams] = useSearchParams();
  const [catalogos, setCatalogos] = useState(null);
  const [datos, setDatos] = useState(null);
  const [error, setError] = useState(null);
  const [verFiltros, setVerFiltros] = useState(false);
  const consulta = params.toString();

  useEffect(() => {
    obtenerCatalogos().then(setCatalogos).catch(() => {});
  }, []);

  useEffect(() => {
    let vigente = true;
    setDatos(null);
    setError(null);
    buscarEmprendimientos(Object.fromEntries(new URLSearchParams(consulta)))
      .then((d) => vigente && setDatos(d))
      .catch((err) => vigente && setError(mensajeError(err)));
    return () => {
      vigente = false;
    };
  }, [consulta]);

  const aplicar = (valores) => {
    setParams(Object.fromEntries(Object.entries(valores).filter(([, v]) => v)));
    setVerFiltros(false);
  };
  const pagina = Number(params.get("page") || 1);
  const irA = (n) => {
    const p = new URLSearchParams(params);
    p.set("page", n);
    setParams(p);
    window.scrollTo(0, 0);
  };
  const ordenar = (e) => {
    const p = new URLSearchParams(params);
    if (e.target.value) p.set("orden", e.target.value);
    else p.delete("orden");
    p.delete("page");
    setParams(p);
  };

  return (
    <main className="container py-4">
      <div className="d-flex justify-content-between align-items-center flex-wrap gap-2 mb-3">
        <h1 className="mb-0">Explorar destinos</h1>
        <div className="d-flex gap-2 align-items-center">
          <label htmlFor="orden" className="small">Ordenar</label>
          <select id="orden" className="form-select form-select-sm" value={params.get("orden") || ""} onChange={ordenar}>
            <option value="">Mejor evaluados</option>
            <option value="precio">Menor precio</option>
            <option value="-precio">Mayor precio</option>
            <option value="recientes">Más recientes</option>
          </select>
          <button type="button" className="btn btn-outline-primary d-lg-none" aria-expanded={verFiltros} onClick={() => setVerFiltros(!verFiltros)}>
            Filtros
          </button>
        </div>
      </div>
      <div className="row g-4">
        <aside className={`col-lg-3 ${verFiltros ? "" : "d-none d-lg-block"}`}>
          {/* key: reinicia el formulario cuando cambia la URL (p. ej. desde la portada) */}
          <Filtros key={consulta} catalogos={catalogos} valores={Object.fromEntries(params)} onAplicar={aplicar} />
        </aside>
        <section className="col-lg-9" aria-live="polite">
          <Alerta>{error}</Alerta>
          {!datos && !error && <Cargando texto="Buscando destinos…" />}
          {datos && (
            <>
              <p className="text-body-secondary">{datos.count} {datos.count === 1 ? "resultado" : "resultados"}</p>
              {datos.count === 0 ? (
                <MensajeVacio titulo="No encontramos destinos con esos filtros">Prueba cambiando las fechas, la comuna o el número de personas.</MensajeVacio>
              ) : (
                <div className="row g-4">
                  {datos.results.map((e) => (
                    <div key={e.id} className="col-12 col-sm-6 col-xl-4"><TarjetaEmprendimiento emprendimiento={e} /></div>
                  ))}
                </div>
              )}
              {(datos.next || datos.previous) && (
                <nav className="d-flex justify-content-center gap-2 mt-4" aria-label="Paginación">
                  <button type="button" className="btn btn-outline-primary" disabled={!datos.previous} onClick={() => irA(pagina - 1)}>Anterior</button>
                  <span className="align-self-center">Página {pagina}</span>
                  <button type="button" className="btn btn-outline-primary" disabled={!datos.next} onClick={() => irA(pagina + 1)}>Siguiente</button>
                </nav>
              )}
            </>
          )}
        </section>
      </div>
    </main>
  );
}
