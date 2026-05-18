from http import HTTPStatus

import pytest
from pytest_django.asserts import assertRedirects

pytestmark = pytest.mark.django_db


class TestRoutes:
    @pytest.mark.parametrize(
        "url_fixture",
        [
            pytest.lazy_fixture("home_url"),
            pytest.lazy_fixture("detail_url"),
            pytest.lazy_fixture("login_url"),
            pytest.lazy_fixture("signup_url"),
        ],
        ids=["home", "detail", "login", "signup"],
    )
    def test_pages_availability(self, client, url_fixture):
        """Проверяет доступность основных страниц."""
        response = client.get(url_fixture)
        assert response.status_code == HTTPStatus.OK

    @pytest.mark.parametrize(
        "user_fixture, expected_status",
        [
            (pytest.lazy_fixture("author_client"), HTTPStatus.OK),
            (pytest.lazy_fixture("reader_client"), HTTPStatus.NOT_FOUND),
        ],
        ids=["author", "reader"],
    )
    @pytest.mark.parametrize(
        "url_fixture",
        [pytest.lazy_fixture("edit_url"), pytest.lazy_fixture("delete_url")],
        ids=["edit", "delete"],
    )
    def test_availability_for_comment_edit_and_delete(
        self, request, comment, url_fixture, user_fixture, expected_status
    ):
        """Проверяет доступность страниц редактирования и удаления ком."""
        client = request.getfixturevalue(user_fixture)
        response = client.get(url_fixture)
        assert response.status_code == expected_status

    @pytest.mark.parametrize(
        "url_fixture",
        [pytest.lazy_fixture("edit_url"), pytest.lazy_fixture("delete_url")],
        ids=["edit", "delete"],
    )
    def test_redirect_for_anonymous_client(self, client, url_fixture,
                                           login_url):
        """Проверяет редирект анонимного пользователя на страницу логина."""
        redirect_url = f"{login_url}?next={url_fixture}"
        response = client.get(url_fixture)
        assertRedirects(response, redirect_url)
