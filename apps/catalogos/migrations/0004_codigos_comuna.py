"""Las 33 comunas de la región con el código que usa Reservas.

Las 5 comunas del Portal solo reciben su código. Las demás quedan inactivas: los buscadores del Portal
siguen mostrando las mismas de siempre y BioTour las activa cuando llegue a ellas.
"""
from django.db import migrations

from apps.comun.constantes import Comuna as Codigos


def cargar(apps, schema_editor):
    Comuna = apps.get_model('catalogos', 'Comuna')
    for codigo, nombre in Codigos.choices:
        comuna = Comuna.objects.filter(nombre=nombre).first()
        if comuna is None:
            comuna = Comuna(nombre=nombre, etapa=2, activa=False)
        comuna.codigo = codigo
        comuna.save()


class Migration(migrations.Migration):
    dependencies = [('catalogos', '0003_comuna_codigo')]
    operations = [migrations.RunPython(cargar, migrations.RunPython.noop)]
