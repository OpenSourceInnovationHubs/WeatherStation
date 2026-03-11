""" Unit tests for the NgsiLdBuilder service in the Weather Station app."""
import pytest
from datetime import datetime, timezone
from app.services.ngsild_builder import NgsiLdBuilder


MAP = {
    # WeatherObserved: see https://raw.githubusercontent.com/smart-data-models/dataModel.Weather/master/WeatherObserved/schema.json
    "Air Density": ("WeatherObserved", "airDensity"),
    "Air Temperature": ("WeatherObserved", "temperature"),
    "Rel. Humidity (act.)": ("WeatherObserved", "relativeHumidity"),
    "Battery Voltage": ("BatteryStatus", "dcPowerOutput"),
}

CONTEXT = [
    "https://uri.etsi.org/ngsi-ld/v1/ngsi-ld-core-context.jsonld",
    "https://smartdatamodels.org/context.jsonld"
]


def test_build_entity():
    """Test the build_entity method."""
    name = "Air Temperature"
    value = 23.98
    station_id = "farmWeatherStation001"
    observed_at = datetime.now(timezone.utc).isoformat()

    entity = NgsiLdBuilder.build_entity(MAP, CONTEXT, name, value, station_id, observed_at)

    assert entity["id"] == f"urn:ngsi-ld:WeatherObserved:{station_id}"
    assert entity["type"] == "WeatherObserved"
    assert entity["dateObserved"] == observed_at
    assert entity["temperature"]["type"] == "Property"
    assert entity["temperature"]["value"] == value
    assert entity["temperature"]["observedAt"] == observed_at


def test_build_entities():
    """Test the build_entities method."""
    observed_at = datetime.now(timezone.utc).isoformat()
    sensor_list = [
        {"name": "Air Temperature", "value": 23.98, "timestamp": observed_at},
        {"name": "Battery Voltage", "value": 6.85, "timestamp": observed_at},
    ]
    station_id = "farmWeatherStation001"

    entities = NgsiLdBuilder.build_entities(MAP, CONTEXT, sensor_list, station_id)

    assert len(entities) == 2

    assert entities[0]["id"] == f"urn:ngsi-ld:WeatherObserved:{station_id}"
    assert entities[0]["type"] == "WeatherObserved"
    assert entities[0]["dateObserved"] == observed_at
    assert entities[0]["temperature"]["value"] == 23.98

    assert entities[1]["id"] == f"urn:ngsi-ld:BatteryStatus:{station_id}"
    assert entities[1]["type"] == "BatteryStatus"
    assert entities[1]["dateObserved"] == observed_at
    assert entities[1]["dcPowerOutput"]["value"] == 6.85


def test_build_entity_weather_observed():
    """Test the build_entities method."""
    observed_at = datetime.now(timezone.utc).isoformat()
    sensor_list = [
        {"name": "Air Temperature", "value": 23.98, "timestamp": observed_at},
        {"name": "Rel. Humidity (act.)", "value": 45.2, "timestamp": observed_at},
    ]
    station_id = "farmWeatherStation001"

    entities = NgsiLdBuilder.build_entities(MAP, CONTEXT, sensor_list, station_id)

    assert len(entities) == 1

    assert entities[0]["id"] == f"urn:ngsi-ld:WeatherObserved:{station_id}"
    assert entities[0]["type"] == "WeatherObserved"
    assert entities[0]["dateObserved"] == observed_at
    assert entities[0]["temperature"]["value"] == 23.98
    assert entities[0]["relativeHumidity"]["value"] == 45.2


if __name__ == "__main__":
    pytest.main([__file__])
