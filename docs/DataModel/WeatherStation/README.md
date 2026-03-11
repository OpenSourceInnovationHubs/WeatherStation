# WeatherStation Data Model

The Weather-Station will take part in a Smart-Agroculture scenario, so search for fitting models in the SmartAgro section.

## OTTHydromet Sensors (addUPI)

```csv
id;template;name;subclass
4;A850_ANALOG_TAG_V3;"Wet Bulb Temperature (act.)";DEFAULT
5;A850_ANALOG_TAG_INTERNAL_V1;"GSM Signal Strength";GSMSQ
6;A850_ANALOG_TAG_V3;"Precipitation (RGE)";RAINEVENT
7;A850_ANALOG_TAG_V3;"Air Temperature";TEMP
8;A850_ANALOG_TAG_V3;"Barometric Pressure (abs.)";BAROMETRIC_PRESSURE
9;A850_ANALOG_TAG_V3;"Rel. Humidity (act.)";RH
10;A850_ANALOG_TAG_INTERNAL_V1;"GSM Cell (Location)";DEFAULT
11;A850_ANALOG_TAG_V3;"Dew Point (act.)";DEFAULT
12;A850_ANALOG_TAG_V3;"Barometric Pressure (abs. act.) (1)";BAROMETRIC_PRESSURE
13;A850_ANALOG_TAG_V3;"Spezific Enthallpie (act.)";DEFAULT
14;A850_ANALOG_TAG_V3;"Wind Direction (act.)";WINDDIR
15;A850_ANALOG_TAG_V3;"Humidity (abs.)";DEFAULT
16;A850_ANALOG_TAG_INTERNAL_V1;"Temperature Internal";INTTEMP
17;A850_ANALOG_TAG_V3;"Global Radiation";GR
18;A850_ANALOG_TAG_INTERNAL_V1;"Data Delay";DATADELAY
19;A850_ANALOG_TAG_INTERNAL_V1;"Charging Regulator";SOLARCELL
20;A850_ANALOG_TAG_INTERNAL_V1;"GSM Cell (Country)";DEFAULT
21;A850_ANALOG_TAG_INTERNAL_V1;"Poll Time";POLLTIME
22;A850_ANALOG_TAG_V3;"Air Density";DEFAULT
23;A850_ANALOG_TAG_V3;"Mixing Ratio (act.)";DEFAULT
24;A850_ANALOG_TAG_INTERNAL_V1;"Radio Error Rate (Short-Term)";RADIOERROR
25;A850_ANALOG_TAG_INTERNAL_V1;"GSM Cell (Network)";DEFAULT
26;A850_ANALOG_TAG_V3;"Precipitation (diff.)";RAIN
27;A850_ANALOG_TAG_V3;"Compass (act.)";MAGNETDIR
28;A850_ANALOG_TAG_INTERNAL_V1;"Radio Error Rate (Long-Term)";RADIOERROR
29;A850_ANALOG_TAG_INTERNAL_V1;"Poll Traffic";POLLTRAFFIC
30;A850_ANALOG_TAG_INTERNAL_V1;"Modem Time (Off)";MODEMTIME
31;A850_ANALOG_TAG_INTERNAL_V1;"GSM Cell (Tower ID)";DEFAULT
32;A850_ANALOG_TAG_INTERNAL_V1;"Modem Time (On)";MODEMTIME
33;A850_ANALOG_TAG_INTERNAL_V1;"Battery Voltage";BATT
34;A850_ANALOG_TAG_V3;"Precipitation";RAIN
35;A850_ANALOG_TAG_V3;"Wind Speed (act.)";WINDSPEED
```

see also JSON file (containing also the values): [DataModel/WeatherStation/SensorsWithValues.json](./DataModel/WeatherStation/SensorsWithValues.json)

## NGSI-LD

A mapping every of every sensor to an existing Smart Data Model entity type and a ready-to-use NGSI-LD id.


