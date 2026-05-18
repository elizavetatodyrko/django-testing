import pytest
from django.conf import settings

from news.forms import CommentForm

pytestmark = pytest.mark.django_db


class TestHomePage:
    def test_news_count(self, client, home_url, bulk_news):
        """На главной странице отображается заданное кол. новостей."""
        response = client.get(home_url)
        assert 'object_list' in response.context
        object_list = response.context['object_list']
        assert object_list.count() == settings.NEWS_COUNT_ON_HOME_PAGE

    def test_news_order(self, client, home_url, bulk_news):
        """Проверяет, что новости отсортированы по дате (новые сверху)."""
        response = client.get(home_url)
        assert 'object_list' in response.context
        object_list = response.context['object_list']
        all_dates = [news.date for news in object_list]
        sorted_dates = sorted(all_dates, reverse=True)
        assert all_dates == sorted_dates


class TestDetailPage:
    def test_comments_order(self, client, news, bulk_comments, detail_url):
        """Проверяет, что комментарии отсортированы по дате (старые сверху)."""
        response = client.get(detail_url)
        assert 'news' in response.context
        news_obj = response.context['news']
        all_comments = news_obj.comment_set.all()
        all_timestamps = [comment.created for comment in all_comments]
        sorted_timestamps = sorted(all_timestamps)
        assert all_timestamps == sorted_timestamps

    def test_anonymous_client_has_no_form(self, client, news, detail_url):
        """Проверяет, что у анонимного пользователя нет формы комментария."""
        response = client.get(detail_url)
        assert 'form' not in response.context

    def test_authorized_client_has_form(self, client, author, news,
                                        detail_url):
        """Проверяет, что у авторизованного пользователя есть форма ком."""
        client.force_login(author)
        response = client.get(detail_url)
        assert 'form' in response.context
        assert isinstance(response.context['form'], CommentForm)
