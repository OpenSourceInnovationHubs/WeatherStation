"""Flask application factory for the Weather-Station service."""
from __future__ import annotations

from importlib import import_module
from typing import Type

from flask import Flask

from app.services.container import (
    ServiceContainer,
    create_service_container,
    register_service_container,
)
from app.logging_config import configure_logging
from .config import BaseConfig, get_config


# Register all blueprints here
BLUEPRINTS = (
    "app.routes.health",
    "app.routes.weather",
    "app.routes.status",
    "app.routes.device",
)


def _register_blueprints(app: Flask) -> None:
    for dotted_path in BLUEPRINTS:
        mod = import_module(dotted_path)
        bp = getattr(mod, "bp", None)
        if bp is None:  # pragma: no cover
            raise RuntimeError(f"No 'bp' Blueprint in {dotted_path}")
        app.register_blueprint(bp)


def create_app(
    config_name: str | None = None,
    *,
    services: ServiceContainer | None = None,
) -> Flask:
    """Create and configure the Flask application."""
    cfg: Type[BaseConfig] = get_config(config_name)
    app = Flask(__name__)
    app.config.from_object(cfg)

    configure_logging(cfg.LOG_LEVEL)

    container = services or create_service_container()
    register_service_container(app, container)

    # Initialize Routes
    _register_blueprints(app)

    return app
