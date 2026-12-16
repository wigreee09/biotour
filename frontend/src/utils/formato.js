import { format, parseISO } from "date-fns";
import { es } from "date-fns/locale";

const clp = new Intl.NumberFormat("es-CL", { style: "currency", currency: "CLP", maximumFractionDigits: 0 });

/** 24000 → "$24.000" */
export function formatoCLP(valor) {
  if (valor === null || valor === undefined) return "—";
  return clp.format(valor).replace(/\s/g, "");
}

/** 4.7 → "4,7" */
export function formatoPromedio(valor) {
  if (valor === null || valor === undefined) return "";
  return Number(valor).toLocaleString("es-CL", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
}

function aFecha(valor) {
  return typeof valor === "string" ? parseISO(valor) : valor;
}

/** "2026-12-12" → "12 dic 2026" */
export function formatoFecha(valor) {
  if (!valor) return "";
  return format(aFecha(valor), "d MMM yyyy", { locale: es }).replace(".", "");
}

/** Rango: "12 → 13 dic 2026" (o un día si son iguales). */
export function formatoRango(inicio, fin) {
  if (!fin || inicio === fin) return formatoFecha(inicio);
  const a = aFecha(inicio);
  const b = aFecha(fin);
  const mismoMes = a.getMonth() === b.getMonth() && a.getFullYear() === b.getFullYear();
  return `${mismoMes ? format(a, "d", { locale: es }) : formatoFecha(a)} → ${formatoFecha(b)}`;
}

/** Fecha local de hoy en formato AAAA-MM-DD (para inputs type="date"). */
export function hoyISO(sumarDias = 0) {
  const d = new Date();
  d.setDate(d.getDate() + sumarDias);
  return format(d, "yyyy-MM-dd");
}

/** Mensaje legible a partir de un error de Axios con formato {error, detalle}. */
export function mensajeError(err, porDefecto = "Ocurrió un error. Intenta nuevamente.") {
  const datos = err?.response?.data;
  if (!err?.response) return "No se pudo conectar con BioTour. Revisa tu conexión.";
  return datos?.error || porDefecto;
}

/** Errores por campo: {campo: ["msg"]} → {campo: "msg"}. */
export function erroresPorCampo(err) {
  const detalle = err?.response?.data?.detalle || {};
  return Object.fromEntries(
    Object.entries(detalle).map(([campo, msgs]) => [campo, Array.isArray(msgs) ? msgs.join(" ") : String(msgs)]),
  );
}
