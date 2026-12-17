"""Panel de BioTour: revisión de solicitudes de afiliación."""
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.afiliacion.models import EstadoSolicitud, Modalidad, SituacionTributaria, SolicitudAfiliacion
from apps.comun.correo import modo_prueba
from apps.cuentas.permisos import solo_administrador

from . import servicios
from .forms import AprobarFormalForm, ObservarForm, RechazarForm


@solo_administrador
def inicio(request):
    return redirect('panel:solicitudes')


@solo_administrador
def solicitudes(request):
    estado = request.GET.get('estado', 'por_revisar')
    situacion = request.GET.get('situacion', '')
    texto = request.GET.get('q', '').strip()

    consulta = SolicitudAfiliacion.objects.select_related('plan', 'comuna', 'categoria')
    if estado == 'por_revisar':
        consulta = consulta.filter(estado__in=servicios.ESTADOS_REVISABLES)
    elif estado in EstadoSolicitud.values:
        consulta = consulta.filter(estado=estado)
    if situacion in SituacionTributaria.values:
        consulta = consulta.filter(situacion_tributaria=situacion)
    if texto:
        consulta = consulta.filter(Q(nombre_emprendimiento__icontains=texto) |
                                   Q(nombre_responsable__icontains=texto) | Q(rut_solicitante__icontains=texto))

    contexto = {
        'seccion': 'solicitudes',
        'solicitudes': consulta.order_by('fecha_postulacion'),
        'estado': estado, 'situacion': situacion, 'q': texto,
        'estados': EstadoSolicitud.choices, 'situaciones': SituacionTributaria.choices,
        'por_revisar': SolicitudAfiliacion.objects.filter(estado__in=servicios.ESTADOS_REVISABLES).count(),
    }
    return render(request, 'panel/solicitudes_lista.html', contexto)


@solo_administrador
def solicitud_detalle(request, pk):
    solicitud = get_object_or_404(SolicitudAfiliacion.objects.select_related('plan', 'comuna', 'categoria'), pk=pk)
    enlace = servicios.enlace_pendiente(solicitud)
    contexto = {
        'seccion': 'solicitudes',
        'solicitud': solicitud,
        'puede_reenviar': servicios.puede_reenviar(solicitud),
        'falta_abrir': enlace is not None,
        # Solo en desarrollo y sin correo configurado: permite probar el flujo completo.
        'enlace_prueba': enlace if modo_prueba() else None,
        'revisable': solicitud.estado in servicios.ESTADOS_REVISABLES,
        'puede_formal': solicitud.situacion_tributaria == SituacionTributaria.CON_INICIO,
        'form_formal': AprobarFormalForm(),
        'form_observar': ObservarForm(),
        'form_rechazar': RechazarForm(),
    }
    return render(request, 'panel/solicitud_detalle.html', contexto)


@require_POST
@solo_administrador
def solicitud_resolver(request, pk):
    solicitud = get_object_or_404(SolicitudAfiliacion, pk=pk)
    accion = request.POST.get('accion')
    try:
        if accion == 'aprobar_formal':
            form = AprobarFormalForm(request.POST)
            if not form.is_valid():
                raise ValidationError('Marca la casilla de verificación del inicio de actividades.')
            servicios.aprobar_solicitud(solicitud, request.user, Modalidad.FORMAL, inicio_verificado=True)
            messages.success(request, f'{solicitud.nombre_emprendimiento} fue aprobado como FORMAL.')
        elif accion == 'aprobar_informal':
            servicios.aprobar_solicitud(solicitud, request.user, Modalidad.INFORMAL)
            messages.success(request, f'{solicitud.nombre_emprendimiento} fue aprobado como INFORMAL.')
        elif accion == 'observar':
            form = ObservarForm(request.POST)
            if not form.is_valid():
                raise ValidationError('Marca los campos a corregir y explica el motivo (mínimo 10 caracteres).')
            servicios.observar_solicitud(solicitud, request.user, form.cleaned_data['campos'],
                                         form.cleaned_data['motivo'])
            messages.success(request, 'La solicitud quedó observada: el emprendedor debe corregirla.')
        elif accion == 'rechazar':
            form = RechazarForm(request.POST)
            if not form.is_valid():
                raise ValidationError('Indica el motivo del rechazo (mínimo 10 caracteres).')
            servicios.rechazar_solicitud(solicitud, request.user, form.cleaned_data['motivo'])
            messages.success(request, 'La solicitud fue rechazada.')
        else:
            raise ValidationError('Acción no válida.')
    except ValidationError as error:
        messages.error(request, ' '.join(error.messages))
        return redirect('panel:solicitud', pk=pk)
    if getattr(solicitud, 'correo_enviado', None) is False:
        messages.error(request, 'La decisión quedó guardada, pero el correo al emprendedor no salió. '
                                'Envíalo de nuevo desde aquí.')
        return redirect('panel:solicitud', pk=pk)
    if modo_prueba():
        return redirect('panel:solicitud', pk=pk)  # ahí está el enlace que iba en el correo
    return redirect('panel:solicitudes')


@require_POST
@solo_administrador
def solicitud_reenviar(request, pk):
    """Envía otra vez la respuesta de BioTour, con un enlace vigente si al emprendedor le falta un paso."""
    solicitud = get_object_or_404(SolicitudAfiliacion, pk=pk)
    if not servicios.puede_reenviar(solicitud):
        messages.error(request, 'Esta solicitud no tiene un correo para enviar de nuevo.')
    elif not servicios.enviar_correo_resolucion(solicitud):
        messages.error(request, 'El correo no salió. Revisa la configuración del correo e intenta de nuevo.')
    elif modo_prueba():
        messages.success(request, 'Modo de prueba: el correo quedó en la ventana donde se ejecuta el servidor.')
    else:
        messages.success(request, f'Se envió de nuevo el correo a {solicitud.email_contacto}.')
    return redirect('panel:solicitud', pk=pk)
