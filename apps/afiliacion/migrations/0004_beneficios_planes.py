"""Beneficios y orden de los planes para "Mi plan" del Espacio Emprendedor (textos del módulo de Reservas)."""
from django.db import migrations

# (nombre, precio mensual o None = "a convenir", descripción, beneficios "Título: detalle")
PLANES = [
    ("Presencia Digital", 24990,
     "Tu emprendimiento visible, reservable y siempre disponible en BioTour.",
     "Perfil completo: galería de fotos, descripción, servicios, ubicación y más.\n"
     "Gestiona tus reservas: recibe, confirma y administra tus reservas desde tu calendario.\n"
     "Mayor visibilidad: sé parte de la red turística de BioTour y llega a más viajeros.\n"
     "Sin costo de comisión: recibe el 100 % del valor de tus reservas."),
    ("Impulso BioTour", 119990,
     "Presencia en la plataforma + difusión mensual para atraer más reservas y visitantes.",
     "Todo lo del Plan 1: tu perfil, gestión de reservas, calendario y 0 % de comisión.\n"
     "1 video mensual: producción y difusión de tu emprendimiento en las redes de BioTour "
     "(Instagram, Facebook, YouTube y TikTok).\n"
     "Mayor alcance y reservas: aumenta tu visibilidad, genera confianza y atrae más clientes."),
    ("BioTour a tu Medida", None,
     "Una solución integral, flexible y personalizada para potenciar al máximo tu "
     "emprendimiento.",
     "Estrategia personalizada: diseñamos junto a ti un plan según tus objetivos y temporada.\n"
     "Mayor producción audiovisual: más videos, reels o coberturas especiales (según tus "
     "necesidades).\n"
     "Campañas de alto impacto: difusión destacada en la plataforma y en nuestras redes.\n"
     "Acompañamiento continuo: asesoría estratégica y seguimiento para mejorar tus resultados."),
]


def cargar(apps, schema_editor):
    Plan = apps.get_model('afiliacion', 'Plan')
    for orden, (nombre, _precio, _descripcion, beneficios) in enumerate(PLANES, start=1):
        Plan.objects.filter(nombre=nombre).update(beneficios=beneficios, orden=orden)


class Migration(migrations.Migration):
    dependencies = [('afiliacion', '0003_plan_beneficios_plan_orden')]
    operations = [migrations.RunPython(cargar, migrations.RunPython.noop)]
