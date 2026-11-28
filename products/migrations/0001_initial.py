from django.core.validators import MinValueValidator, RegexValidator
from django.db import migrations, models


def pk():
    return models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')


def money(**options):
    return models.DecimalField(max_digits=8, decimal_places=2, **options)


def text(length, **options):
    return models.CharField(max_length=length, **options)


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name='Category',
            fields=[
                ('id', pk()),
                ('name', text(60, unique=True)),
                ('slug', models.SlugField(unique=True, help_text='Used in the address, e.g. "women".')),
                ('intro', text(200, blank=True)),
                ('sort_order', models.PositiveSmallIntegerField(default=0)),
            ],
            options={'ordering': ['sort_order', 'name'], 'verbose_name_plural': 'categories'},
        ),
        migrations.CreateModel(
            name='Product',
            fields=[
                ('id', pk()),
                ('name', text(100)),
                ('slug', models.SlugField(unique=True, help_text='Used in the address, e.g. "cloud-walker".')),
                ('price', money(validators=[MinValueValidator(0.01)])),
                ('old_price', money(null=True, blank=True, validators=[MinValueValidator(0.01)],
                                    help_text='Fill in when the product is on sale.')),
                ('stock', models.PositiveIntegerField(default=0, verbose_name='Pieces in stock')),
                ('image', text(100, blank=True, choices=[
                    ('', 'No picture'),
                    ('slipper-purple.svg', 'Purple slipper'),
                    ('slipper-orange.svg', 'Orange slipper'),
                    ('slipper-dark.svg', 'Dark slipper'),
                ])),
                ('tags_text', text(200, blank=True, help_text='Comma separated.', verbose_name='Tags')),
                ('description', text(250, verbose_name='Short description')),
                ('details', models.TextField(blank=True, verbose_name='Full description')),
                ('material', text(100, blank=True)),
                ('sole', text(100, blank=True)),
                ('colour', text(60, blank=True)),
                ('sizes', text(60, blank=True, validators=[
                    RegexValidator(r'^[\w ,./–-]*\Z', 'Use letters, digits, commas and dashes.')])),
                ('care', text(200, blank=True, verbose_name='Care instructions')),
                ('warranty_months', models.PositiveSmallIntegerField(default=0, verbose_name='Warranty (months)')),
                ('category', models.ForeignKey(on_delete=models.deletion.CASCADE,
                                               related_name='products', to='products.category')),
            ],
            options={'ordering': ['id']},
        ),
        migrations.CreateModel(
            name='Order',
            fields=[
                ('id', pk()),
                ('product_name', text(100)),
                ('unit_price', money()),
                ('quantity', models.PositiveSmallIntegerField(default=1)),
                ('customer_name', text(100)),
                ('phone', text(20)),
                ('email', models.EmailField(max_length=254)),
                ('status', text(10, default='new', choices=[
                    ('new', 'New'), ('shipped', 'Shipped'),
                    ('done', 'Completed'), ('cancelled', 'Cancelled')])),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('product', models.ForeignKey(null=True, on_delete=models.deletion.SET_NULL,
                                              related_name='orders', to='products.product')),
            ],
            options={'ordering': ['-id']},
        ),
    ]
