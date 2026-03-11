"""Utilities for turning OTT Hydromet readings into NGSI-LD payloads."""

from datetime import datetime, timezone
import json
import logging
import re
from typing import Any, Mapping, Sequence

from app.utils.datetime_converter import DateTimeConverter


logger = logging.getLogger(__name__)


class NgsiLdBuilder:
    """Helper for assembling NGSI-LD compatible entities from sensor values."""

    @staticmethod
    def _slug(text: str) -> str:
        """Return a safe fragment to append to the URN (letters & digits only)."""
        return re.sub(r"[^\w]", "", text)

    @staticmethod
    def build_entity(
        MAP: Mapping[str, tuple[str, str]],
        CONTEXT: Sequence[str],
        name: str,
        value: Any,
        station_id: str,
        observed_at: str | None = None,
    ) -> dict[str, Any]:
        """Return a single NGSI-LD entity representing one sensor reading."""
        if name not in MAP:
            raise ValueError(f"Sensor name '{name}' is unknown to the mapping table")

        entity_type, attr = MAP[name]
        observed_at = observed_at or datetime.now(timezone.utc).isoformat() + "Z"

        return {
            "id": f"urn:ngsi-ld:{entity_type}:{station_id}",
            "type": entity_type,
            "dateObserved": observed_at,
            attr: {
                "type": "Property",
                "value": value,
                "observedAt": observed_at
            },
            "@context": CONTEXT
        }

    @staticmethod
    def build_entities(
        MAP: Mapping[str, tuple[str, str]],
        CONTEXT: Sequence[str],
        sensor_list: Sequence[Mapping[str, Any]],
        station_id: str,
    ) -> list[dict[str, Any]]:
        """Convert many sensor values into their grouped NGSI-LD representations."""
        entities: dict[str, list[dict[str, Any]]] = {}
        entity_types: dict[str, str] = {}
        for item in sensor_list:
            name = item["name"]

            # Convert one reading into an NGSI-LD entity
            if name in MAP:
                entity_type, attr = MAP[name]
                entity_id = f"urn:ngsi-ld:{entity_type}:{station_id}"
                if entity_id not in entities:
                    entities[entity_id] = []
                    entity_types[entity_id] = entity_type

                # NGSI-LD expects ISO 8601 with timezone; assume UTC if date provided
                ts = item.get("timestamp")
                observed_at = DateTimeConverter(ts).isoformatZ()

                entities[entity_id].append(
                    {
                        attr: {
                            "type": "Property",
                            "value": item["value"],
                            "observedAt": observed_at,
                        },
                    }
                )
                continue

            #print(f"DEBUG: '{name}' is unknown to the mapping table - skipping.")

        # Convert the dict of entities into a list of NGSI-LD entities
        payload: list[dict[str, Any]] = []
        for entity_id, attributes in entities.items():
            # Merge all attributes into a single entity
            entity = {
                "id": entity_id,
                "type": entity_types[entity_id],
                "dateObserved": observed_at
            }
            for attr in attributes:
                entity.update(attr)
            entity.update({"@context": CONTEXT})
            payload.append(entity)

        return payload


# ------------ HOW TO USE ------------------------------------------------------
if __name__ == "__main__":
    MAP = {
        # WeatherObserved: see https://raw.githubusercontent.com/smart-data-models/dataModel.Weather/master/WeatherObserved/schema.json
        "Air Density": ("WeatherObserved", "airDensity"),
        "Air Temperature": ("WeatherObserved", "temperature"),
        "Rel. Humidity (act.)": ("WeatherObserved", "relativeHumidity"),
    }

    CONTEXT = [
        "https://uri.etsi.org/ngsi-ld/v1/ngsi-ld-core-context.jsonld",
        "https://smartdatamodels.org/context.jsonld"
    ]


    # Example #1: single sensor reading
    e = NgsiLdBuilder.build_entity(MAP, CONTEXT, "Air Temperature", 23.98, "farmWeatherStation001")
    logger.info(json.dumps(e, indent=2))

    # Example #2: JSON file as input (like SensorsWithValues.json)
    import pathlib
    main_data = json.loads(pathlib.Path("docs/DataModel/SensorsWithValues.json")
                           .read_text(encoding="utf-8"))
    main_entities = NgsiLdBuilder.build_entities(MAP, CONTEXT, main_data, station_id="WeatherStation")
    logger.info(json.dumps(main_entities, indent=2))
    # write to file
    pathlib.Path("docs/DataModel/SensorsWithValues.ngsi-ld.json").write_text(
        json.dumps(main_entities, indent=2),
        encoding="utf-8"
    )
