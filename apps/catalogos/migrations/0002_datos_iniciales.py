"""Datos iniciales del portal: comunas, categorías e intereses del prototipo y las tres políticas de cancelación."""
from django.db import migrations

COMUNAS = [
    ('Antuco', 'Volcán Antuco y Laguna del Laja'),
    ('Alto Biobío', 'Ralco y Lonquimay'),
    ('Santa Bárbara', 'Río Biobío'),
    ('Los Ángeles', 'Salto del Laja'),
    ('Quilleco', 'Canteras'),
]
CATEGORIAS = [
    ('Hospedaje', 'cama'), ('Gastronomía', 'cubiertos'), ('Lugares imperdibles', 'montana'),
    ('Eventos y ferias', 'calendario'), ('Emprendimientos locales', 'tienda'), ('Servicios turísticos', 'brujula'),
]
INTERESES = ['Naturaleza', 'Aventura', 'Gastronomía', 'Cultura local', 'Vida de campo', 'Fotografía']
POLITICAS = {
    'Flexible': ('Mayor flexibilidad para el viajero, favoreciendo la confianza y la decisión de reserva.',
                 [(24, 100), (0, 0)]),
    'Moderada': ('Equilibrio entre la flexibilidad del viajero y la planificación del prestador turístico.',
                 [(120, 100), (24, 50), (0, 0)]),
    'Estricta': ('Mayor protección para el prestador turístico frente a cancelaciones cercanas a la fecha reservada.',
                 [(336, 100), (168, 50), (0, 0)]),
}


def cargar(apps, schema_editor):
    Comuna = apps.get_model('catalogos', 'Comuna')
    Categoria = apps.get_model('catalogos', 'Categoria')
    Interes = apps.get_model('catalogos', 'Interes')
    Politica = apps.get_model('catalogos', 'PoliticaCancelacion')
    Tramo = apps.get_model('catalogos', 'TramoCancelacion')
    for nombre, sector in COMUNAS:
        Comuna.objects.get_or_create(nombre=nombre, defaults={'sector_principal': sector, 'etapa': 1})
    for nombre, icono in CATEGORIAS:
        Categoria.objects.get_or_create(nombre=nombre, defaults={'icono': icono})
    for nombre in INTERESES:
        Interes.objects.get_or_create(nombre=nombre)
    for nombre, (descripcion, tramos) in POLITICAS.items():
        politica, _ = Politica.objects.get_or_create(nombre=nombre, defaults={'descripcion': descripcion})
        for horas, porcentaje in tramos:
            Tramo.objects.get_or_create(politica=politica, horas_antes=horas,
                                        defaults={'porcentaje_reembolso': porcentaje})


class Migration(migrations.Migration):
    dependencies = [('catalogos', '0001_initial')]
    operations = [migrations.RunPython(cargar, migrations.RunPython.noop)]
