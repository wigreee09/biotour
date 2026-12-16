"""Formularios del panel de gestión de emprendedores."""
from django import forms

from .gestion import MOTIVOS


class MotivoForm(forms.Form):
    motivo = forms.ChoiceField(label='Motivo', choices=MOTIVOS)
