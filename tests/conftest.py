"""Shared pytest fixtures for service injection tests."""
from __future__ import annotations

from unittest import mock

import pytest

from app.services.container import ServiceContainer
from app.services.magenta_iot import MagentaIoTClient
from app.services.otthydromet_client import OTTHydrometClient
from app.services.postgres_client import PostgresClient
from app.services.broker_client import BrokerClient
from app.services.quantumleap_client import QuantumLeapClient


@pytest.fixture()
def service_container() -> ServiceContainer:
    """Return a ServiceContainer populated with autospecced mocks."""
    magenta = mock.create_autospec(MagentaIoTClient, instance=True)
    magenta.devices = {}
    magenta.token = None
    magenta.is_authenticated = False

    otth = mock.create_autospec(OTTHydrometClient, instance=True)
    otth.sensors = []

    postgres = mock.create_autospec(PostgresClient, instance=True)
    postgres.host = "localhost"
    postgres.port = "5432"
    postgres.database = "weatherstation-db"
    postgres.user = "fiware"
    postgres.check_connection.return_value = False
    postgres.get_last_date_observed.return_value = None
    postgres.get_scheduler_status.return_value = {
        "running": False,
        "last_update": None,
        "update_count": 0,
    }

    broker = mock.create_autospec(BrokerClient, instance=True)
    broker.check_connection.return_value = False

    quantum = mock.create_autospec(QuantumLeapClient, instance=True)
    quantum.check_connection.return_value = False
    quantum.get_subscriptions.return_value = []

    return ServiceContainer(
        magenta_iot=magenta,
        otthydromet=otth,
        postgres=postgres,
        broker=broker,
        quantumleap=quantum,
    )
