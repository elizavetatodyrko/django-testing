import pytest
from http import HTTPStatus

pytestmark = pytest.mark.django_db


class TestRoutes:
    @pytest.mark.parametrize(
        'url_fixture',
        ['home_url', 'detail_url', 'login_url', 'signup_url'],
        ids=['home', 'detail', 'login', 'signup']
    )
    def test_pages_availability(self, client, request, url_fixture):
        """Проверяет доступность основных страниц."""
        url = request.getfixturevalue(url_fixture)
        response = client.get(url)
        assert response.status_code == HTTPStatus.OK

    @pytest.mark.parametrize(
        'user_fixture, expected_status',
        [
            ('author_client', HTTPStatus.OK),
            ('reader_client', HTTPStatus.NOT_FOUND),
        ],
        ids=['author', 'reader']
    )
    @pytest.mark.parametrize(
        'url_fixture',
        ['edit_url', 'delete_url'],
        ids=['edit', 'delete']
    )
    def test_availability_for_comment_edit_and_delete(self, request, comment,
                                                      url_fixture,
                                                      user_fixture,
                                                      expected_status):
        """Проверяет доступность страниц редактирования и удаления ком."""
        client = request.getfixturevalue(user_fixture)
        url = request.getfixturevalue(url_fixture)
        response = client.get(url)
        assert response.status_code == expected_status

    @pytest.mark.parametrize(
        'url_fixture',
        ['edit_url', 'delete_url'],
        ids=['edit', 'delete']
    )
    def test_redirect_for_anonymous_client(self, client, comment, request,
                                           url_fixture, login_url):
        """Проверяет редирект анонимного пользователя на страницу логина."""
        url = request.getfixturevalue(url_fixture)
        redirect_url = f'{login_url}?next={url}'
        response = client.get(url)
        assert response.status_code == HTTPStatus.FOUND
        assert response['Location'] == redirect_url
