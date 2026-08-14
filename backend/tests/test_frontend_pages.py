import pytest

from backend.app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config.update(TESTING=True)
    with app.test_client() as test_client:
        yield test_client


@pytest.mark.parametrize(
    "path,expected_text",
    [
        ("/frontend", "Vista multirrol"),
    ],
)
def test_frontend_pages_render_expected_content(client, path, expected_text):
    response = client.get(path)

    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert expected_text in html


@pytest.mark.parametrize(
    "path",
    [
        "/frontend/admin",
        "/frontend/admin/users-roles",
        "/frontend/admin/coaches",
        "/frontend/admin/classes-schedules",
        "/frontend/coach",
        "/frontend/athlete",
    ],
)
def test_frontend_protected_pages_redirect_without_login(client, path):
    response = client.get(path)

    assert response.status_code == 302
    location = response.headers.get("Location", "")
    assert location.startswith("/frontend?error=")
