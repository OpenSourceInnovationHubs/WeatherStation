"""Domain logic for WeatherStation job processing."""
import datetime as dt
import logging

from app.domain.job import Job
from app.services.container import ServiceContainer
from app.services.ngsild_builder import NgsiLdBuilder


logger = logging.getLogger(__name__)


# Mapping:  sensor name  →  (Entity type, attribute name)
WEATHERSTATION_MAP = {
    # WeatherObserved: see https://raw.githubusercontent.com/smart-data-models/dataModel.Weather/master/WeatherObserved/schema.json
    "Air Density": ("WeatherObserved", "airDensity"),
    "Air Temperature": ("WeatherObserved", "temperature"),
    "Barometric Pressure (abs. act.) (1)": ("WeatherObserved", "atmosphericPressure"),
    "Barometric Pressure (abs.)": ("WeatherObserved", "atmosphericPressure"),
    #"Dew Point (act.)": ("WeatherObserved", "dewPoint"),  TODO: in NGSI-LD it is a bigint - not a float!
    "Global Radiation": ("WeatherObserved", "solarRadiation"),
    "Humidity (abs.)": ("WeatherObserved", "humidity"),
    "Mixing Ratio (act.)": ("WeatherObserved", "mixingFraction"),
    "Precipitation": ("WeatherObserved", "precipitation"),
    "Precipitation (diff.)": ("WeatherObserved", "precipitationDiff"),
    "Precipitation (RGE)": ("WeatherObserved", "precipitationProbability"),
    "Rel. Humidity (act.)": ("WeatherObserved", "relativeHumidity"),
    "Spezific Enthallpie (act.)": ("WeatherObserved", "specificEnthalpy"),
    "Wet Bulb Temperature (act.)": ("WeatherObserved", "soilTemperature"),
    "Wind Direction (act.)": ("WeatherObserved", "windDirection"),
    "Wind Speed (act.)": ("WeatherObserved", "windSpeed"),

    # BatteryStatus: see https://raw.githubusercontent.com/smart-data-models/dataModel.Battery/refs/heads/master/BatteryStatus/schema.json
    "Battery Voltage": ("BatteryStatus", "dcPowerOutput"),

    # DeviceMeasurement: see https://github.com/smart-data-models/dataModel.Device/blob/master/DeviceMeasurement/schema.json
    "Charging Regulator": ("DeviceMeasurement", "chargingCurrent"),
    "Compass (act.)": ("DeviceMeasurement", "compassHeading"),
    "Data Delay": ("DeviceMeasurement", "dataDelay"),
    "GSM Cell (Country)": ("DeviceMeasurement", "gsmCellCountry"),
    "GSM Cell (Location)": ("DeviceMeasurement", "gsmCellLocation"),
    "GSM Cell (Network)": ("DeviceMeasurement", "gsmCellNetwork"),
    "GSM Cell (Tower ID)": ("DeviceMeasurement", "gsmCellTowerId"),
    "GSM Signal Strength": ("DeviceMeasurement", "rssi"),
    "Modem Time (Off)": ("DeviceMeasurement", "modemTimeOff"),
    "Modem Time (On)": ("DeviceMeasurement", "modemTimeOn"),
    "Poll Time": ("DeviceMeasurement", "pollTime"),
    "Poll Traffic": ("DeviceMeasurement", "pollTraffic"),
    "Radio Error Rate (Long-Term)": ("DeviceMeasurement", "radioErrorRateLongTerm"),
    "Radio Error Rate (Short-Term)": ("DeviceMeasurement", "radioErrorRateShortTerm"),
    "Temperature Internal": ("DeviceMeasurement", "internalTemperature"),
    # TODO - find the correct mapping for the DeviceMeasurement attributes
}
# TODO - find the correct mapping for: airDensity, precipitationDiff, specificEnthalpy



