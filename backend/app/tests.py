import json

from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse

from .models import DemoDataset


class AuthApiTests(TestCase):
    def setUp(self):
        self.client = Client(enforce_csrf_checks=False)

    def test_user_can_register(self):
        response = self.client.post(
            reverse('auth-register'),
            data=json.dumps(
                {
                    'username': 'student',
                    'password': 'StrongPass123!',
                    'passwordConfirm': 'StrongPass123!',
                }
            ),
            content_type='application/json',
        )

        self.assertEqual(response.status_code, 201)
        self.assertTrue(User.objects.filter(username='student').exists())

    def test_datasets_require_authentication(self):
        response = self.client.get(reverse('demo-dataset-list'))
        self.assertEqual(response.status_code, 401)


class DemoDatasetApiTests(TestCase):
    def setUp(self):
        self.client = Client(enforce_csrf_checks=False)
        User.objects.create_user(username='demo', password='StrongPass123!')
        self.dataset = DemoDataset.objects.create(
            title='Тестовый набор',
            description='Описание',
            data=[{'x': 1, 'y': 2}],
        )

    def test_authenticated_user_can_get_dataset(self):
        self.client.login(username='demo', password='StrongPass123!')

        response = self.client.get(reverse('demo-dataset-detail', args=[self.dataset.id]))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['title'], 'Тестовый набор')
