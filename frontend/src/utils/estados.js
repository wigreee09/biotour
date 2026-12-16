/** Estados de reserva: color + texto (nunca solo color; sección 10.2). */
export const ESTADOS_RESERVA = {
  PENDIENTE: { texto: "Pendiente de respuesta", clase: "bt-estado-pendiente", icono: "hourglass-split" },
  ACEPTADA: { texto: "Aprobada", clase: "bt-estado-aceptada", icono: "check-circle" },
  RECHAZADA: { texto: "Rechazada", clase: "bt-estado-rechazada", icono: "x-circle" },
  CANCELADA_VIAJERO: { texto: "Cancelada por ti", clase: "bt-estado-cancelada", icono: "slash-circle" },
  CANCELADA_PRESTADOR: { texto: "Cancelada por el emprendedor", clase: "bt-estado-cancelada", icono: "slash-circle" },
  FINALIZADA: { texto: "Finalizada", clase: "bt-estado-finalizada", icono: "flag" },
};

export const ETIQUETAS_ESTRELLAS = {
  1: "Muy deficiente",
  2: "Deficiente",
  3: "Aceptable",
  4: "Muy bueno",
  5: "Excelente (superó las expectativas)",
};

export const CRITERIOS = [
  { campo: "atencion", nombre: "Atención y amabilidad" },
  { campo: "limpieza", nombre: "Limpieza y orden" },
  { campo: "cumplimiento", nombre: "Cumplimiento de lo ofrecido" },
  { campo: "calidad_seguridad", nombre: "Calidad y seguridad" },
  { campo: "precio_calidad", nombre: "Relación precio-calidad" },
];

export const CLASE_RANGO = {
  Excelente: "bt-rango-excelente",
  "Muy bueno": "bt-rango-muy-bueno",
  Bueno: "bt-rango-bueno",
  Regular: "bt-rango-regular",
  Deficiente: "bt-rango-deficiente",
};
