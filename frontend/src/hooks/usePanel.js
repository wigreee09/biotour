import { useOutletContext } from "react-router";

/** Datos compartidos del Espacio Emprendedor: {emp, emprendimientos, recargar, seleccionar}. */
export default function usePanel() {
  return useOutletContext();
}