# Common @context list (NGSI-LD core + aggregated Smart-Data-Models)
WEATHERSTATION_CONTEXT = [
    "https://uri.etsi.org/ngsi-ld/v1/ngsi-ld-core-context.jsonld",
    "https://smartdatamodels.org/context.jsonld"
]


class WeatherStationJob(Job):
    """Job to process WeatherStation sensor data from OTT Hydromet and push to Magenta IoT-Hub."""
    def __init__(self, services: ServiceContainer | None = None) -> None:
        super().__init__(services)
        if services is None:
            raise ValueError("WeatherStationJob requires a ServiceContainer instance")

        self.iot_client = services.magenta_iot
        self.ott_client = services.otthydromet
        self.pg_client = services.postgres

        self.last_observed_at = self.pg_client.get_last_date_observed("etweatherobserved")
        # Remark: if None to start with the latest readings

        # To start with yesterday, uncomment the following lines:
        #if not self.last_observed_at:
        #    self.last_observed_at = (dt.datetime.utcnow() - dt.timedelta(days=1)).isoformat() + "Z"   # if empty, start with yesterday


    def prepare(self) -> bool:
        """Ensure sensor list available – recreate session once if necessary"""
        if not self.ott_client.sensors:
            self.ott_client.recreate_session()
        if not self.ott_client.sensors:
            logger.warning("WeatherStation sensor list unavailable")
            return False
        return True


    def process_data(self, isfirstupdate: bool) -> list[dict] | None:
        """Fetch current/next readings from OTT Hydromet"""
        if not self.ott_client.sensors:
            return None

        if self.last_observed_at is None:
            readings = self.ott_client.current_readings(force=True)
        else:
            readings = self.ott_client.current_readings(date_from=self.last_observed_at)

        if not readings or not isinstance(readings, list) or len(readings) < 1:
            logger.warning(
                "No WeatherStation readings available (last observed at %s)",
                self.last_observed_at,
            )
            return None
        
        # Transfer the data to IoT-Hub additionally
        self._send_to_iothub(readings, isfirstupdate)

        if readings and len(readings) > 0:
            self.last_observed_at = str(
                readings[0].get("timestamp", dt.datetime.utcnow().isoformat() + "Z")
            )
            logger.info("WeatherStation last observed at %s", self.last_observed_at)

        # Convert readings to NGSI-LD entities
        # Convert the value of reading "Temperature Internal" to integer - otherwise there are SQL errors in TimescaleDB
        for reading in readings:
            if reading.get("name") == "Temperature Internal":
                try:
                    reading["value"] = int(float(reading["value"]))
                except (ValueError, TypeError):
                    pass

        entities = NgsiLdBuilder.build_entities(WEATHERSTATION_MAP, WEATHERSTATION_CONTEXT, readings, "WeatherStation")

        # Add NGSI-LD references to the Room/PointOfInterest in type WeatherObserved
        if entities and len(entities) > 0:
            for entity in entities:
                if entity.get("type") == "WeatherObserved":
                    poi_id = "urn:ngsi-ld:PointOfInterest:WeatherStation"
                    entity["refPointOfInterest"] = {
                        "type": "Relationship",
                        "object": poi_id
                    }

        return entities


    def _send_to_iothub(self, readings, isfirstupdate) -> bool:
        """Send the (changed) readings to Magenta IoT-Hub"""
        try:
            # Reduce readings to only those that have changed
            if not isfirstupdate:
                readings = self.iot_client.get_changed_values(readings)
                if not readings:
                    logger.info("No changed weather-station values to push")
                    return False

            # Send values to IoT-Hub
            if not self.iot_client.send_telemetry(readings):
                logger.error("Failed to push weather-station telemetry to IoT-Hub")
                return False

        except RuntimeError as e:
            logger.exception("Runtime error when sending to IoT-Hub")
            return False
        except ValueError as e:
            logger.error("Value error when sending to IoT-Hub: %s", e)
            return False


        logger.info("Successfully pushed %s readings to IoT-Hub", len(readings))
        return True
