"""Unit-tests for addUPI login / logout / sensor catalogue parsing."""
import os

import pytest
import responses

from app import create_app
from app.services.otthydromet_client import OTTHydrometClient

_FAKE_XML_LOGIN = "<response><result><string>abc123</string></result></response>"

_CFG_XML = """
<response>
  <result>
    <node id="10" name="Temperature" class="TAG" subclass="meteo"/>
    <node id="20" name="Wind" class="FOLDER">
      <node id="21" name="WindSpeed" class="TAG" subclass="meteo"/>
    </node>
  </result>
</response>
"""

_SAMPLE_GETDATA = """
<response>
  <node id="7">
    <v t="20250630T10:00:00" s="0">25.84</v>
  </node>
</response>
"""


@responses.activate
def test_login_fetches_sensors():
    """Successful login should populate the cached sensor list."""
    os.environ.update(
        {
            "ADDUPI_BASE_URL": "http://example.com/addUPI",
            "ADDUPI_USER": "user",
            "ADDUPI_PASSWORD": "pass",
        }
    )

    # first call → login XML
    responses.add(
        responses.GET,
        "http://example.com/addUPI",
        body=_FAKE_XML_LOGIN,
        status=200,
        content_type="application/xml",
    )
    # second call → getconfig XML
    responses.add(
        responses.GET,
        "http://example.com/addUPI",
        body=_CFG_XML,
        status=200,
        content_type="application/xml",
    )

    client = OTTHydrometClient()
    assert client.login() is True

    expected = sorted(
        [
            {"id": "10", "name": "Temperature", "subclass": "meteo"},
            {"id": "21", "name": "WindSpeed", "subclass": "meteo"},
        ],
        key=lambda x: x["id"],
    )
    assert sorted(client.sensors, key=lambda x: x["id"]) == expected


@pytest.fixture()
def flask_client(service_container):
    """Create a Flask test client using the *testing* config."""
    app = create_app("testing", services=service_container)
    with app.test_client() as c:
        yield c



def test_renew_endpoint(flask_client, service_container):
    """The /status/renew-session endpoint should renew the addUPI session."""
    service_container.otthydromet.recreate_session.return_value = True
    service_container.otthydromet.is_authenticated = True
    service_container.otthydromet.session_id = "new-456"

    resp = flask_client.post("/status/renew-session")
    assert resp.status_code == 200
    assert resp.get_json() == {
        "success": True,
        "addUPI_authenticated": True,
        "session_id": "new-456",
    }



def test_sensors_endpoint(flask_client, service_container):
    """The /api/sensors endpoint should proxy the cached list."""
    service_container.otthydromet.sensors = [{"id": "1", "name": "T1", "subclass": "meteo"}]

    resp = flask_client.get("/api/sensors")
    assert resp.status_code == 200
    assert resp.get_json() == {
        "sensors": [{"id": "1", "name": "T1", "subclass": "meteo"}]
    }


@responses.activate
def test_refresh_values_parses_xml():
    """The current_readings() method should parse the XML response."""
    os.environ.update(
        {
            "ADDUPI_BASE_URL": "http://example.com/addUPI",
            "ADDUPI_USER": "user",
            "ADDUPI_PASSWORD": "pass",
        }
    )
    client = OTTHydrometClient()
    client._session_id = "sess"     # pretend we’re logged-in
    client._sensors = [{"id": "7", "name": "Temp", "subclass": "meteo"}]

    responses.add(
        responses.GET,
        "http://example.com/addUPI",
        body=_SAMPLE_GETDATA,
        status=200,
        content_type="application/xml",
    )

    readings = client.current_readings(force=True)
    assert readings == [
        {
            "id": "7",
            "name": "Temp",
            "subclass": "meteo",
            "value": 25.84,
            "timestamp": "20250630T10:00:00",
        }
    ]

def test_values_endpoint(flask_client, service_container):
    """The /api/values endpoint should return the latest readings."""
    service_container.otthydromet.sensors = ["dummy"]
    service_container.otthydromet.current_readings.return_value = [
        {
            "id": "7",
            "name": "Temp",
            "subclass": "meteo",
            "value": 25.84,
            "timestamp": "20250630T10:00:00",
        }
    ]
    resp = flask_client.get("/api/values")
    assert resp.status_code == 200
    assert resp.get_json() == {
        "values": [
            {
                "id": "7",
                "name": "Temp",
                "subclass": "meteo",
                "value": 25.84,
                "timestamp": "20250630T10:00:00",
            }
        ]
    }

@responses.activate
def test_values_endpoint_with_timestamp(flask_client, service_container):
    """The /api/values endpoint should filter readings by timestamp."""
    service_container.otthydromet.sensors = ["dummy"]
    service_container.otthydromet.current_readings.return_value = [
        {
            "id": "7",
            "name": "Temp",
            "subclass": "meteo",
            "value": 23.17,
            "timestamp": "20250629T00:00:00",
        }
    ]

    resp = flask_client.get("/api/values?timestamp=20250629T00:00:00")
    assert resp.status_code == 200
    service_container.otthydromet.current_readings.assert_called_with(
        date_from="20250629T00:00:00"
    )
    assert resp.get_json()["values"][0]["value"] == 23.17


if __name__ == "__main__":
    pytest.main([__file__])
