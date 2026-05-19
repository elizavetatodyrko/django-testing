from datetime import datetime, timedelta

import pytest
from django.conf import settings
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from news.models import Comment, News


@pytest.fixture
def author(db, django_user_model):
    return django_user_model.objects.create(username="Лев Толстой")


@pytest.fixture
def reader(db, django_user_model):
    return django_user_model.objects.create(username="Читатель простой")


@pytest.fixture
def news(db):
    return News.objects.create(title="Заголовок", text="Текст")


@pytest.fixture
def comment(db, author, news):
    return Comment.objects.create(news=news, author=author,
                                  text="Текст комментария")


@pytest.fixture
def author_client(author):
    new_client = Client()
    new_client.force_login(author)
    return new_client


@pytest.fixture
def reader_client(reader):
    new_client = Client()
    new_client.force_login(reader)
    return new_client


@pytest.fixture
def home_url():
    return reverse("news:home")


@pytest.fixture
def detail_url(news):
    return reverse("news:detail", args=(news.id,))


@pytest.fixture
def comments_url(detail_url):
    return f'{detail_url}#comments'


@pytest.fixture
def edit_url(comment):
    return reverse("news:edit", args=(comment.id,))


@pytest.fixture
def delete_url(comment):
    return reverse("news:delete", args=(comment.id,))


@pytest.fixture
def login_url():
    return reverse("users:login")


@pytest.fixture
def signup_url():
    return reverse("users:signup")


@pytest.fixture
def form_data():
    return {"text": "Тестовый комментарий"}


@pytest.fixture
def bulk_news(db):
    today = datetime.today()
    all_news = [
        News(
            title=f"Новость {index}",
            text="Просто текст.",
            date=today - timedelta(days=index),
        )
        for index in range(settings.NEWS_COUNT_ON_HOME_PAGE + 1)
    ]
    News.objects.bulk_create(all_news)


@pytest.fixture
def bulk_comments(db, news, author):
    now = timezone.now()
    for index in range(10):
        comment = Comment.objects.create(
            news=news, author=author, text=f"Текст {index}"
        )
        comment.created = now + timedelta(days=index)
        comment.save()
