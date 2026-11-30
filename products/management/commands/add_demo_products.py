"""
Demo data for checking the pagination.

    python manage.py add_demo_products            # fills the catalog up to 112 products
    python manage.py add_demo_products --remove   # deletes the demo products
"""
from django.core.management.base import BaseCommand, CommandError

from products.models import Category, Product

PREFIX = 'demo-slipper-'
IMAGES = ['slipper-purple.svg', 'slipper-orange.svg', 'slipper-dark.svg']


class Command(BaseCommand):
    help = 'Adds demo products to the catalog (or removes them with --remove).'

    def add_arguments(self, parser):
        parser.add_argument('--total', type=int, default=112,
                            help='How many products the catalog should have (default: 112).')
        parser.add_argument('--remove', action='store_true', help='Delete the demo products.')

    def handle(self, *args, **options):
        if options['remove']:
            deleted = Product.objects.filter(slug__startswith=PREFIX).delete()[0]
            self.stdout.write(f'Removed {deleted} demo products.')
            return

        categories = list(Category.objects.all())
        if not categories:
            raise CommandError('Create at least one category first.')

        missing = max(options['total'] - Product.objects.count(), 0)
        added = number = 0
        while added < missing:
            number += 1
            _, created = Product.objects.get_or_create(
                slug=f'{PREFIX}{number}',
                defaults={
                    'category': categories[number % len(categories)],
                    'name': f'Demo Slipper {number}',
                    'price': 10 + number % 30,
                    'stock': number % 8,
                    'image': IMAGES[number % len(IMAGES)],
                    'description': 'A demo product for checking the pagination.',
                })
            added += created

        self.stdout.write(f'Added {added} demo products. '
                          f'The catalog now has {Product.objects.count()}.')
