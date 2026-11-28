"""Run with:  python manage.py test"""
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from products.models import Category, Order, Product

BUYER = {'customer_name': 'Ivan Koval', 'phone': '+380671234567', 'email': 'ivan@example.com'}


class SiteTests(TestCase):
    """The catalog migration fills the test database too."""

    def test_pages_open(self):
        self.assertEqual(Product.objects.count(), 10)
        # '/' needs a login, it is checked in accounts/tests.py.
        urls = ['/news/', '/management/', '/about/', '/contacts/', '/products/', '/complaint/']
        urls += [f'/products/{c.slug}/' for c in Category.objects.all()]
        for product in Product.objects.all():
            urls += [f'/product/{product.slug}/', f'/product/{product.slug}/buy/']
        for url in urls:
            self.assertEqual(self.client.get(url).status_code, 200, url)
        self.assertEqual(self.client.get('/product/nothing/').status_code, 404)

    def test_product_page_shows_database_data(self):
        response = self.client.get('/product/cloud-walker/')
        for text in ('Soft velour', 'Non-slip rubber', 'Add to cart', 'Make a complaint'):
            self.assertContains(response, text)

    def test_empty_catalog(self):
        Category.objects.all().delete()
        self.assertContains(self.client.get('/products/'), 'No products yet.')

    def test_buy_saves_order_and_reduces_stock(self):
        response = self.client.post('/product/cloud-walker/buy/', {**BUYER, 'quantity': 2})
        self.assertRedirects(response, '/product/cloud-walker/')
        self.assertEqual(Product.objects.get(slug='cloud-walker').stock, 13)
        order = Order.objects.get()
        self.assertEqual((order.quantity, order.total), (2, 58))

    def test_cannot_buy_more_than_stock(self):
        response = self.client.post('/product/night-owl/buy/', {**BUYER, 'quantity': 6})
        self.assertContains(response, 'Only 5 left in stock.')
        response = self.client.post('/product/rose-petal/buy/', {**BUYER, 'quantity': 1})
        self.assertContains(response, 'sold out')
        self.assertFalse(Order.objects.exists())

    def test_buy_form_validation(self):
        bad = {'customer_name': '', 'phone': '12', 'email': 'x@y', 'quantity': 0}
        response = self.client.post('/product/cloud-walker/buy/', bad)
        self.assertEqual(set(response.context['form'].errors), set(bad))
        self.assertFalse(Order.objects.exists())


class PanelTests(TestCase):
    def setUp(self):
        User.objects.create_user('boss', password='pass-for-tests', is_staff=True)
        User.objects.create_user('guest', password='pass-for-tests')
        self.url = reverse('panel')

    def post(self, action, **data):
        return self.client.post(self.url, {'action': action, **data})

    def product_data(self, prefix, **changes):
        data = {'category': Category.objects.first().pk, 'name': 'Test Pair', 'slug': 'test-pair',
                'price': '10', 'stock': '3', 'description': 'For tests.', 'warranty_months': '0'}
        return {f'{prefix}-{key}': value for key, value in {**data, **changes}.items()}

    def test_only_staff_can_use_the_panel(self):
        self.assertEqual(self.client.get(self.url).status_code, 302)
        self.client.login(username='guest', password='pass-for-tests')
        self.assertEqual(self.post('delete_product', id=1).status_code, 302)
        self.assertEqual(Product.objects.count(), 10)
        self.client.login(username='boss', password='pass-for-tests')
        self.assertContains(self.client.get(self.url), 'Cloud Walker')

    def test_login_page(self):
        response = self.client.post(reverse('panel-login'),
                                    {'username': 'boss', 'password': 'pass-for-tests'})
        self.assertRedirects(response, self.url)

    def test_category_crud(self):
        self.client.login(username='boss', password='pass-for-tests')
        data = {'name': 'Guests', 'slug': 'guests', 'sort_order': 9}
        self.post('create_category', **{f'new-category-{k}': v for k, v in data.items()})
        category = Category.objects.get(slug='guests')
        data['name'] = 'Visitors'
        self.post('update_category', id=category.pk, **{f'edit-{k}': v for k, v in data.items()})
        category.refresh_from_db()
        self.assertEqual(category.name, 'Visitors')
        self.post('delete_category', id=category.pk)
        self.assertFalse(Category.objects.filter(pk=category.pk).exists())

    def test_product_crud(self):
        self.client.login(username='boss', password='pass-for-tests')
        self.post('create_product', **self.product_data('new-product'))
        product = Product.objects.get(slug='test-pair')
        edit_page = self.client.get(self.url, {'edit': 'product', 'id': product.pk})
        self.assertContains(edit_page, f'Edit product #{product.pk}')
        self.post('update_product', id=product.pk, **self.product_data('edit', price='12'))
        product.refresh_from_db()
        self.assertEqual(product.price, 12)
        self.assertContains(self.client.get('/product/test-pair/'), 'For tests.')
        self.post('delete_product', id=product.pk)
        self.assertFalse(Product.objects.filter(pk=product.pk).exists())

    def test_invalid_data_is_not_saved(self):
        self.client.login(username='boss', password='pass-for-tests')
        for changes in ({'price': 'abc'}, {'price': '-1'}, {'slug': 'cloud-walker'},
                        {'old_price': '5'}):
            response = self.post('create_product', **self.product_data('new-product', **changes))
            self.assertContains(response, 'Not saved.')
        self.assertEqual(Product.objects.count(), 10)

    def test_bad_requests(self):
        self.client.login(username='boss', password='pass-for-tests')
        self.assertEqual(self.post('explode').status_code, 400)
        self.assertEqual(self.post('delete_product', id='abc').status_code, 404)

    def test_orders(self):
        self.client.post('/product/cloud-walker/buy/', {**BUYER, 'quantity': 1})
        order = Order.objects.get()
        self.client.login(username='boss', password='pass-for-tests')
        self.post('update_order', id=order.pk, status='shipped')
        order.refresh_from_db()
        self.assertEqual(order.status, 'shipped')
        # An order survives the deletion of its product.
        self.post('delete_product', id=order.product.pk)
        order.refresh_from_db()
        self.assertEqual((order.product, order.product_name), (None, 'Cloud Walker'))
        self.post('delete_order', id=order.pk)
        self.assertFalse(Order.objects.exists())
