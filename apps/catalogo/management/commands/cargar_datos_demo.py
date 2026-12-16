"""Carga los datos de demostración del Portal y de Reservas, coherentes entre sí.

Uso:  python manage.py cargar_datos_demo [--borrar | --solo-claves]

--solo-claves: después de importar biotour_unificado.sql, asigna DEMO_PASSWORD a las cuentas demo y vuelve
a cifrar sus datos bancarios ficticios con la FERNET_KEY de este equipo.

Contraseña de todas las cuentas demo: variable DEMO_PASSWORD del .env.
Fechas relativas a hoy, para que siempre haya reservas futuras y finalizadas.
"""
from datetime import time, timedelta

from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from apps.afiliacion.models import Plan, SolicitudAfiliacion
from apps.calidad.resenas import publicar, rechazar
from apps.calificaciones.models import Evaluacion
from apps.calificaciones.services import enviar_a_moderacion
from apps.catalogo.alta import registrar_emprendimiento
from apps.catalogo.models import (Actividad, Disponibilidad, Emprendimiento, Foto, Modalidad,
                                  ServicioAdicional)
from apps.catalogos.models import Categoria, Comuna, Interes
from apps.contenido.models import Evento
from apps.estadisticas.models import RegistroBusqueda, RegistroVisita
from apps.integraciones.models import CalendarioIcs
from apps.membresias.models import OrdenPago, PagoMembresia, Suscripcion
from apps.membresias.servicios import iniciar_prueba_gratis, sumar_un_mes
from apps.reservas.models import Reserva, ReservaAdicional
from apps.reservas.services import calcular_total
from apps.usuarios.models import PerfilEmprendedor, Usuario

ACTIVIDADES = ["Trekking", "Pesca", "Kayak", "Avistamiento de aves", "Termas",
               "Cabalgata", "Canopy", "Fogata", "Gastronomía local", "Río y playa"]

# Fotos de la zona que ya trae el Portal (static/img/portal).
FOTOS = settings.BASE_DIR / "static" / "img" / "portal"
VIAJEROS = [("jorge", "Jorge Muñoz"), ("valentina", "Valentina Soto"), ("matias", "Matías Pérez"),
            ("daniela", "Daniela Rojas"), ("tomas", "Tomás Vera")]
EVENTO = "Feria costumbrista de Antuco"
PRESUPUESTO_DEMO = 99_999  # marca las búsquedas de demostración para poder borrarlas


