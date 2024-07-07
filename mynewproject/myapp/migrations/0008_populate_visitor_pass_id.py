from django.db import migrations, models
import uuid

def populate_visitor_pass_id(apps, schema_editor):
    Extractedtext = apps.get_model('myapp', 'Extractedtext')
    for obj in Extractedtext.objects.all():
        obj.visitor_pass_id = uuid.uuid4()
        obj.save()

class Migration(migrations.Migration):

    dependencies = [
        ('myapp', '0007_extractedtext_visitor_pass_id'),  # Update with the actual previous migration file name
    ]

    operations = [
        migrations.RunPython(populate_visitor_pass_id),
        migrations.AlterField(
            model_name='extractedtext',
            name='visitor_pass_id',
            field=models.UUIDField(default=uuid.uuid4, unique=True),
        ),
    ]