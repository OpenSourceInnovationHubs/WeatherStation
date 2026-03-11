""" Test cases for the /status endpoint and its related functionality."""
import pytest

from app import create_app


@pytest.fixture()
def client(service_container):
    """Create a Flask test client using the *testing* config."""
    app = create_app("testing", services=service_container)
    with app.test_client() as c:
        yield c


def test_status_endpoint_combined(client, service_container):
    """/status should expose both addUPI and IoT-Hub flags."""
    service_container.otthydromet.check_connection.return_value = True
    service_container.otthydromet.is_authenticated = True
    service_container.otthydromet.session_id = "add-123"

    service_container.magenta_iot.check_connection.return_value = True
    service_container.magenta_iot.is_authenticated = True
    service_container.magenta_iot.token = "iot-abc"

    service_container.postgres.get_scheduler_status.return_value = {
        "running": True,
        "last_update": "2024-01-02T03:04:05Z",
        "update_count": 99,
    }

    resp = client.get("/status")
    assert resp.status_code == 200
    data = resp.get_json()

    assert data == {
        "addUPI_connection_ok": True,
        "addUPI_authenticated": True,
        "addUPI_session_id": "add-123",
        "database_connection_ok": False,
        "database_connection_string": "localhost:5432/weatherstation-db as fiware",
        "database_last_observed_at": None,
        "iotHub_connection_ok": True,
        "iotHub_authenticated": True,
        "iotHub_token": "iot-abc",
        "scheduler_last_update": "2024-01-02T03:04:05Z",
        "scheduler_running": True,
        "scheduler_update_count": 99,
        "broker_connection_ok": False,
        "quantumleap_connection_ok": False,
        "quantumleap_subscriptions_count": 0,
    }


def test_renew_token_endpoint(client, service_container):
    """The /status/renew-token endpoint should renew the IoT-Hub token."""
    service_container.magenta_iot.recreate_token.return_value = True
    service_container.magenta_iot.is_authenticated = True
    service_container.magenta_iot.token = "tok-123"

    resp = client.post("/status/renew-token")
    assert resp.status_code == 200
    assert resp.get_json() == {
        "success": True,
        "iotHub_authenticated": True,
        "token": "tok-123",
    }
    service_container.magenta_iot.recreate_token.assert_called_once()


if __name__ == "__main__":
    pytest.main([__file__])
