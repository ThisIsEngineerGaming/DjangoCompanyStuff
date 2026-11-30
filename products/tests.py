"""Cart and pagination tests. Run with:  python manage.py test"""
from django.test import TestCase

from .models import Category, Order, Product

BUYER = {'customer_name': 'Ivan Koval', 'phone': '+380671234567', 'email': 'ivan@example.com'}


def add_products(category, count):
    Product.objects.bulk_create(
        Product(category=category, name=f'Extra {n}', slug=f'extra-{n}', price=10,
                description='For tests.')
        for n in range(count))


class PaginationTests(TestCase):
    def setUp(self):
        # 10 products come from the migration, 112 in total.
        add_products(Category.objects.get(slug='women'), 102)

    def shown(self, response):
        return [p for c in response.context['catalog']['categories'] for p in c['products']]

    def test_catalog_has_five_pages(self):
        sizes, ids = [], []
        for number in range(1, 6):
            response = self.client.get('/products/', {'page': number})
            products = self.shown(response)
            sizes.append(len(products))
            ids += [p.pk for p in products]
        self.assertEqual(response.context['page_obj'].paginator.num_pages, 5)
        self.assertEqual(sizes, [25, 25, 25, 25, 12])
        self.assertEqual(len(set(ids)), 112)  # nothing is lost or repeated

    def test_totals_describe_the_whole_catalog(self):
        response = self.client.get('/products/')
        self.assertEqual(response.context['catalog']['summary']['total'], 112)
        self.assertEqual(response.context['catalog']['categories'][0]['total'], 105)
        self.assertContains(response, 'href="?page=2"')

    def test_category_pages(self):
        response = self.client.get('/products/women/', {'page': 5})  # 105 products
        self.assertEqual(len(response.context['page_obj']), 5)
        self.assertEqual(response.context['stats']['total'], 105)

    def test_wrong_page_number(self):
        for value, expected in (('abc', 1), ('99', 5), ('0', 5)):
            response = self.client.get('/products/', {'page': value})
            self.assertEqual(response.context['page_obj'].number, expected, value)

    def test_one_page_has_no_paginator(self):
        self.assertNotContains(self.client.get('/products/men/'), 'class="pagination"')


class CartTests(TestCase):
    def setUp(self):
        self.walker = Product.objects.get(slug='cloud-walker')  # $29, 15 in stock
        self.owl = Product.objects.get(slug='night-owl')        # $36, 5 in stock

    def add(self, product, quantity=1):
        return self.client.post(f'/cart/add/{product.slug}/', {'quantity': quantity})

    def cart(self):
        return self.client.session.get('cart', {})

    def test_add_update_remove(self):
        self.add(self.walker, 2)
        self.add(self.walker)
        self.add(self.owl)
        response = self.client.get('/cart/')
        self.assertEqual(response.context['total'], 123)
        self.assertContains(response, 'Cart (4)')
        self.client.post(f'/cart/update/{self.walker.pk}/', {'quantity': 1})
        self.client.post(f'/cart/update/{self.owl.pk}/', {'quantity': 0})
        self.assertEqual(self.cart(), {str(self.walker.pk): 1})

    def test_quantity_is_limited_by_stock(self):
        self.add(self.owl, 50)
        self.add(Product.objects.get(slug='rose-petal'))  # sold out
        self.assertEqual(self.cart(), {str(self.owl.pk): 5})

    def test_add_needs_post(self):
        self.assertEqual(self.client.get('/cart/add/night-owl/').status_code, 405)

    def test_checkout(self):
        self.add(self.walker, 2)
        self.add(self.owl)
        self.assertRedirects(self.client.post('/cart/', BUYER), '/cart/')
        self.assertEqual(Order.objects.count(), 2)
        self.assertEqual(Product.objects.get(pk=self.walker.pk).stock, 13)
        self.assertEqual(self.cart(), {})

    def test_checkout_saves_nothing_if_one_line_fails(self):
        self.add(self.walker, 2)
        self.add(self.owl, 3)
        Product.objects.filter(pk=self.owl.pk).update(stock=1)
        response = self.client.post('/cart/', BUYER)
        self.assertContains(response, 'Not enough stock for Night Owl')
        self.assertFalse(Order.objects.exists())
        self.assertEqual(Product.objects.get(pk=self.walker.pk).stock, 15)

    def test_invalid_contacts_and_deleted_product(self):
        self.add(self.walker)
        self.client.post('/cart/', {**BUYER, 'email': 'bad'})
        self.assertFalse(Order.objects.exists())
        self.walker.delete()
        self.assertContains(self.client.get('/cart/'), 'Your cart is empty.')
