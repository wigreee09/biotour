/**
 * Tutoriales del Espacio Emprendedor.
 * Cada paso dibuja una mini pantalla (`vista`), resalta un elemento (`objetivo`) y
 * mueve el cursor hasta él. Las posiciones de los elementos están en escena.jsx.
 */
export const TUTORIALES = [
  {
    id: "aprobar",
    icono: "check2-circle",
    titulo: "Aprobar una solicitud",
    resumen: "Responde a los viajeros en menos de 48 horas.",
    pasos: [
      { vista: "resumen", menu: 0, objetivo: "menu-1", titulo: "Abre tus solicitudes",
        texto: "En el menú de la izquierda, entra a «Solicitudes y reservas»." },
      { vista: "solicitudes", menu: 1, pestana: 0, objetivo: "tab-0", titulo: "Revisa las que esperan respuesta",
        texto: "La pestaña «Por aprobar» muestra primero las solicitudes más antiguas." },
      { vista: "solicitudes", menu: 1, pestana: 0, objetivo: "btn-aprobar", titulo: "Pulsa «Aprobar»",
        texto: "Revisa fechas, personas y total. Si todo está bien, pulsa «Aprobar»." },
      { vista: "modal", menu: 1, pestana: 0, objetivo: "modal-ok", titulo: "Confirma",
        texto: "Al confirmar, esos días quedan reservados y el viajero ve tus datos de contacto y transferencia." },
    ],
  },
  {
    id: "voucher",
    icono: "ticket-perforated",
    titulo: "Ver el voucher de una reserva",
    resumen: "Revísalo, imprímelo o guárdalo en PDF.",
    pasos: [
      { vista: "resumen", menu: 0, objetivo: "menu-1", titulo: "Abre tus solicitudes",
        texto: "Entra a «Solicitudes y reservas» desde el menú." },
      { vista: "solicitudes", menu: 1, pestana: 1, objetivo: "tab-1", titulo: "Elige «Reservas aprobadas»",
        texto: "Aquí están las reservas confirmadas que aún no se realizan." },
      { vista: "solicitudes", menu: 1, pestana: 1, objetivo: "btn-voucher", titulo: "Pulsa «Ver voucher»",
        texto: "Cada reserva aprobada tiene su voucher con código, fechas, personas y total." },
      { vista: "voucher", menu: 1, objetivo: "btn-imprimir", titulo: "Imprime o guarda el PDF",
        texto: "Usa «Imprimir o guardar PDF» para tenerlo a mano el día de la llegada." },
    ],
  },
  {
    id: "cancelaciones",
    icono: "arrow-counterclockwise",
    titulo: "Resolver una solicitud de cancelación",
    resumen: "Devuelve lo que indica la política y confírmalo.",
    pasos: [
      { vista: "resumen", menu: 0, objetivo: "ind-1", titulo: "Mira el aviso en el resumen",
        texto: "«Solicitudes de cancelación» te muestra cuántas tienes por resolver. Púlsalo." },
      { vista: "solicitudes", menu: 1, pestana: 2, objetivo: "monto", titulo: "Revisa cuánto devolver",
        texto: "Cada solicitud muestra el motivo, la política y el monto exacto a devolver." },
      { vista: "solicitudes", menu: 1, pestana: 2, objetivo: "btn-devolver", titulo: "Transfiere y confirma",
        texto: "Haz la transferencia al viajero y luego pulsa «Confirmar devolución». Él recibirá un aviso." },
    ],
  },
  {
    id: "calendario",
    icono: "calendar3",
    titulo: "Bloquear fechas",
    resumen: "Marca los días en que no puedes recibir viajeros.",
    pasos: [
      { vista: "resumen", menu: 0, objetivo: "menu-2", titulo: "Abre el calendario",
        texto: "Entra a «Calendario» desde el menú." },
      { vista: "calendario", menu: 2, objetivo: "dia-9", titulo: "Selecciona los días",
        texto: "Toca uno o varios días libres. Los días reservados aparecen en verde y no se pueden bloquear." },
      { vista: "calendario", menu: 2, bloqueados: true, objetivo: "btn-guardar", titulo: "Guarda el bloqueo",
        texto: "Pulsa «Bloquear días». Nadie podrá pedir esas fechas hasta que las vuelvas a habilitar." },
    ],
  },
  {
    id: "emprendimiento",
    icono: "pencil-square",
    titulo: "Editar mi emprendimiento",
    resumen: "Actualiza descripción, fotos y datos.",
    pasos: [
      { vista: "resumen", menu: 0, objetivo: "menu-3", titulo: "Abre «Mi emprendimiento»",
        texto: "Ahí está toda la información que ven los viajeros en tu ficha." },
      { vista: "formulario", menu: 3, objetivo: "campo-1", titulo: "Cambia lo que necesites",
        texto: "Edita la descripción, las fotos o los servicios. Tus cambios no se pierden mientras escribes." },
      { vista: "formulario", menu: 3, objetivo: "btn-enviar", titulo: "Envía los cambios",
        texto: "Algunos cambios los revisa BioTour antes de publicarse: los verás en «Cambios en revisión»." },
    ],
  },
];
