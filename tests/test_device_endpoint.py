""" Unit tests for the device endpoint of the Weather Station app."""

import datetime as dt
import pytest

from app import create_app


@pytest.fixture()
def flask_client(service_container):
    """Create a Flask test client using the *testing* config."""
    app = create_app("testing", services=service_container)
    with app.test_client() as c:
        yield c


# ───────────────────────── /api/device ────────────────────────────────

def test_device_endpoint(flask_client, service_container):
    """It should proxy the device-info JSON from the IoT‑Hub client."""
    service_container.magenta_iot.get_device_info.return_value = {
        "id": "abcd",
        "name": "WS",
    }

    resp = flask_client.get("/api/device")
    assert resp.status_code == 200
    assert resp.get_json() == {"id": "abcd", "name": "WS"}


# ───────────────────────── /api/push-values ───────────────────────────

def _make_reading(val: float = 27.7):
    """Return a minimal OTT current_readings() mapping for one sensor."""
    return {"Air Temperature": val}


def test_push_values_changed_only_false(flask_client, service_container):
    """With ?changedOnly=false it must push *all* readings, skipping the diff logic."""
    service_container.otthydromet.sensors = ["dummy"]
    service_container.otthydromet.current_readings.return_value = _make_reading(28.1)
    service_container.magenta_iot.get_latest_values.return_value = {
        "Air Temperature": [{"value": 28.1}]
    }
    service_container.magenta_iot.send_telemetry.return_value = True

    resp = flask_client.post("/api/push-values?changedOnly=false", json={})
    assert resp.status_code == 200
    assert resp.get_json()["pushed"] == 1
    service_container.magenta_iot.send_telemetry.assert_called_once()


def test_push_values_iso_timestamp(flask_client, service_container):
    """It should convert a supplied ISO timestamp → epoch‑ms and pass it through."""
    service_container.otthydromet.sensors = ["dummy"]
    service_container.otthydromet.current_readings.return_value = _make_reading(28.8)
    service_container.magenta_iot.get_latest_values.return_value = {}
    service_container.magenta_iot.send_telemetry.return_value = True

    resp = flask_client.post(
        "/api/push-values",
        json={"timestamp": "20250629T10:00:00"},
    )
    assert resp.status_code == 200

    expected_ms = int(
        dt.datetime(2025, 6, 29, 10, 0, 0, tzinfo=dt.timezone.utc).timestamp()
        * 1000
    )

    _, kwargs = service_container.magenta_iot.send_telemetry.call_args
    assert kwargs["timestamp"] == expected_ms


# ───────────────────────── /api/device/values ──────────────────────────

def test_device_values_endpoint(flask_client, service_container):
    """It should convert epoch‑ms to ISO‑8601 Z format in the response."""
    service_container.magenta_iot.get_latest_values.return_value = {
        "Air Temperature": [{"ts": 1751289600000, "value": "27.7"}]
    }

    resp = flask_client.get("/api/device/values")
    assert resp.status_code == 200
    assert resp.get_json() == {
        "Air Temperature": [
            {"ts": "2025-06-30T13:20:00Z", "value": "27.7"}
        ]
    }


if __name__ == "__main__":
    pytest.main([__file__])