class Command(BaseCommand):
    help = "Carga usuarios, emprendimientos, reservas y evaluaciones de demostración."

    def add_arguments(self, parser):
        parser.add_argument("--borrar", action="store_true",
                            help="Borra los datos demo anteriores antes de cargar.")
        parser.add_argument("--solo-claves", action="store_true",
                            help="Solo asigna DEMO_PASSWORD a las cuentas demo que ya existen.")

    def handle(self, *args, **opts):
        # Las alertas y avisos de los datos demo no deben salir por correo.
        correo, settings.EMAIL_BACKEND = settings.EMAIL_BACKEND, "django.core.mail.backends.dummy.EmailBackend"
        try:
            with transaction.atomic():
                self._cargar(opts)
        finally:
            settings.EMAIL_BACKEND = correo

    def _cargar(self, opts):
        password = getattr(settings, "DEMO_PASSWORD", "")
        if not password:
            raise CommandError("Define DEMO_PASSWORD en el .env antes de cargar los datos demo.")
        if opts["solo_claves"]:
            return self._solo_claves(password)
        if opts["borrar"]:
            self._borrar()
        elif Usuario.objects.filter(email__endswith="@demo.biotour.cl").exists():
            raise CommandError("Ya hay datos demo. Usa --borrar para recargarlos.")

        self.hoy = timezone.localdate()
        self.password = password
        actividades = {n: Actividad.objects.get_or_create(nombre=n)[0] for n in ACTIVIDADES}
        admin = self._usuario("admin@demo.biotour.cl", "Administración BioTour",
                              Usuario.Rol.ADMINISTRADOR, correo_verificado=True)
        self.admin = admin
        viajero1 = self._usuario("alex@demo.biotour.cl", "Alex Valdés", "VIAJERO",
                                 telefono="+56911111111")
        viajero2 = self._usuario("camila@demo.biotour.cl", "Camila Rojas", "VIAJERO")

        cabanas = self._emprendimiento_cabanas(actividades)
        canopy = self._emprendimiento_canopy(actividades)
        camping = self._emprendimiento_camping(actividades)

        refugio = self._emprendimiento_refugio(actividades)
        hostal = self._emprendimiento_hostal(actividades)
        for emp, plan in ((cabanas, "P2"), (canopy, "P1"), (camping, "P1"), (refugio, "P1")):
            self._suscripcion(emp, Plan.objects.get(codigo=plan))
        iniciar_prueba_gratis(hostal, Plan.objects.get(codigo="P1"))
        for emp in (cabanas, canopy, camping, refugio, hostal):
            CalendarioIcs.objects.get_or_create(emprendimiento=emp)

        self._reservas_y_evaluaciones(cabanas, canopy, camping, viajero1, viajero2)
        self._resenas_refugio(refugio)
        self._portal((cabanas, canopy, camping, refugio, hostal))

        self.stdout.write(self.style.SUCCESS(
            "Datos demo cargados. Cuentas (contraseña = DEMO_PASSWORD del .env):\n"
            "  ADMINISTRADOR: admin@demo.biotour.cl\n"
            "  EMPRENDEDOR:   cabanas@, canopy@, camping@, refugio@, hostal@ y cabalgatas@ "
            "demo.biotour.cl\n"
            "  VIAJERO:       alex@demo.biotour.cl y camila@demo.biotour.cl"))

    # --- Ayudantes --------------------------------------------------------------
    def _solo_claves(self, password):
        cuentas = Usuario.objects.filter(email__endswith="@demo.biotour.cl")
        for u in cuentas:
            u.set_password(password)
            u.save(update_fields=["password"])
        for perfil in PerfilEmprendedor.objects.filter(usuario__in=cuentas).select_related("usuario"):
            for campo, valor in self._banco(perfil.usuario.nombre).items():
                setattr(perfil, campo, valor)
            perfil.save()
        self.stdout.write(self.style.SUCCESS(f"Contraseña DEMO_PASSWORD asignada a {len(cuentas)} cuentas demo."))

    @staticmethod
    def _banco(titular):
        return {"banco": "BancoEstado", "tipo_cuenta": "Cuenta vista / RUT", "numero_cuenta": "12345678",
                "titular": titular, "rut_titular": "11.111.111-1"}

    def _borrar(self):
        demo = Usuario.objects.filter(email__endswith="@demo.biotour.cl")
        Evaluacion.objects.filter(viajero__in=demo).delete()
        Reserva.objects.filter(viajero__in=demo).delete()
        suyos = Emprendimiento.objects.filter(emprendedor__in=demo)
        Reserva.objects.filter(modalidad__emprendimiento__in=suyos).delete()
        OrdenPago.objects.filter(pago__suscripcion__emprendimiento__in=suyos).delete()
        PagoMembresia.objects.filter(suscripcion__emprendimiento__in=suyos).delete()
        Suscripcion.objects.filter(emprendimiento__in=suyos).delete()
        RegistroVisita.objects.filter(emprendimiento__in=suyos).delete()
        RegistroBusqueda.objects.filter(presupuesto_max=PRESUPUESTO_DEMO).delete()
        for emp in suyos:
            for foto in emp.fotos:
                foto.archivo.delete(save=False)
            emp.delete()
        SolicitudAfiliacion.objects.filter(email_contacto__endswith="@demo.biotour.cl").delete()
        Evento.objects.filter(titulo=EVENTO).delete()
        demo.delete()

    def _usuario(self, email, nombre, rol, **extra):
        ahora = timezone.now()
        u = Usuario.objects.create_user(
            email=email, password=self.password, nombre=nombre, rol=rol,
            declara_mayor_edad=True, terminos_version=settings.TERMINOS_VERSION_VIGENTE,
            acepta_terminos=True, fecha_aceptacion_terminos=ahora, privacidad_aceptada_en=ahora,
            **{"correo_verificado": True, **extra})
        return u

    def _emprendedor(self, email, nombre, razon_social, telefono):
        u = self._usuario(email, nombre, "EMPRENDEDOR")
        ahora = timezone.now()
        PerfilEmprendedor.objects.create(
            usuario=u, razon_social=razon_social, telefono_contacto=telefono,
            correo_contacto=email, **self._banco(nombre),
            terminos_prestador_version=settings.TERMINOS_VERSION_VIGENTE,
            terminos_prestador_aceptados_en=ahora, compromiso_calidad_aceptado_en=ahora)
        return u

    def _foto(self, emp, texto, numero, modalidad=None, portada=False, orden=0):
        foto = Foto(emprendimiento=emp, modalidad=modalidad, texto_alternativo=texto, tipo="FOTO",
                    es_portada=portada, orden=orden)
        with open(FOTOS / f"foto-{numero}.jpg", "rb") as archivo:
            foto.archivo.save("demo.jpg", File(archivo), save=False)
            foto.save()

    def _suscripcion(self, emp, plan):
        activacion = self.hoy - timedelta(days=20)
        s = Suscripcion.objects.create(
            emprendimiento=emp, plan=plan, estado="ACTIVA",
            fecha_inicio_prueba=activacion - timedelta(days=15), fecha_fin_prueba=activacion,
            fecha_activacion=activacion, proximo_vencimiento=sumar_un_mes(activacion))
        PagoMembresia.objects.create(
            suscripcion=s, plan=plan, tipo="NUEVA", periodo=activacion, monto=s.monto_mensual,
            pasarela="SIMULADA", id_transaccion_pasarela=f"DEMO-{s.pk}", estado="APROBADO",
            fecha_pago=timezone.now() - timedelta(days=20))

    # --- Emprendimientos --------------------------------------------------------
    def _emprendimiento_cabanas(self, act):
        emp_user = self._emprendedor("cabanas@demo.biotour.cl", "Rosa Fuentealba",
                                     "Cabañas Bosque Nativo SpA", "+56922222222")
        emp = registrar_emprendimiento(
            admin=self.admin, emprendedor=emp_user, nombre="Cabañas Bosque Nativo",
            descripcion="Complejo de cabañas rodeado de bosque nativo, a pasos del río.",
            tipo="ALOJAMIENTO", categoria="CABANAS", comuna="SANTA_JUANA",
            sector="Sector Tanahuillín", direccion_exacta="Camino a Tanahuillín km 4,5",
            latitud=-37.17, longitud=-72.94,
            indicaciones_acceso="Desde la plaza de Santa Juana, 4,5 km por camino de ripio.",
            incluye="Ropa de cama, toallas, leña para la estufa, estacionamiento.",
            no_incluye="Alimentación (salvo desayuno adicional).",
            normas="No se permiten fiestas. Silencio desde las 23:00.",
            politica_cancelacion="MODERADA", accesible=True,
            accesibilidad_detalle="Cabaña 2p con rampa y baño adaptado.", estado="PUBLICADO")
        emp.actividades.set([act["Trekking"], act["Fogata"], act["Río y playa"]])
        mods = []
        for orden, (personas, precio) in enumerate([(2, 45000), (4, 65000), (6, 85000),
                                                    (8, 110000)]):
            mods.append(Modalidad.objects.create(
                emprendimiento=emp, nombre=f"Cabaña {personas} personas",
                descripcion=f"Cabaña equipada para {personas} personas con cocina y terraza.",
                precio=precio, tipo_precio="POR_NOCHE", capacidad_minima=1,
                capacidad_maxima=personas, orden=orden))
        tinaja = ServicioAdicional.objects.create(
            emprendimiento=emp, nombre="Tinaja caliente", precio=15000,
            tipo_cobro="POR_RESERVA")
        desayuno = ServicioAdicional.objects.create(
            emprendimiento=emp, nombre="Desayuno campestre", precio=5000,
            tipo_cobro="POR_PERSONA_NOCHE")
        tinaja.modalidades.set(mods)
        desayuno.modalidades.set(mods)
        self._foto(emp, "Bosque nativo y río junto a las cabañas", 3, portada=True)
        self._foto(emp, "Poza natural a pasos del complejo", 7, orden=1)
        for i, m in enumerate(mods):
            self._foto(emp, f"Entorno de la {m.nombre.lower()}", (8, 4, 6, 1)[i], modalidad=m, orden=i + 2)
        return emp

    def _emprendimiento_canopy(self, act):
        emp_user = self._emprendedor("canopy@demo.biotour.cl", "Diego Muñoz",
                                     "Aventura Antuco Ltda.", "+56933333333")
        emp = registrar_emprendimiento(
            admin=self.admin, emprendedor=emp_user, nombre="Canopy Valle de Antuco",
            descripcion="Circuitos de canopy sobre el bosque con vista al volcán Antuco.",
            tipo="EXPERIENCIA", categoria="CANOPY", comuna="ANTUCO", sector="Ruta Q-45",
            direccion_exacta="Ruta Q-45 km 82", indicaciones_acceso="Portón verde a la derecha.",
            requisitos_participacion="Edad mínima 8 años. Peso máximo 110 kg.",
            condiciones_seguridad="Arnés certificado, casco y guía en cada plataforma.",
            politica_cancelacion="FLEXIBLE", estado="PUBLICADO")
        emp.actividades.set([act["Canopy"], act["Trekking"]])
        mods = []
        for orden, (metros, precio, minutos) in enumerate([(200, 12000, 30), (300, 18000, 45),
                                                          (500, 25000, 75)]):
            mods.append(Modalidad.objects.create(
                emprendimiento=emp, nombre=f"Circuito {metros} m",
                descripcion=f"Recorrido de {metros} metros con {metros // 50} plataformas.",
                precio=precio, tipo_precio="POR_PERSONA", capacidad_minima=1,
                capacidad_maxima=10, duracion_minutos=minutos, hora_inicio=time(10, 0),
                orden=orden))
        equipo = ServicioAdicional.objects.create(
            emprendimiento=emp, nombre="Arriendo de equipo GoPro", precio=8000,
            tipo_cobro="POR_UNIDAD", cantidad_maxima=3)
        equipo.modalidades.set(mods[1:])  # solo circuitos de 300 y 500 m
        self._foto(emp, "Cascadas del valle de Antuco", 5, portada=True)
        self._foto(emp, "Mirador sobre el bosque del circuito", 4, orden=1)
        return emp

    def _emprendimiento_camping(self, act):
        emp_user = self._emprendedor("camping@demo.biotour.cl", "Pedro Sandoval",
                                     "Pedro Sandoval", "+56944444444")
        emp = registrar_emprendimiento(
            admin=self.admin, emprendedor=emp_user, nombre="Camping Ribera del Biobío",
            descripcion="Sitios de camping a orillas del río Biobío, con baños y quinchos.",
            tipo="ALOJAMIENTO", categoria="CAMPING", comuna="SANTA_BARBARA",
            sector="Ribera norte", direccion_exacta="Camino Santa Bárbara–Quilaco km 3",
            politica_cancelacion="ESTRICTA", estado="PUBLICADO")
        emp.actividades.set([act["Pesca"], act["Kayak"], act["Río y playa"]])
        for n in (1, 2, 3):
            Modalidad.objects.create(
                emprendimiento=emp, nombre=f"Sitio de camping N°{n}",
                descripcion="Sitio para carpa con mesa y punto de luz.", precio=12000,
                tipo_precio="POR_PERSONA_NOCHE", capacidad_minima=1, capacidad_maxima=6,
                orden=n)
        self._foto(emp, "Atardecer a orillas del río", 6, portada=True)
        self._foto(emp, "Ribera con sombra de bosque nativo", 7, orden=1)
        return emp  # sin evaluaciones: "Nuevo en BioTour"

    # Los tres siguientes son los datos de demostración del Portal.
    def _emprendimiento_refugio(self, act):
        emp_user = self._emprendedor("refugio@demo.biotour.cl", "Marcela Contreras",
                                     "Refugio Volcán Antuco SpA", "+56955555555")
        emp = registrar_emprendimiento(
            admin=self.admin, emprendedor=emp_user, nombre="Refugio Volcán Antuco",
            descripcion="Cabañas al pie del volcán Antuco, cerca de la laguna del Laja.",
            categoria="CABANAS", comuna="ANTUCO", sector="Laguna del Laja",
            direccion_exacta="Ruta Q-45 km 90", politica_cancelacion="MODERADA", estado="PUBLICADO")
        emp.actividades.set([act["Trekking"]])
        Modalidad.objects.create(
            emprendimiento=emp, nombre="Cabaña familiar", descripcion="Cabaña para 5 personas.",
            precio=70000, tipo_precio="POR_NOCHE", capacidad_minima=1, capacidad_maxima=5)
        self._foto(emp, "Laguna del Laja y sierra nevada", 2, portada=True)
        return emp

    def _emprendimiento_hostal(self, act):
        emp_user = self._emprendedor("hostal@demo.biotour.cl", "Patricio Salamanca",
                                     "Hostal Las Araucarias", "+56966666666")
        emp = registrar_emprendimiento(
            admin=self.admin, emprendedor=emp_user, nombre="Hostal Las Araucarias",
            descripcion="Hostal familiar con 6 habitaciones y desayuno casero, a pasos del río Biobío.",
            categoria="HOSPEDAJE", comuna="SANTA_BARBARA", sector="Centro",
            direccion_exacta="Calle Rosas 450", politica_cancelacion="FLEXIBLE", estado="PUBLICADO")
        emp.actividades.set([act["Pesca"], act["Gastronomía local"]])
        for orden, (nombre, precio, personas) in enumerate([("Habitación doble", 38000, 2),
                                                            ("Habitación familiar", 62000, 4)]):
            Modalidad.objects.create(
                emprendimiento=emp, nombre=nombre, descripcion="Incluye desayuno casero.", precio=precio,
                tipo_precio="POR_NOCHE", capacidad_minima=1, capacidad_maxima=personas, orden=orden)
        self._foto(emp, "Río Biobío cerca del hostal", 0, portada=True)
        return emp

    def _portal(self, formales):
        """Informal con WhatsApp, postulación por revisar, evento, intereses y visitas."""
        cabalgatas = registrar_emprendimiento(
            admin=self.admin, nombre="Cabalgatas Los Robles", whatsapp="+56 9 8123 4567", plan="P3",
            emprendedor=self._emprendedor("cabalgatas@demo.biotour.cl", "Luis Pezo", "Luis Pezo", "+56981234567"),
            descripcion="Cabalgatas guiadas por senderos del valle de Antuco, con vista al volcán.",
            categoria="CABALGATA", comuna="ANTUCO", direccion_exacta="Camino al volcán km 5",
            estado="PUBLICADO")
        self._foto(cabalgatas, "Sendero con vista a las cascadas", 1, portada=True)
        iniciar_prueba_gratis(cabalgatas, Plan.objects.get(codigo="P3"))

        SolicitudAfiliacion.objects.create(
            comuna=Comuna.objects.get(codigo="ALTO_BIOBIO"), categoria=Categoria.objects.get(nombre="Gastronomía"),
            plan=Plan.objects.get(codigo="P1"), situacion_tributaria="CON_INICIO", tipo_persona="NATURAL",
            rut_solicitante="12.345.678-5", nombre_responsable="Elena Curriao",
            nombre_emprendimiento="Cocina del Queuco", telefono_privado="+56 9 7654 3210",
            whatsapp="+56 9 7654 3210", email_contacto="postulante@demo.biotour.cl",
            direccion_exacta="Ruta Q-689 km 12",
            descripcion_propuesta="Cocina tradicional pehuenche con productos de la zona.",
            acepta_terminos=True, acepta_compromiso_calidad=True)

        antuco = Comuna.objects.get(codigo="ANTUCO")
        Evento.objects.create(
            titulo=EVENTO, comuna=antuco, publicado=True,
            descripcion="Comidas típicas, artesanía local y música en vivo en la plaza de Antuco.",
            fecha_inicio=self.hoy + timedelta(days=11), fecha_fin=self.hoy + timedelta(days=12))

        todos = (*formales, cabalgatas)
        intereses = {
            "Cabañas Bosque Nativo": ["Naturaleza", "Vida de campo"],
            "Canopy Valle de Antuco": ["Aventura", "Naturaleza"],
            "Camping Ribera del Biobío": ["Naturaleza", "Fotografía"],
            "Refugio Volcán Antuco": ["Naturaleza", "Aventura"],
            "Hostal Las Araucarias": ["Gastronomía", "Cultura local"],
            "Cabalgatas Los Robles": ["Vida de campo", "Aventura"],
        }
        for n, emp in enumerate(todos):
            emp.intereses.set(Interes.objects.filter(nombre__in=intereses[emp.nombre]))
            Comuna.objects.filter(pk=emp.comuna_id).update(activa=True)  # para que aparezca en el buscador
            RegistroVisita.objects.bulk_create(
                RegistroVisita(emprendimiento=emp, comuna=emp.comuna, idioma=("es", "es", "en", "pt")[i % 4],
                               fecha_hora=timezone.now() - timedelta(days=i % 14, hours=i % 9))
                for i in range(30 - 4 * n))
        hospedaje = Categoria.objects.get(nombre="Hospedaje")
        RegistroBusqueda.objects.bulk_create(
            RegistroBusqueda(comuna=emp.comuna, categoria=hospedaje if i % 2 else None, personas=2 + i % 4,
                             intereses=intereses[emp.nombre], presupuesto_max=PRESUPUESTO_DEMO,
                             cantidad_resultados=i % 5, fecha_hora=timezone.now() - timedelta(days=i))
            for n, emp in enumerate(todos) for i in range(9 - n))
        Emprendimiento.objects.filter(pk__in=[formales[0].pk, formales[1].pk]).update(destacado=True)

    # --- Reservas y evaluaciones ------------------------------------------------
    def _reserva(self, viajero, modalidad, desde, noches, personas, estado, adicionales=(),
                 **extra):
        emp = modalidad.emprendimiento
        inicio = self.hoy + timedelta(days=desde)
        fin = inicio + timedelta(days=noches if emp.tipo == "ALOJAMIENTO" else 0)
        cot = calcular_total(modalidad, inicio, fin, personas, adicionales)
        reserva = Reserva.objects.create(
            viajero=viajero, modalidad=modalidad, fecha_inicio=inicio, fecha_fin=fin,
            cantidad_personas=personas, precio_unitario=modalidad.precio,
            tipo_precio=modalidad.tipo_precio, politica_cancelacion=emp.politica_cancelacion,
            hora_inicio_servicio=(emp.hora_ingreso if emp.tipo == "ALOJAMIENTO"
                                  else modalidad.hora_inicio or time(9, 0)),
            subtotal_modalidad=cot.subtotal_modalidad, total_adicionales=cot.total_adicionales,
            total_estimado=cot.total_estimado, estado=estado, **extra)
        for linea in cot.lineas_adicionales:
            ReservaAdicional.objects.create(
                reserva=reserva, adicional=linea["adicional"], cantidad=linea["cantidad"],
                precio_unitario=linea["precio_unitario"], tipo_cobro=linea["tipo_cobro"],
                subtotal=linea["subtotal"])
        if estado == "ACEPTADA":
            dias = max((fin - inicio).days, 1)
            for i in range(dias):
                Disponibilidad.objects.create(modalidad=modalidad,
                                              fecha=inicio + timedelta(days=i),
                                              estado="RESERVADA", reserva=reserva,
                                              origen="RESERVA")
        return reserva

    def _reservas_y_evaluaciones(self, cabanas, canopy, camping, alex, camila):
        ahora = timezone.now()
        c2, c4 = cabanas.modalidades.all()[:2]
        tinaja = cabanas.adicionales.get(nombre="Tinaja caliente")
        desayuno = cabanas.adicionales.get(nombre="Desayuno campestre")
        circ200, circ300 = canopy.modalidades.all()[:2]
        gopro = canopy.adicionales.get()
        sitio1 = camping.modalidades.first()

        # Futuras, en cada estado.
        self._reserva(alex, c4, 15, 2, 4, "PENDIENTE", [(tinaja, 1)],
                      mensaje_viajero="Llegamos cerca de las 18:00.")
        self._reserva(camila, c4, 16, 2, 3, "PENDIENTE")  # se cruza con la anterior (CP-03)
        self._reserva(alex, c2, 30, 2, 2, "ACEPTADA", [(tinaja, 1), (desayuno, 1)],
                      respondida_en=ahora, pago_recibido=True, pago_recibido_en=ahora)
        self._reserva(camila, circ300, 10, 0, 2, "ACEPTADA", [(gopro, 1)], respondida_en=ahora)
        self._reserva(alex, sitio1, 20, 3, 2, "RECHAZADA", respondida_en=ahora,
                      motivo_rechazo="Ese fin de semana el camping está cerrado por mantención.")
        self._reserva(camila, c2, 40, 1, 2, "CANCELADA_VIAJERO", cancelada_en=ahora,
                      estado_reembolso="NO_APLICA")
        self._reserva(alex, circ200, 5, 0, 3, "CANCELADA_PRESTADOR", cancelada_en=ahora,
                      motivo_cancelacion="Alerta meteorológica por viento.",
                      porcentaje_devolucion=100, estado_reembolso="PENDIENTE")

        # Finalizadas (pasadas) con evaluaciones.
        evaluaciones = [
            (alex, c4, -20, 2, 4, 5, "PUBLICADA", "Hermoso lugar, la tinaja fue lo mejor.",
             "¡Gracias por visitarnos, Alex!"),
            (camila, c2, -40, 1, 2, 4, "PUBLICADA", "Muy limpio y tranquilo.", ""),
            (alex, c2, -60, 2, 2, 5, "PUBLICADA", "", ""),
            (camila, c4, -8, 1, 3, 3, "PENDIENTE", "Bien, aunque el camino estaba difícil.", ""),
            (alex, circ300, -15, 0, 2, 5, "PUBLICADA", "Adrenalina pura y guías muy atentos.", ""),
            (camila, circ200, -25, 0, 2, 4, "PUBLICADA", "Corto pero entretenido.", ""),
        ]
        for viajero, mod, desde, noches, pers, nota, estado, texto, respuesta in evaluaciones:
            r = self._reserva(viajero, mod, desde, noches, pers, "ACEPTADA",
                              respondida_en=ahora, pago_recibido=True, pago_recibido_en=ahora)
            self._evaluar(r, nota, texto, estado, respuesta)
        # Finalizada sin evaluar (para probar "Evaluar experiencia").
        self._reserva(camila, c4, -3, 1, 2, "ACEPTADA", respondida_en=ahora)

    def _evaluar(self, reserva, nota, texto, estado, respuesta="", motivo=""):
        """El mismo camino de una evaluación real: llega a "Reseñas por revisar" y BioTour la modera."""
        e = Evaluacion.objects.create(
            reserva=reserva, emprendimiento=reserva.modalidad.emprendimiento, viajero=reserva.viajero,
            calificacion_general=nota, atencion=nota, limpieza=max(nota - 1, 1), cumplimiento=nota,
            comentario=texto, respuesta_prestador=respuesta,
            respuesta_estado="PUBLICADA" if respuesta else "")
        enviar_a_moderacion(e)
        if estado == "PUBLICADA":
            publicar(e.resena, self.admin)
        elif estado == "RECHAZADA":
            rechazar(e.resena, self.admin, motivo)

    def _resenas_refugio(self, refugio):
        """Cinco reseñas bajas: abren el seguimiento de calidad que se ve en el panel (CC-12)."""
        ahora = timezone.now()
        viajeros = [self._usuario(f"{c}@demo.biotour.cl", n, "VIAJERO") for c, n in VIAJEROS]
        cabana = refugio.modalidades.get()
        resenas = [
            (5, "PUBLICADA", "Cabaña limpia y muy buena atención. Volveremos.", ""),
            (1, "PUBLICADA", "La cabaña estaba sucia y nadie nos recibió al llegar.", ""),
            (2, "PUBLICADA", "No había agua caliente y el desayuno no era lo ofrecido.", ""),
            (1, "PUBLICADA", "Cancelaron nuestra actividad sin aviso y no respondieron.", ""),
            (1, "PUBLICADA", "Nos cobraron un servicio que no se entregó.", ""),
            (3, "RECHAZADA", "Pésimos. Escríbanme al +56 9 1234 5678 y les cuento todo.",
             "Publica datos personales (número de teléfono)"),
        ]
        for i, (nota, estado, texto, motivo) in enumerate(resenas):
            r = self._reserva(viajeros[i % len(viajeros)], cabana, -70 + 10 * i, 2, 2, "ACEPTADA",
                              respondida_en=ahora, pago_recibido=True, pago_recibido_en=ahora)
            self._evaluar(r, nota, texto, estado, motivo=motivo)
