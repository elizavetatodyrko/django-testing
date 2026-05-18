from http import HTTPStatus

import pytest
from pytest_django.asserts import assertRedirects, assertFormError

from news.forms import BAD_WORDS, WARNING
from news.models import Comment

pytestmark = pytest.mark.django_db


class TestCommentCreation:
    def test_anonymous_user_cant_create_comment(self, client, detail_url,
                                                form_data):
        """Анонимный пользователь не может оставить комментарий."""
        client.post(detail_url, data=form_data)
        assert Comment.objects.count() == 0

    def test_user_can_create_comment(self, author_client, author, news,
                                     detail_url, form_data):
        """Авторизованный пользователь может оставить комментарий."""
        response = author_client.post(detail_url, data=form_data)
        assertRedirects(response, f'{detail_url}#comments')
        assert Comment.objects.count() == 1
        comment = Comment.objects.get()
        assert comment.text == form_data['text']
        assert comment.news == news
        assert comment.author == author

    def test_user_cant_use_bad_words(self, author_client, detail_url):
        """Пользователь не может использовать запрещённые слова в ком."""
        bad_words_data = {'text': f'Какой-то текст, {BAD_WORDS[0]}, еще текст'}
        response = author_client.post(detail_url, data=bad_words_data)
        assertFormError(response.context['form'], 'text', [WARNING])
        assert Comment.objects.count() == 0


class TestCommentEditDelete:
    def test_author_can_delete_comment(self, author_client, comment,
                                       detail_url, delete_url):
        """Автор может удалить свой комментарий."""
        response = author_client.delete(delete_url)
        assertRedirects(response, f'{detail_url}#comments')
        assert Comment.objects.count() == 0

    def test_user_cant_delete_comment_of_another_user(self, reader_client,
                                                      comment, delete_url):
        """Пользователь не может удалить комментарий другого пользователя."""
        response = reader_client.delete(delete_url)
        assert response.status_code == HTTPStatus.NOT_FOUND
        assert Comment.objects.count() == 1

    def test_author_can_edit_comment(self, author_client, comment, detail_url,
                                     edit_url, form_data):
        """Автор может отредактировать свой комментарий."""
        edit_data = form_data.copy()
        edit_data['text'] = 'Обновлённый комментарий'
        response = author_client.post(edit_url, data=edit_data)
        assertRedirects(response, f'{detail_url}#comments')
        edited_comment = Comment.objects.get(id=comment.id)
        assert edited_comment.text == edit_data['text']

    def test_user_cant_edit_comment_of_another_user(self, reader_client,
                                                    comment, edit_url,
                                                    form_data):
        """Пользователь не может отредактировать ком. другого пользователя."""
        edit_data = form_data.copy()
        edit_data['text'] = 'Обновлённый комментарий'
        response = reader_client.post(edit_url, data=edit_data)
        assert response.status_code == HTTPStatus.NOT_FOUND
        unchanged_comment = Comment.objects.get(id=comment.id)
        assert unchanged_comment.text == comment.text
