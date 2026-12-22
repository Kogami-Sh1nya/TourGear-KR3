import pytest
from django.test import override_settings

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize(
    "url", ["/", "/equipment/", "/equipment/1/", "/loans/", "/loans/1/"]
)
def test_pages(client, url):
    assert client.get(url, follow=True).status_code == 200


@pytest.mark.parametrize(
    "url", ["/equipment/99999/", "/loans/99999/", "/does-not-exist/"]
)
def test_not_found(client, url):
    with override_settings(DEBUG=False):
        response = client.get(url)
    assert response.status_code == 404
    assert "Страница не найдена" in response.content.decode()
