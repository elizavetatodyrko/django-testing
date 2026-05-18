from http import HTTPStatus

from django.contrib.auth import get_user_model
from django.test import TestCase, Client
from django.urls import reverse

from notes.models import Note

User = get_user_model()


class TestRoutes(TestCase):
    """Тесты маршрутов приложения."""

    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create(username='Автор')
        cls.reader = User.objects.create(username='Читатель')
        cls.note = Note.objects.create(
            title='Заголовок заметки',
            text='Текст заметки',
            slug='test-note',
            author=cls.author,
        )
        cls.author_client = Client()
        cls.author_client.force_login(cls.author)
        cls.reader_client = Client()
        cls.reader_client.force_login(cls.reader)

        cls.home_url = reverse('notes:home')
        cls.login_url = reverse('users:login')
        cls.signup_url = reverse('users:signup')
        cls.list_url = reverse('notes:list')
        cls.add_url = reverse('notes:add')
        cls.success_url = reverse('notes:success')
        cls.detail_url = reverse('notes:detail', args=(cls.note.slug,))
        cls.edit_url = reverse('notes:edit', args=(cls.note.slug,))
        cls.delete_url = reverse('notes:delete', args=(cls.note.slug,))

    def test_public_pages_availability(self):
        """Проверяет доступность публичных страниц (только 200 OK)."""
        public_urls = [self.home_url, self.login_url, self.signup_url]
        for url in public_urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, HTTPStatus.OK)

    def test_protected_pages_redirect_for_anonymous(self):
        """Проверяет редирект анонима на защищённые страницы."""
        protected_urls = [
            self.list_url, self.add_url, self.success_url,
            self.detail_url, self.edit_url, self.delete_url
        ]
        for url in protected_urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertRedirects(response, f'{self.login_url}?next={url}')

    def test_protected_pages_availability_for_authenticated(self):
        """Проверяет доступность защищённых страниц для авторизованного."""
        protected_urls = [self.list_url, self.add_url, self.success_url]
        for url in protected_urls:
            with self.subTest(url=url):
                response = self.author_client.get(url)
                self.assertEqual(response.status_code, HTTPStatus.OK)

    def test_edit_delete_availability_for_author_and_reader(self):
        """Проверяет доступность страниц редактирования и удаления."""
        users_and_statuses = [
            (self.author_client, HTTPStatus.OK),
            (self.reader_client, HTTPStatus.NOT_FOUND),
        ]
        edit_delete_urls = [self.edit_url, self.delete_url]
        for client, expected_status in users_and_statuses:
            for url in edit_delete_urls:
                with self.subTest(client=client, url=url):
                    response = client.get(url)
                    self.assertEqual(response.status_code, expected_status)
