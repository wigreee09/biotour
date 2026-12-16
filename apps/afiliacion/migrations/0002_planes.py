"""Los tres planes de afiliación de BioTour (prueba gratis de 15 días)."""
from django.db import migrations

PLANES = [
    ('P1', 'Presencia Digital', 24990,
     'Perfil completo, gestión de reservas y mayor visibilidad. Sin costo de comisión.'),
    ('P2', 'Impulso BioTour', 119990,
     'Todo lo del Plan 1 más un video mensual de difusión en las redes de BioTour.'),
    ('P3', 'BioTour a tu Medida', None,
     'Solución personalizada que se conversa con BioTour.'),
]


def cargar(apps, schema_editor):
    Plan = apps.get_model('afiliacion', 'Plan')
    for codigo, nombre, precio, descripcion in PLANES:
        Plan.objects.get_or_create(codigo=codigo, defaults={
            'nombre': nombre, 'precio_mensual': precio, 'descripcion': descripcion, 'dias_prueba': 15})


class Migration(migrations.Migration):
    dependencies = [('afiliacion', '0001_initial')]
    operations = [migrations.RunPython(cargar, migrations.RunPython.noop)]
