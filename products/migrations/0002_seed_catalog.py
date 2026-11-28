"""Fills the new tables with the catalog that used to live only in data.py."""
from django.db import migrations
from django.utils.text import slugify

from products.data import SECTIONS

# Extra information for the product pages:
# slug: (material, sole, colour, sizes, care, warranty, stock, full description)
EXTRA = {
    'cloud-walker': ('Soft velour', 'Non-slip rubber', 'Purple', '36-41', 'Hand wash at 30 °C', 12, 15,
                     'A memory-foam insole takes the shape of your foot, so long days at home stay comfortable.'),
    'winter-rink': ('Wool blend with fleece lining', 'Ribbed rubber', 'Orange', '36-41', 'Spot clean only', 12, 8,
                    'Made for cold floors: a thick fleece lining keeps warmth in and the ribbed sole grips tiles.'),
    'rose-petal': ('Satin', 'Thin suede', 'Purple', '35-40', 'Wipe with a damp cloth', 6, 0,
                   'A light open slipper for warm evenings.'),
    'sofa-captain': ('Felt', 'Firm EVA', 'Dark grey', '40-46', 'Brush clean', 12, 11,
                     'A wide fit with room for thick socks and a sole firm enough for the kitchen run.'),
    'morning-coffee': ('Breathable cotton', 'Flexible rubber', 'Purple', '40-45', 'Machine wash at 30 °C', 6, 20,
                       'Easy to slip on while the kettle boils.'),
    'night-owl': ('Microfibre', 'Soft silent foam', 'Dark grey', '39-46', 'Hand wash', 12, 5,
                  'The soft foam sole muffles your steps at night.'),
    'tiny-steps': ('Cotton and felt', 'Grippy rubber dots', 'Orange', '24-33', 'Machine wash at 30 °C', 6, 25,
                   'Bright, light and grippy for children who never walk slowly.'),
    'puddle-jumper': ('Quick-dry polyester', 'Water-resistant rubber', 'Dark grey', '26-35', 'Machine wash, air dry', 6, 14,
                      'Dries quickly after splashes and washing.'),
    'cosy-socks': ('80% cotton, 20% wool', '', 'Mixed', 'One size', 'Machine wash at 30 °C', 0, 40,
                   'Warm socks that fit under any of our slippers.'),
    'slipper-care-kit': ('Natural bristle brush, 100 ml cleaner', '', '', '', 'Keep the bottle closed', 0, 0,
                         'Everything needed to refresh fabric and soles.'),
}


def seed(apps, schema_editor):
    Category = apps.get_model('products', 'Category')
    Product = apps.get_model('products', 'Product')
    subsections = SECTIONS['products']['subsections']
    for order, (category_slug, sub) in enumerate(subsections.items(), start=1):
        category = Category.objects.create(
            name=sub['title'], slug=category_slug, intro=sub['intro'], sort_order=order)
        for item in sub['items']:
            slug = slugify(item.name)
            material, sole, colour, sizes, care, warranty, stock, details = EXTRA[slug]
            Product.objects.create(
                category=category, name=item.name, slug=slug, price=item.price,
                old_price=item.old_price, description=item.description, image=item.image,
                tags_text=', '.join(item.tags), stock=stock, material=material, sole=sole,
                colour=colour, sizes=sizes, care=care, warranty_months=warranty, details=details)


def unseed(apps, schema_editor):
    slugs = SECTIONS['products']['subsections']
    apps.get_model('products', 'Category').objects.filter(slug__in=slugs).delete()


class Migration(migrations.Migration):
    dependencies = [('products', '0001_initial')]
    operations = [migrations.RunPython(seed, unseed)]
