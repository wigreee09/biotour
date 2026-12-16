"""Referencia única de cada pago, pagos en revisión y órdenes de Mercado Pago de prueba."""
import uuid

import django.db.models.deletion
from django.db import migrations, models


def completar_referencias(apps, schema_editor):
    Pago = apps.get_model('membresias', 'PagoMembresia')
    for pk in Pago.objects.filter(referencia__isnull=True).values_list('pk', flat=True):
        Pago.objects.filter(pk=pk).update(referencia=uuid.uuid4())


class Migration(migrations.Migration):

    dependencies = [('membresias', '0002_suscripcion_cancelacion_solicitada_en_and_more')]

    operations = [
        migrations.AddField('pagomembresia', 'en_revision', models.BooleanField(default=False)),
        # En tres pasos, para que los pagos ya existentes reciban cada uno su propia referencia.
        migrations.AddField('pagomembresia', 'referencia', models.UUIDField(null=True, editable=False)),
        migrations.RunPython(completar_referencias, migrations.RunPython.noop),
        migrations.AlterField('pagomembresia', 'referencia',
                              models.UUIDField(default=uuid.uuid4, editable=False, unique=True)),
        migrations.CreateModel(
            name='OrdenPago',
            fields=[
                ('id_orden', models.AutoField(primary_key=True, serialize=False)),
                ('clave', models.UUIDField(default=uuid.uuid4, editable=False, help_text='Clave de idempotencia',
                                           unique=True)),
                ('modo', models.CharField(default='test', max_length=8)),
                ('mp_id', models.CharField(blank=True, max_length=60, null=True, unique=True)),
                ('checkout_url', models.URLField(blank=True, max_length=1000)),
                ('estado', models.CharField(default='local', max_length=40)),
                ('payload', models.JSONField(default=dict, help_text='Solicitud enviada, sin credenciales')),
                ('creada', models.DateTimeField(auto_now_add=True)),
                ('actualizada', models.DateTimeField(auto_now=True)),
                ('pago', models.ForeignKey(db_column='id_pago', on_delete=django.db.models.deletion.PROTECT,
                                           related_name='ordenes', to='membresias.pagomembresia')),
            ],
            options={'verbose_name': 'orden de pago', 'verbose_name_plural': 'órdenes de pago',
                     'db_table': 'orden_pago', 'ordering': ['pk']},
        ),
    ]
