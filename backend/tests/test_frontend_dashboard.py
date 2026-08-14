import pytest

from backend.app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config.update(TESTING=True)
    with app.test_client() as client:
        yield client


def test_dashboard_data_endpoint_returns_summary(client):
    response = client.get('/frontend/dashboard-data')

    assert response.status_code == 200
    payload = response.get_json()
    assert 'stats' in payload
    assert 'modules' in payload
    assert payload['stats']['athletes'] >= 0
    assert payload['stats']['classes'] >= 0
    assert payload['stats']['memberships'] >= 0
    assert payload['stats']['payments'] >= 0
