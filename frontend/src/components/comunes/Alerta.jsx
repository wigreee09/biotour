import { Children } from "react";

/** Alerta de Bootstrap; no se muestra si no tiene contenido (null/false/""). */
export default function Alerta({ tipo = "danger", children, className = "" }) {
  const contenido = Children.toArray(children).filter((c) => c !== "");
  if (!contenido.length) return null;
  return (
    <div className={`alert alert-${tipo} ${className}`} role={tipo === "danger" ? "alert" : "status"}>
      {children}
    </div>
  );
}
