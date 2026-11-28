"""Cart tests. Run with:  python manage.py test"""
from django.test import TestCase

from .models import Order, Product

BUYER = {'customer_name': 'Ivan Koval', 'phone': '+380671234567', 'email': 'ivan@example.com'}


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
