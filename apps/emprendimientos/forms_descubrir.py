"""Formulario de "Quiero descubrir" (HU-04)."""
from django import forms
from django.utils.translation import gettext_lazy as _

from apps.catalogos.models import Comuna, Interes

from .models import TipoServicio


class DescubrirForm(forms.Form):
    personas = forms.IntegerField(label=_('¿Cuántas personas viajan?'), min_value=1, max_value=30, initial=2)
    tipo = forms.ChoiceField(label=_('¿Qué buscan?'), required=False, choices=[
        ('', _('Alojamiento y actividades')),
        (TipoServicio.ALOJAMIENTO, _('Alojamiento')),
        (TipoServicio.EXPERIENCIA, _('Actividades y experiencias')),
    ])
    intereses = forms.ModelMultipleChoiceField(label=_('¿Qué les gusta?'), queryset=Interes.objects.all(),
                                               widget=forms.CheckboxSelectMultiple,
                                               error_messages={'required': _('Elige al menos un interés.')})
    presupuesto_max = forms.IntegerField(label=_('Presupuesto máximo por noche (CLP, opcional)'), required=False,
                                         min_value=0, max_value=5_000_000,
                                         widget=forms.NumberInput(attrs={'placeholder': _('Ej.: 60000'), 'step': 5000}))
    comuna = forms.ModelChoiceField(label=_('¿Alguna comuna en especial?'), queryset=Comuna.objects.filter(activa=True),
                                    required=False, empty_label=_('Cualquiera'))
