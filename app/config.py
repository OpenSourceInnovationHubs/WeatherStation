"""Centralised configuration for all environments."""
from __future__ import annotations

class BaseConfig:
    """Settings shared by all configs."""

    APP_NAME = "weatherstation-service"
    LOG_LEVEL = "INFO"

    # Flask
    JSON_SORT_KEYS = False
    TESTING = False
    DEBUG = False


class DevelopmentConfig(BaseConfig):
    """Development environment settings."""
    DEBUG = True
    LOG_LEVEL = "DEBUG"


class ProductionConfig(BaseConfig):
    """Production environment settings."""


class TestingConfig(BaseConfig):
    """Testing environment settings."""
    TESTING = True
    LOG_LEVEL = "WARNING"


CONFIG_LOOKUP = {
    None: DevelopmentConfig,  # default when FLASK_ENV not set
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}


def get_config(name: str | None) -> type[BaseConfig]:
    """Return the right config class for *name*."""
    return CONFIG_LOOKUP.get(name, DevelopmentConfig)
