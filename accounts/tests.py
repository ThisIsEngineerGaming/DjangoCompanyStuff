"""Registration and login tests. Run with:  python manage.py test"""
from django.test import TestCase

from . import store

NEW_USER = {'username': 'Olena', 'email': 'olena@example.com',
            'password': 'secret-pass-1', 'password_confirm': 'secret-pass-1'}
CREDENTIALS = {'username': 'Olena', 'password': 'secret-pass-1'}
GREETING = 'Добрий день, Olena!'


class AccountTests(TestCase):
    def setUp(self):
        store.clear()
        self.addCleanup(store.clear)

    def test_guest_is_sent_to_login(self):
        self.assertRedirects(self.client.get('/'), '/login/')
        self.assertEqual(self.client.head('/').status_code, 302)

    def test_register_logs_in_at_once(self):
        self.assertRedirects(self.client.post('/register/', NEW_USER), '/')
        self.assertContains(self.client.get('/'), GREETING)
        self.assertNotEqual(store.get_user('olena')['password'], NEW_USER['password'])

    def test_bad_registration(self):
        for changes in ({'password_confirm': 'other-pass-1'}, {'email': 'bad'},
                        {'username': 'a b'}, {'password': '123', 'password_confirm': '123'}):
            response = self.client.post('/register/', {**NEW_USER, **changes})
            self.assertTrue(response.context['form'].errors, changes)
        self.assertIsNone(store.get_user('olena'))

    def test_login_and_email_are_unique(self):
        self.client.post('/register/', NEW_USER)
        self.client.post('/logout/')
        response = self.client.post(
            '/register/', {**NEW_USER, 'username': 'OLENA', 'email': 'a@example.com'})
        self.assertContains(response, 'This login is already taken.')
        response = self.client.post(
            '/register/', {**NEW_USER, 'username': 'other', 'email': 'OLENA@example.com'})
        self.assertContains(response, 'This email is already registered.')

    def test_login_and_logout(self):
        self.client.post('/register/', NEW_USER)
        self.client.post('/logout/')
        self.assertRedirects(self.client.get('/'), '/login/')
        response = self.client.post('/login/', {**CREDENTIALS, 'password': 'wrong'})
        self.assertContains(response, 'Wrong login or password.')
        self.assertRedirects(self.client.post('/login/', CREDENTIALS), '/')
        self.assertContains(self.client.get('/'), GREETING)

    def test_logout_needs_post(self):
        self.assertEqual(self.client.get('/logout/').status_code, 405)

    def test_old_session_is_rejected_after_restart(self):
        self.client.post('/register/', NEW_USER)
        store.clear()  # what a restart does
        self.assertRedirects(self.client.get('/'), '/login/')
        store.create_user('Olena', 'new@example.com', 'another-pass-1')
        self.assertRedirects(self.client.get('/'), '/login/')
