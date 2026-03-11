"""Base class for scheduler jobs."""
from __future__ import annotations

import datetime as dt
from typing import TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover - typing helper
    from app.services.container import ServiceContainer

class Job:
    """Base class for scheduler jobs."""
    def __init__(self, services: ServiceContainer | None = None) -> None:
        # last_observed_at is used to track the last time data was observed
        self.last_observed_at : str | None = (dt.datetime.utcnow() - dt.timedelta(days=1)).isoformat() + "Z"
        self.services = services

    # override in subclasses:
    def prepare(self) -> bool:
        """Prepare the job for execution."""
        return True

    def process_data(self, isfirstupdate: bool) -> list[dict] | None:
        """Process the job data."""
        return None
