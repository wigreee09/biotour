import { RECURSOS } from "../../utils/rutas";

const DOCUMENTOS = {
  viajeros: { titulo: "Términos y condiciones para viajeros", pdf: `${RECURSOS}/legal/BioTour_Terminos_y_Condiciones_Viajeros.pdf` },
  prestadores: { titulo: "Términos y condiciones para prestadores turísticos", pdf: `${RECURSOS}/legal/BioTour_Terminos_y_Condiciones_Prestadores.pdf` },
};

export default function Terminos({ tipo }) {
  if (tipo === "privacidad") {
    return (
      <main className="container py-5" style={{ maxWidth: 800 }}>
        <h1>Política de privacidad</h1>
        <p className="small text-body-secondary">Versión 1.0 · Borrador sujeto a revisión jurídica.</p>
        <p>BioTour recopila solo los datos necesarios para gestionar reservas: nombre, correo, contraseña (guardada cifrada), teléfono opcional y la declaración de mayoría de edad.</p>
        <p>La ubicación exacta, el contacto y los datos bancarios del emprendedor se comparten con el viajero únicamente cuando su reserva es aprobada. El emprendedor solo ve el nombre y correo de los viajeros de sus propias reservas y debe usarlos exclusivamente para esa reserva.</p>
        <p>Puedes solicitar el cierre de tu cuenta: tus datos se anonimizan, conservando solo lo necesario de reservas ya realizadas.</p>
      </main>
    );
  }
  const doc = DOCUMENTOS[tipo];
  return (
    <main className="container py-5">
      <h1>{doc.titulo}</h1>
      <p className="small text-body-secondary">Versión 1.0 · Borrador sujeto a revisión jurídica.</p>
      <p><a href={doc.pdf} target="_blank" rel="noreferrer">Abrir o descargar el PDF</a></p>
      <object data={doc.pdf} type="application/pdf" className="bt-pdf" aria-label={doc.titulo}>
        <p>Tu navegador no puede mostrar el PDF. <a href={doc.pdf}>Descárgalo aquí</a>.</p>
      </object>
    </main>
  );
}
