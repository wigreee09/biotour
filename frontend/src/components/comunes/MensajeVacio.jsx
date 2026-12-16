export default function MensajeVacio({ titulo, children }) {
  return (
    <div className="bt-vacio text-center py-5 px-3">
      <p className="h5 mb-2">{titulo}</p>
      {children && <div className="text-body-secondary">{children}</div>}
    </div>
  );
}
