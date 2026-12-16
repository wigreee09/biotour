"""
Disparadores (triggers) que garantizan desde la base de datos que un emprendimiento
es FORMAL o INFORMAL, nunca ambos.
"""
from django.db import migrations

FORMAL = """
CREATE TRIGGER trg_formal_valida_tipo BEFORE INSERT ON emprendimiento_formal
FOR EACH ROW
BEGIN
  IF (SELECT tipo_formalizacion FROM emprendimiento WHERE id_emprendimiento = NEW.id_emprendimiento) <> 'FORMAL' THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'El emprendimiento no esta registrado como FORMAL';
  END IF;
END
"""
INFORMAL = """
CREATE TRIGGER trg_informal_valida_tipo BEFORE INSERT ON emprendimiento_informal
FOR EACH ROW
BEGIN
  IF (SELECT tipo_formalizacion FROM emprendimiento WHERE id_emprendimiento = NEW.id_emprendimiento) <> 'INFORMAL' THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'El emprendimiento no esta registrado como INFORMAL';
  END IF;
END
"""


class Migration(migrations.Migration):
    dependencies = [('emprendimientos', '0001_initial')]
    operations = [
        migrations.RunSQL(FORMAL, 'DROP TRIGGER IF EXISTS trg_formal_valida_tipo'),
        migrations.RunSQL(INFORMAL, 'DROP TRIGGER IF EXISTS trg_informal_valida_tipo'),
    ]
