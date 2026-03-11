# WeatherStation

With the **IoT Weather Station** at *UAS Technikum Wien*, students now have access to data from various local
data from various local measuring devices for modeling and analysis available.

This repo sets up an **IoT Data Processing** and **Visualization Platform** using Docker containers. It includes components for data ingestion, storage, processing, and visualization. The platform utilizes **FIWARE** components such as Scorpio for context management, QuantumLeap for time-series data storage management, CrateDB for data storage, and Grafana for visualization.

Additionally, it includes a Python application integrating the WeatherStation via **addUPI-Interface** for accessing the sensor data using its proprietary REST-API.  
The application will fetch the multiple data values from sensor devices, processing them, and updating context data in Scorpio.

## Overview

The station is provided by OTTHydromet https://www.ott.com/ (former ADCON) and consists of 
- The **Hardware Weather Station**, installed in the courtyard of the campus between the two main buildings of the UAS Technikum Vienna. It is powered autonomously by solar cells and transmits its data to the gateway via the mobile network.
- The **Gateway** (OTTHydromet A850) is used to collect the data from all assigned stations and is housed in the computer center of the UAS.
- A **Server** with the **addVANTAGE-Pro Software** is operated for user access, which serves as a dashboard for students to view the recorded environmental values and query historical data. The server also offers a so-called **addUPI Interface** to connect IT systems - such as the FIWARE applications - and make the data available to the DataSpaces.
- Finally, the **FIWARE infrastructure** runs in the data center of the CSAM faculty. This is used in the iHub as an application for the Virtual Showroom and is available to workshop participants as a training unit.

### FIWARE Components

- **Scorpio:** Context broker for managing context data in NGSI-LD format.
- **QuantumLeap:** Stores time-series data received from Scorpio.
- **MongoDB:** Database for storing non-time-series data.
- **TimescaleDB:** PostgreSQL-based database for storing large volumes of time-series data efficiently.
- **Grafana:** Dashboard visualization tool for analyzing data stored in QuantumLeap.

External components:
- **addUPI-Interface on addVANTAGE-Pro** A (proprietary) IoT-plattform provided by OTTHydromet and hosted on the campus of UAS Technikum Vienna.

Sourcecode:
- [app/](./app/): A python Flask application to fetch sensor data, processes them, and updates context data in Scorpio.

## Install & Run locally on **docker**

see documentation in [docs/Docker.md](./docs/Docker.md)

* Create a [.env](.env) file based on [.env.sample](./.env.sample) and add your configuration and credentials.
* Start Docker Containers: `docker compose up -d`
* Execute the weather REST-API in the browser: 
    - Is the service healthy? http://localhost:8080/health
    - Connection and auth to addUPI OK? http://localhost:8080/status
    - List of available sensors: http://localhost:8080/api/sensors
    - Retrieve current values: http://localhost:8080/api/values
    - Retrieve historical values: http://localhost:8080/api/values?timestamp=20250629T00:00:00
* Open the Grafana Web Frontend: http://localhost:8081
    - Default Login is: admin/admin (you are asked to change this as long as not done already)
* To look inside the TimescaleDB database:
    - Open a shell inside the timescale container
    - Run 'psql -U fiware -d weatherstation-db'

## Development

### Sources
```
weatherstation-service/          # ←-- project root
├── app/                         # Python package (installable in Docker)
│   ├── __init__.py              # creates Flask app, registers blueprints
│   ├── config.py                # config classes (dev / prod / testing)
│   ├── routes/                  # all HTTP endpoints grouped by concern
│   │   ├── __init__.py
│   │   ├── health.py            # simple “/health” & “/ready” checks
│   │   └── weather.py           # placeholder for future REST API
│   ├── services/                # talks to external systems
│   │   ├── __init__.py
│   │   ├── otthydromet_client.py  # addUPI polling / parsing
│   │   ├── magenta_iot.py         # push to Magenta IoT-Hub
│   │   └── fiware_client.py       # push to local FIWARE context broker
│   ├── adapters/                # optional: DB helpers, caching, etc.
│   │   └── __init__.py
│   └── utils/                   # generic helpers / constants
│       └── __init__.py
│
├── tests/                       # pytest or unittest modules
│   ├── test_health.py
│   └── test_otthydromet.py
│
├── Dockerfile                  # WeatherStation container artefacts:
├── entrypoint.sh           
├── README-docker.md                # quick-start notes 
├── docker-compose.yml          # orchestration for ALL stacks (Fiware, service…)
├── requirements.txt            # pinned runtime deps
├── requirements-dev.txt        # linting & testing deps (black, flake8, pytest)
├── .env.sample                 # sample env vars (Flask_ENV, broker URLs, keys)
├── .gitignore                  # ∼venv, __pycache__, *.pyc, IDE stuff
├── .dockerignore               # prune build context
└── README.md                   # quick-start, config, make commands
```

### Setup

* Create a virtual environment: `python -m virtualenv .venv`
* Install required libraries: `pip install -r requirements.txt`
* Set **PYTHONPATH** before running:

    - Linux (Bash): `export PYTHONPATH=$(pwd)`
    - Windows (PowerShell): `$env:PYTHONPATH = (Get-Location).Path`


### Running the Tests

* Activate the virtual environment: 
    - Linux (Bash): `source .venv/bin/activate`
    - Windows (PowerShell)`.\.venv\Scripts\activate`
* Run Flask using the Flask CLI: `flask run`
* Start the background scheduler (in a separate shell): `python -m app.scheduler_worker`

### Run the application

* Activate the virtual environment: `.\.venv\Scripts\activate`
* Run Flask using the Flask CLI: `flask run`
* Execute the weather REST-API in the browser: 
    - Is the service healthy? http://127.0.0.1:5000/health
    - Connection and auth to addUPI OK? http://127.0.0.1:5000/status
    - List of available sensors: http://127.0.0.1:5000/api/sensors
    - Retrieve current values: http://127.0.0.1:5000/api/values
    - Retrieve historical values: http://127.0.0.1:5000/api/values?timestamp=20250629T00:00:00
* You may use the REST-API as proxy to check readings from Magenta's IoT Hub
    - IoT-Hub devices: http://127.0.0.1:5000/api/devices
    - IoT-Hub device info: http://127.0.0.1:5000/api/device ?id=\<id\> or ?name=\<name\>
    - IoT-Hub latest values: http://127.0.0.1:5000/api/device/values ?id=\<id\> or ?name=\<name\>

## References

* Scorpio Context Broker Developer Guide: https://scorpio.readthedocs.io/en/stable/HelloWorld.html
