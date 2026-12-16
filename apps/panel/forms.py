"""Formularios del panel de BioTour."""
from django import forms

from .servicios import CAMPOS_OBSERVABLES


class AprobarFormalForm(forms.Form):
    inicio_verificado = forms.BooleanField(
        label='Verifiqué en el SII que este RUT tiene inicio de actividades', required=True)


class ObservarForm(forms.Form):
    campos = forms.MultipleChoiceField(label='Campos que debe corregir', choices=list(CAMPOS_OBSERVABLES.items()),
                                       widget=forms.CheckboxSelectMultiple)
    motivo = forms.CharField(label='Qué debe corregir', widget=forms.Textarea(attrs={'rows': 3}), min_length=10)


class RechazarForm(forms.Form):
    motivo = forms.CharField(label='Motivo del rechazo', widget=forms.Textarea(attrs={'rows': 3}), min_length=10)
