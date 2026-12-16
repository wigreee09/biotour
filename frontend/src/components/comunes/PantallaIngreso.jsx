import logo from "../../assets/imagenes/logo-biotour.jpg";

/** Pantalla breve de transición tras iniciar sesión (logo, saludo y barra de progreso). */
export default function PantallaIngreso({ nombre }) {
  return (
    <div className="bt-ingreso" role="status" aria-live="polite">
      <div className="bt-ingreso-contenido">
        <img src={logo} alt="" className="bt-ingreso-logo" />
        <p className="bt-ingreso-saludo">{nombre ? `Hola, ${nombre}` : "Bienvenido"}</p>
        <p className="bt-ingreso-texto">Preparando tu espacio…</p>
        <div className="bt-ingreso-barra" aria-hidden="true"><span /></div>
      </div>
    </div>
  );
}
