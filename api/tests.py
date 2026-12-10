"""API tests. Run with:  python manage.py test api"""
from django.contrib.auth.models import User
from rest_framework.test import APITestCase

from products.models import Order, Product


class PublicApiTests(APITestCase):
    def get(self, url):
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200, url)
        return response.json()

    def test_every_public_collection_returns_json(self):
        counts = {'products': 10, 'categories': 4, 'news': 6, 'managers': 7,
                  'offices': 6, 'about-entries': 8}
        for name, count in counts.items():
            data = self.get(f'/api/v1/{name}/')
            self.assertEqual(data['count'], count, name)
            self.assertEqual(len(data['results']), count, name)

    def test_filters_search_ordering_and_pages(self):
        self.assertEqual(self.get('/api/v1/products/?category=women')['count'], 3)
        self.assertEqual(self.get('/api/v1/products/?in_stock=false')['count'], 2)
        self.assertEqual(self.get('/api/v1/products/?on_sale=true')['count'], 2)
        self.assertEqual(self.get('/api/v1/products/?search=quiet')['count'], 1)
        data = self.get('/api/v1/products/?ordering=-price&page_size=3')
        self.assertEqual(data['results'][0]['slug'], 'night-owl')
        self.assertEqual(len(data['results']), 3)
        self.assertIsNotNone(data['next'])
        self.assertEqual(self.get('/api/v1/categories/men/products/')['count'], 3)
        self.assertEqual(self.get('/api/v1/offices/?country=ukraine')['count'], 2)

    def test_one_product_and_404(self):
        data = self.get('/api/v1/products/cloud-walker/')
        self.assertEqual(data['category'], 'women')
        self.assertEqual(data['tags'], ['bestseller', 'memory foam'])
        self.assertEqual(self.client.get('/api/v1/products/nothing/').status_code, 404)

    def test_guest_cannot_change_data_or_see_orders(self):
        url = '/api/v1/products/cloud-walker/'
        self.assertEqual(self.client.patch(url, {'price': 1}).status_code, 403)
        self.assertEqual(self.client.delete(url).status_code, 403)
        self.assertEqual(self.client.get('/api/v1/orders/').status_code, 403)


class StaffApiTests(APITestCase):
    def setUp(self):
        self.client.force_authenticate(User.objects.create_user('boss', is_staff=True))

    def test_create_update_delete_product(self):
        response = self.client.post('/api/v1/products/', {
            'name': 'Test', 'slug': 'test', 'category': 'men', 'price': '10.00',
            'description': 'For tests.', 'tags_text': 'a, b'})
        self.assertEqual(response.status_code, 201, response.content)
        self.assertEqual(response.json()['tags'], ['a', 'b'])
        url = '/api/v1/products/test/'
        self.assertEqual(self.client.patch(url, {'old_price': '5.00'}).status_code, 400)
        self.assertEqual(self.client.patch(url, {'stock': 4}).json()['stock'], 4)
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertFalse(Product.objects.filter(slug='test').exists())

    def test_saving_a_product_back_keeps_its_tags(self):
        url = '/api/v1/products/cloud-walker/'
        data = {key: value for key, value in self.client.get(url).json().items() if value is not None}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, 200, response.content)
        self.assertEqual(response.json()['tags'], ['bestseller', 'memory foam'])

    def test_only_the_status_of_an_order_can_change(self):
        order = Order.objects.create(
            product_name='Night Owl', unit_price=36, quantity=2, customer_name='Ivan',
            phone='+380671234567', email='ivan@example.com')
        data = self.client.patch(f'/api/v1/orders/{order.pk}/',
                                 {'status': 'shipped', 'quantity': 9}).json()
        self.assertEqual((data['status'], data['quantity'], data['total']), ('shipped', 2, '72.00'))
        self.assertEqual(self.client.get('/api/v1/orders/?status=new').json()['count'], 0)
