import { ESTADOS_RESERVA } from "../../utils/estados";
import Icono from "./Icono";

export default function EstadoBadge({ estado, texto }) {
  const info = ESTADOS_RESERVA[estado] || { texto: estado, clase: "", icono: "" };
  return (
    <span className={`bt-badge ${info.clase}`}>
      {info.icono && <Icono nombre={info.icono} className="me-1" />}{texto || info.texto}
    </span>
  );
}
