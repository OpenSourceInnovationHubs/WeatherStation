# Data Model

The data-model has to be able to effectivly and correctly incoporate the NGSI-LD format which is used in FIWARE context brokers like Orion. 
When there are matching type definitions already existing, then these are preferred over defining new ones. 

References:
* The definitions and some guides of the **Smart Data Models** can be found in: https://www.fiware.org/smart-data-models/  
    This points to github repositories where the exact format definitions are found.
* For further information regarding **NGSI-LD & Context**, see https://github.com/FIWARE/context.Orion-LD/blob/develop/doc/manuals-ld/the-context.md
* SmartDataModel Search Engine: https://smartdatamodels.org/index.php/ddbb-of-properties-descriptions/

## Implemented Data Models

* **WeatherStation** Data Model: see [WeatherStation/README.md](./WeatherStation/README.md)
* **PointOfInterest** Data Model: see [PointOfInterest/README.md](./PointOfInterest/README.md)

### ER-Diagram:
```mermaid
erDiagram
    %% =====================================================
    %% Smart Data Models (NGSI-LD) ER for Campus Application
    %% Rooms -> PointOfInterest
    %% =====================================================

    POINTOFINTEREST ||--o{ WEATHEROBSERVED : "refPointOfInterest"

    POINTOFINTEREST {
        string id PK "urn:ngsi-ld:PointOfInterest:{RoomName}"
        string type "PointOfInterest"
        string name "Room name (e.g., 'A5.18')"
        string description "Room description (e.g., 'Aufenthaltsraum')"
        string title "Room title (e.g., 'A5.18 Aufenthaltsraum')"
        GeoJSON location "GeoProperty (Point/Polygon)"
        object address "Postal Address"
    }

    WEATHEROBSERVED {
        string id PK "urn:ngsi-ld:WeatherObserved:WeatherStation"
        string type "WeatherObserved"
        datetime dateObserved "Observation time"
        number temperature "°C (Property)"
        number relativeHumidity "% (Property)"
        number atmosphericPressure "bar (Property)"
        number further_sensors "..."
        string refPointOfInterest FK "-> PointOfInterest.id (Relationship.object)"
    }
```

