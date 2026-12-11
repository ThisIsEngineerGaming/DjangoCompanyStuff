from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('products', '0002_seed_catalog')]
    operations = [
        migrations.AddField(
            model_name='product',
            name='photo',
            field=models.ImageField(blank=True, upload_to='products/',
                                    help_text='Photo of the product or service. Shown instead of the drawing.'),
        ),
    ]
