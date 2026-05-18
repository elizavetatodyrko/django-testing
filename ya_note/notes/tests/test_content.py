from django.contrib.auth import get_user_model
from django.test import TestCase, Client
from django.urls import reverse

from notes.forms import NoteForm
from notes.models import Note

User = get_user_model()


class TestNotesListPage(TestCase):
    """Тесты страницы со списком заметок."""

    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create(username='Автор')
        cls.reader = User.objects.create(username='Другой пользователь')
        cls.author_client = Client()
        cls.author_client.force_login(cls.author)
        cls.reader_client = Client()
        cls.reader_client.force_login(cls.reader)
        cls.list_url = reverse('notes:list')
        cls.note = Note.objects.create(
            title='Заметка автора',
            text='Текст',
            slug='author-slug',
            author=cls.author,
        )

    def test_notes_in_object_list(self):
        """Проверяет наличие заметок в object_list для разных пользователей."""
        users_and_expected = (
            (self.author_client, True),
            (self.reader_client, False),
        )
        for client, expected in users_and_expected:
            with self.subTest(client=client):
                response = client.get(self.list_url)
                object_list = response.context.get('object_list', [])
                self.assertIs(self.note in object_list, expected)


class TestDetailPage(TestCase):
    """Тесты страницы детального просмотра заметки."""

    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create(username='Автор')
        cls.reader = User.objects.create(username='Читатель')
        cls.note = Note.objects.create(
            title='Тестовая заметка',
            text='Содержимое заметки',
            slug='test-detail-note',
            author=cls.author,
        )
        cls.detail_url = reverse('notes:detail', args=(cls.note.slug,))
        cls.author_client = Client()
        cls.author_client.force_login(cls.author)
        cls.reader_client = Client()
        cls.reader_client.force_login(cls.reader)

    def test_note_content_for_author(self):
        """Автор видит содержимое своей заметки."""
        response = self.author_client.get(self.detail_url)
        self.assertContains(response, self.note.title)
        self.assertContains(response, self.note.text)

    def test_note_content_for_other_user(self):
        """Другой пользователь получает 404 при попытке просмотра."""
        response = self.reader_client.get(self.detail_url)
        self.assertEqual(response.status_code, 404)

    def test_anonymous_user_redirected(self):
        """Анонимный пользователь перенаправляется на страницу входа."""
        response = self.client.get(self.detail_url)
        login_url = reverse('users:login')
        expected_redirect = f'{login_url}?next={self.detail_url}'
        self.assertRedirects(response, expected_redirect)


class TestCreateAndEditPages(TestCase):
    """Тесты страниц создания и редактирования заметок."""

    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create(username='Автор')
        cls.note = Note.objects.create(
            title='Заметка для редактирования',
            text='Текст',
            slug='edit-note',
            author=cls.author,
        )
        cls.add_url = reverse('notes:add')
        cls.edit_url = reverse('notes:edit', args=(cls.note.slug,))
        cls.auth_client = Client()
        cls.auth_client.force_login(cls.author)

    def test_create_and_edit_pages_have_form(self):
        """Страницы создания и редактирования содержат форму."""
        pages = (
            (self.add_url, False),
            (self.edit_url, True),
        )
        for url, should_have_instance in pages:
            with self.subTest(url=url):
                response = self.auth_client.get(url)
                self.assertIn('form', response.context)
                self.assertIsInstance(response.context['form'], NoteForm)
                if should_have_instance:
                    self.assertEqual(response.context['form'].instance,
                                     self.note)
