"""Simple service container to centralize client dependencies."""
from __future__ import annotations

from dataclasses import dataclass
from flask import Flask, current_app

from app.services.magenta_iot import MagentaIoTClient
from app.services.otthydromet_client import OTTHydrometClient
from app.services.broker_client import BrokerClient
from app.services.postgres_client import PostgresClient
from app.services.quantumleap_client import QuantumLeapClient

_SERVICES_KEY = "services"


@dataclass(slots=True)
class ServiceContainer:
    """Collection of long-lived service clients."""

    magenta_iot: MagentaIoTClient
    otthydromet: OTTHydrometClient
    postgres: PostgresClient
    broker: BrokerClient
    quantumleap: QuantumLeapClient


def create_service_container() -> ServiceContainer:
    """Instantiate the default set of service clients."""
    return ServiceContainer(
        magenta_iot=MagentaIoTClient(),
        otthydromet=OTTHydrometClient(),
        postgres=PostgresClient(),
        broker=BrokerClient(),
        quantumleap=QuantumLeapClient(),
    )


def register_service_container(app: Flask, container: ServiceContainer) -> None:
    """Attach *container* to the Flask app for easy lookup."""
    app.extensions[_SERVICES_KEY] = container


def get_service_container(app: Flask | None = None) -> ServiceContainer:
    """Return the registered service container from the given or current app."""
    app = app or current_app
    container = app.extensions.get(_SERVICES_KEY)
    if container is None:  # pragma: no cover - configuration error
        raise RuntimeError("Service container has not been registered")
    return container
