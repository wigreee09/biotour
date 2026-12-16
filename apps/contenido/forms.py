"""Formularios del panel de contenido."""
from django import forms

from apps.catalogos.models import Comuna
from apps.cuentas.validadores import validar_foto, validar_video
from apps.emprendimientos.models import TipoMedio

from .models import ContenidoPortal, Evento


class ContenidoForm(forms.ModelForm):
    class Meta:
        model = ContenidoPortal
        fields = ['seccion', 'tipo', 'archivo', 'titulo', 'orden']
        labels = {'seccion': 'Sección', 'tipo': 'Tipo', 'archivo': 'Archivo', 'titulo': 'Título (opcional)',
                  'orden': 'Orden'}

    def clean(self):
        datos = super().clean()
        archivo, tipo = datos.get('archivo'), datos.get('tipo')
        if archivo and tipo:
            try:
                (validar_video if tipo == TipoMedio.VIDEO else validar_foto)(archivo)
            except forms.ValidationError as error:
                self.add_error('archivo', error)
        return datos


class EventoForm(forms.ModelForm):
    class Meta:
        model = Evento
        fields = ['titulo', 'comuna', 'fecha_inicio', 'fecha_fin', 'descripcion', 'publicado']
        labels = {'titulo': 'Título', 'comuna': 'Comuna', 'fecha_inicio': 'Desde', 'fecha_fin': 'Hasta (opcional)',
                  'descripcion': 'Descripción', 'publicado': 'Publicar en el portal'}
        widgets = {'fecha_inicio': forms.DateInput(attrs={'type': 'date'}),
                   'fecha_fin': forms.DateInput(attrs={'type': 'date'}),
                   'descripcion': forms.Textarea(attrs={'rows': 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['comuna'].queryset = Comuna.objects.filter(activa=True)

    def clean(self):
        datos = super().clean()
        inicio, fin = datos.get('fecha_inicio'), datos.get('fecha_fin')
        if inicio and fin and fin < inicio:
            self.add_error('fecha_fin', 'La fecha de término no puede ser anterior a la de inicio.')
        return datos
