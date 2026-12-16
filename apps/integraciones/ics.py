"""Calendario ICS que Google Calendar lee con "Desde URL" (sección 9.5, RF-15).

Sin correo ni teléfono del viajero: solo código, modalidad, personas y nombre abreviado.
"""
from datetime import datetime, timedelta

from django.utils import timezone
from icalendar import Calendar, Event

from apps.catalogo.models import Disponibilidad
from apps.catalogo.views import nombre_abreviado
from apps.reservas.models import Reserva


def generar(emprendimiento):
    cal = Calendar()
    cal.add("prodid", "-//BioTour//Calendario de reservas//ES")
    cal.add("version", "2.0")
    cal.add("calscale", "GREGORIAN")
    cal.add("x-wr-calname", f"BioTour · {emprendimiento.nombre}")
    cal.add("x-wr-timezone", "America/Santiago")
    ahora = timezone.now()
    desde = timezone.localdate() - timedelta(days=60)

    for r in (Reserva.objects.filter(modalidad__emprendimiento=emprendimiento, estado="ACEPTADA",
                                     fecha_fin__gte=desde)
              .select_related("modalidad", "viajero")):
        ev = Event()
        ev.add("uid", f"reserva-{r.id}@biotour")
        ev.add("dtstamp", ahora)
        ev.add("summary", f"{r.codigo} · {r.modalidad.nombre} · {r.cantidad_personas} personas · "
                          f"{nombre_abreviado(r.viajero.nombre)}")
        if emprendimiento.tipo == "EXPERIENCIA":
            inicio = timezone.make_aware(datetime.combine(r.fecha_inicio, r.hora_inicio_servicio))
            ev.add("dtstart", inicio)
            ev.add("dtend", inicio + timedelta(minutes=r.modalidad.duracion_minutos or 60))
        else:
            ev.add("dtstart", r.fecha_inicio)
            ev.add("dtend", r.fecha_fin)  # día de salida exclusivo, como en Google
        ev.add("description", f"Reserva BioTour {r.codigo}. Total {r.total_estimado} CLP.")
        cal.add_component(ev)

    for d in (Disponibilidad.objects.filter(modalidad__emprendimiento=emprendimiento,
                                            estado="BLOQUEADA", fecha__gte=desde)
              .select_related("modalidad")):
        ev = Event()
        ev.add("uid", f"bloqueo-{d.id}@biotour")
        ev.add("dtstamp", ahora)
        ev.add("summary", f"Bloqueado · {d.modalidad.nombre}")
        ev.add("dtstart", d.fecha)
        ev.add("dtend", d.fecha + timedelta(days=1))
        ev.add("transp", "OPAQUE")
        cal.add_component(ev)
    return cal.to_ical()
