""" Context-Broker Client Module
This module provides a client to interact with the Context Broker."""
import json
import logging
import os
from typing import Any, Mapping

import requests

logger = logging.getLogger(__name__)


class BrokerClient:
    """Simple wrapper around the Context-Broker REST API."""

    def __init__(self) -> None:
        self.base_url = os.getenv("BROKER_URL", "http://localhost:9090") # Orion: 1026 | Scorpio: 9090
        self.timeout: int = 5
        self.headers = {
            "Content-Type": "application/ld+json",
            "Accept": "application/ld+json",
        }
        self.is_scorpio = ":9090" in self.base_url.lower()
        logger.info("Context Broker URL: %s (is_scorpio=%s, timeout=%d s)",
                    self.base_url, self.is_scorpio, self.timeout )


    def check_connection(self) -> bool:
        """Return ``True`` when the broker answers ``/version`` within the timeout."""
        try:
            if self.is_scorpio:
                response = requests.get(f"{self.base_url}/q/health", timeout=self.timeout)
            else:
                response = requests.get(f"{self.base_url}/version", timeout=self.timeout)
            return response.status_code == 200
        except requests.RequestException as e:
            logger.error("Context Broker connection error: %s", e)
            return False


    def create_entity(self, entity_id: str, entity: Mapping[str, Any]) -> dict | None:
        """Create an entity and return the freshly stored representation on success."""

        url = f"{self.base_url}/ngsi-ld/v1/entities/"

        response = requests.post(url, json=entity, headers=self.headers, timeout=self.timeout)
        if response.status_code != 201:
            logger.error("Failed to create entity %s: %s - %s",
                         entity_id, response.status_code, response.text)
            logger.debug(json.dumps(entity, indent=2))
            return None
        return self.get_entity(entity_id)


    def get_entity(self, entity_id: str) -> dict | None:
        """Return the JSON representation of an entity or ``None`` when missing."""
        url = f"{self.base_url}/ngsi-ld/v1/entities/{entity_id}"
        response = requests.get(url, timeout=self.timeout, headers=self.headers)
        if response.status_code == 200:
            return response.json()

        logger.warning("Entity %s not found: %s - %s", entity_id, response.status_code, response.text)
        return None


    def delete_entity(self, entity_id: str) -> bool:
        """Delete the entity and return ``True`` if Context-Broker confirms the removal."""
        url = f"{self.base_url}/ngsi-ld/v1/entities/{entity_id}"
        response = requests.delete(url, timeout=self.timeout, headers=self.headers)
        if response.status_code == 204:
            return True
        logger.warning("Failed to delete entity %s: %s - %s", entity_id, response.status_code, response.text)
        return False


    def update_entity(self, entity_id: str, entity: Mapping[str, Any]) -> bool:
        """Patch mutable attributes of an existing entity, ignoring read-only fields."""

        url = f"{self.base_url}/ngsi-ld/v1/entities/{entity_id}/attrs"

        payload = entity.copy()
        # remove the readonly fields when existing
        if 'id' in payload:
            del payload['id']
        if 'type' in payload:
            del payload['type']

        response = requests.post(url, json=payload, headers=self.headers, timeout=self.timeout)
        if response.status_code != 204:
            logger.error("Failed to update entity %s: %s - %s",
                         entity_id, response.status_code, response.text)
            return False
        return True
