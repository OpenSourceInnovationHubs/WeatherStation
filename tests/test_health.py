"""Smoke-test for /health and /ready."""
import pytest
from app import create_app


@pytest.fixture()
def flask_client(service_container):
    """Create a Flask test client using the *testing* config."""
    app = create_app("testing", services=service_container)
    with app.test_client() as flask_client:
        yield flask_client


def test_health(flask_client):
    """Test the /health endpoint."""
    resp = flask_client.get("/health")
    assert resp.status_code == 200
    assert resp.is_json
    assert resp.get_json()["status"] == "ok"


def test_ready(flask_client):
    """Test the /ready endpoint."""
    resp = flask_client.get("/ready")
    assert resp.status_code == 200
    assert resp.is_json
    assert resp.get_json()["status"] == "ready"


if __name__ == "__main__":
    pytest.main([__file__])