| Sensor (from file)                  | Chosen Smart Data Model **type** | Sample property inside that model¹ | Suggested NGSI-LD `id`²                                                 |
| ----------------------------------- | -------------------------------- | ---------------------------------- | ----------------------------------------------------------------------- |
| Air Density                         | WeatherObserved                  | `airDensity`\*                     | `urn:ngsi-ld:WeatherObserved:farmWeatherStation001 /airDensity`          |
| Air Temperature                     | WeatherObserved                  | `temperature`                      | `urn:ngsi-ld:WeatherObserved:farmWeatherStation001 /temperature`         |
| Barometric Pressure (abs. act.) (1) | WeatherObserved                  | `atmosphericPressure`              | `urn:ngsi-ld:WeatherObserved:farmWeatherStation001 /atmosphericPressure` |
| Barometric Pressure (abs.)          | WeatherObserved                  | `atmosphericPressure`              | `…_atmosphericPressure`                                                 |
| Battery Voltage                     | BatteryStatus                          | `dcPowerOutput`                    | `urn:ngsi-ld:BatteryStatus:farmWeatherStation001 /dcPowerOutput`                     |
| Charging Regulator                  | DeviceMeasurement                | `chargingCurrent`\*                | `urn:ngsi-ld:DeviceMeasurement:farmWeatherStation001 /chargingCurrent`   |
| Compass (act.)                      | DeviceMeasurement                | `compassHeading`\*                 | `urn:ngsi-ld:DeviceMeasurement:farmWeatherStation001 /compassHeading`    |
| Data Delay                          | DeviceMeasurement                | `dataDelay`\*                      | `urn:ngsi-ld:DeviceMeasurement:farmWeatherStation001 /dataDelay`         |
| Dew Point (act.)                    | WeatherObserved                  | `dewPoint`                         | `urn:ngsi-ld:WeatherObserved:farmWeatherStation001 /dewPoint`            |
| Global Radiation                    | WeatherObserved                  | `solarRadiation`                   | `urn:ngsi-ld:WeatherObserved:farmWeatherStation001 /solarRadiation`      |
| GSM Cell (Country)                  | DeviceMeasurement                | `gsmCellCountry`\*                 | `urn:ngsi-ld:DeviceMeasurement:farmWeatherStation001 /gsmCellCountry`    |
| GSM Cell (Location)                 | DeviceMeasurement                | `gsmCellLocation`\*                | `…_gsmCellLocation`                                                     |
| GSM Cell (Network)                  | DeviceMeasurement                | `gsmCellNetwork`\*                 | `…_gsmCellNetwork`                                                      |
| GSM Cell (Tower ID)                 | DeviceMeasurement                | `gsmCellTowerId`\*                 | `…_gsmCellTowerId`                                                      |
| GSM Signal Strength                 | DeviceMeasurement                | `rssi`                             | `…_rssi`                                                                |
| Humidity (abs.)                     | WeatherObserved                  | `absoluteHumidity`\*               | `urn:ngsi-ld:WeatherObserved:farmWeatherStation001 /absoluteHumidity`    |
| Mixing Ratio (act.)                 | WeatherObserved                  | `mixingRatio`\*                    | `…_mixingRatio`                                                         |
| Modem Time (Off)                    | DeviceMeasurement                | `modemTimeOff`\*                   | `…_modemTimeOff`                                                        |
| Modem Time (On)                     | DeviceMeasurement                | `modemTimeOn`\*                    | `…_modemTimeOn`                                                         |
| Poll Time                           | DeviceMeasurement                | `pollTime`\*                       | `…_pollTime`                                                            |
| Poll Traffic                        | DeviceMeasurement                | `pollTraffic`\*                    | `…_pollTraffic`                                                         |
| Precipitation                       | WeatherObserved                  | `precipitation`                    | `urn:ngsi-ld:WeatherObserved:farmWeatherStation001 /precipitation`       |
| Precipitation (diff.)               | WeatherObserved                  | `precipitationDiff`\*              | `…_precipitationDiff`                                                   |
| Precipitation (RGE)                 | WeatherObserved                  | `precipitationEvent`\*             | `…_precipitationEvent`                                                  |
| Radio Error Rate (Long-Term)        | DeviceMeasurement                | `radioErrorRateLongTerm`\*         | `…_radioErrorRateLongTerm`                                              |
| Radio Error Rate (Short-Term)       | DeviceMeasurement                | `radioErrorRateShortTerm`\*        | `…_radioErrorRateShortTerm`                                             |
| Rel. Humidity (act.)                | WeatherObserved                  | `relativeHumidity`                 | `…_relativeHumidity`                                                    |
| Spezific Enthallpie (act.)          | WeatherObserved                  | `specificEnthalpy`\*               | `…_specificEnthalpy`                                                    |
| Temperature Internal                | DeviceMeasurement                | `internalTemperature`\*            | `…_internalTemperature`                                                 |
| Wet Bulb Temperature (act.)         | WeatherObserved                  | `wetBulbTemperature`\*             | `…_wetBulbTemperature`                                                  |
| Wind Direction (act.)               | WeatherObserved                  | `windDirection`                    | `…_windDirection`                                                       |
| Wind Speed (act.)                   | WeatherObserved                  | `windSpeed`                        | `…_windSpeed`                                                           |

### JSON Schemas

* WeatherObserved: https://raw.githubusercontent.com/smart-data-models/dataModel.Weather/master/WeatherObserved/schema.json
* DeviceMeasurement: https://github.com/smart-data-models/dataModel.Device/blob/master/DeviceMeasurement/schema.json
* BatteryStatus: https://raw.githubusercontent.com/smart-data-models/dataModel.Battery/refs/heads/master/BatteryStatus/schema.json

### Online Tools to check or work with NGSI-LD / JSON-LD:

| #                                             | What it checks                                                                                                                                                                                                                          | How you give it your file                                                                                                                                                                                                                                  | URL                                                                                                                                  |
| --------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| **1 – Smart Data Models “Payload Validator”** | • Validates that the JSON-LD is syntactically correct **and** that the entity complies with the Smart Data Models schema inferred from its `"type"` field.<br>• Flags missing/extra attributes, wrong value types, bad `@context`, etc. | Upload your JSON to any public location (GitHub Gist, raw Pastebin link, your own server) and paste that *URL* into the validator form or call it directly:<br>`https://smartdatamodels.org/extra/SDM_validate.php?payload_url=<YOUR-RAW-URL>&email=<YOU>` | [https://smartdatamodels.org/extra/SDM\_validate.php](https://smartdatamodels.org/extra/SDM_validate.php) ([smartdatamodels.org][1]) |
| **2 – JSON-LD Playground**                    | • Pure JSON-LD syntax check (it won’t compare against a Smart Data Model schema, but is great for catching general @context / compact-IRI errors).                                                                                      | Drag-and-drop your local `.jsonld` file, or paste the content directly into the left-hand pane. Errors appear instantly.                                                                                                                                   | [https://json-ld.org/playground/](https://json-ld.org/playground/) ([json-ld.org][2])                                                |

[1]: https://smartdatamodels.org/index.php/validate-your-payloads-against-smart-data-models-powering-real-world-use-cases/ "Validate Your Payloads Against Smart Data Models – Powering Real-World Use Cases! – Smart Data Models"
[2]: https://json-ld.org/playground/ "JSON-LD Playground"
