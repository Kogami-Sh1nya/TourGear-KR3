from django.db import migrations, models
from django.utils.text import slugify


def populate_slug(apps, schema_editor):
    Equipment = apps.get_model("equipment", "Equipment")
    for item in Equipment.objects.all():
        item.slug = slugify(item.inventory_code)
        item.save(update_fields=["slug"])


class Migration(migrations.Migration):
    dependencies = [("equipment", "0001_initial")]
    operations = [
        migrations.AddField(
            model_name="equipment",
            name="slug",
            field=models.SlugField(
                "Адрес", max_length=60, unique=True, null=True, blank=True
            ),
        ),
        migrations.RunPython(populate_slug, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="equipment",
            name="slug",
            field=models.SlugField(
                "Адрес", max_length=60, unique=True, blank=True
            ),
        ),
    ]
