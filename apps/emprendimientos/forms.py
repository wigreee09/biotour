"""Formulario de filtros del buscador público (HU-01)."""
from django import forms
from django.utils.translation import gettext_lazy as _

from apps.afiliacion.models import Modalidad
from apps.catalogos.models import Categoria, Comuna, Interes

from .precios import PRESUPUESTOS


class FiltroBusquedaForm(forms.Form):
    q = forms.CharField(label=_('Buscar'), required=False, max_length=80,
                        widget=forms.TextInput(attrs={'placeholder': _('Nombre o palabra clave')}))
    comuna = forms.ModelChoiceField(label=_('Comuna'), queryset=Comuna.objects.filter(activa=True),
                                    required=False, empty_label=_('Todas las comunas'))
    categoria = forms.ModelChoiceField(label=_('Categoría'), queryset=Categoria.objects.all(),
                                       required=False, empty_label=_('Todas las categorías'))
    intereses = forms.ModelMultipleChoiceField(label=_('Intereses'), queryset=Interes.objects.all(),
                                               required=False, widget=forms.CheckboxSelectMultiple)
    presupuesto = forms.TypedChoiceField(label=_('Presupuesto'), required=False, coerce=int, empty_value=None,
                                         choices=[('', _('Cualquier presupuesto'))] + PRESUPUESTOS)
    reserva_en_linea = forms.BooleanField(label=_('Solo con reserva en línea'), required=False)

    def filtros(self):
        """Devuelve los filtros limpios (o vacíos si el formulario no es válido)."""
        if not self.is_valid():
            return {}
        d = self.cleaned_data
        return {
            'q': d.get('q', '').strip(),
            'comuna': d.get('comuna'),
            'categoria': d.get('categoria'),
            'intereses': list(d.get('intereses') or []),
            'modalidad': Modalidad.FORMAL if d.get('reserva_en_linea') else None,
            'presupuesto': d.get('presupuesto'),
        }
