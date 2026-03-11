#!/usr/bin/env python3
"""Scheduler for periodic data fetching and pushing to IoT-Hub and FIWARE infrastructure."""
import logging
import os
import threading
import time
import datetime as dt

from app.domain.job import Job
from app.domain.pointofinterest import PointOfInterestJob
from app.domain.weatherstation import WeatherStationJob
from app.logging_config import configure_logging
from app.services.container import ServiceContainer, create_service_container


logger = logging.getLogger(__name__)


class SchedulerState:
    """Thread-safe Shared state for the scheduler thread."""
    lock = threading.Lock()
    running : bool = False
    last_update : str | None = None
    update_count : int = 0


class Scheduler:
    """
    Scheduler thread for periodic data fetching and 
    pushing to IoT-Hub and FIWARE infrastructure.
    """
    def __init__(self, services: ServiceContainer | None = None):
        self.interval_seconds = int(os.getenv("INTERVAL_SECONDS", "60"))
        self.services = services or create_service_container()
        self.thread = threading.Thread(target=self._run_loop, daemon=True)
        self.pg_client = self.services.postgres

        self.jobs : list[Job] = []
        self.jobs.append(PointOfInterestJob(self.services))
        self.jobs.append(WeatherStationJob(self.services))


    def start(self) -> None:
        """Start the scheduler in a background thread."""
        logger.info("Scheduler running every %s seconds", self.interval_seconds)
        self.thread.start()


    def run_forever(self) -> None:
        """Run the scheduler loop in the current thread (blocking)."""
        logger.info("Scheduler running every %s seconds", self.interval_seconds)
        self._run_loop()


    def _run_loop(self) -> None:
        """Main loop for the scheduler, fetching data and pushing it to IoT-Hub and Context-Broker."""
        logger.info("Scheduler loop started")
        with SchedulerState.lock:
            SchedulerState.running = True
            SchedulerState.last_update = None
            SchedulerState.update_count = 0
        self._persist_status(running=True, last_update=None)
        try:
            while True:
                time.sleep(self.interval_seconds)
                try:
                    logger.debug("Scheduler triggered")
                    with SchedulerState.lock:
                        isfirstupdate = (SchedulerState.update_count % self.interval_seconds) == 0

                    # Execute all jobs
                    for job in self.jobs:
                        if not job.prepare():
                            continue

                        entities = job.process_data(isfirstupdate)
                        if not entities:
                            continue

                        self._send_to_broker(entities)

                    # Update the last update timestamp in a thread-safe way
                    current_ts = dt.datetime.now(dt.timezone.utc)
                    with SchedulerState.lock:
                        SchedulerState.update_count += 1
                        SchedulerState.last_update = current_ts.isoformat()
                        logger.info("Last update timestamp: %s", SchedulerState.last_update)
                        persisted_count = SchedulerState.update_count
                    self._persist_status(running=True, last_update=current_ts, update_count=persisted_count)

                except RuntimeError:
                    logger.exception("Runtime error in scheduler")
                except ValueError as exc:
                    logger.error("Value error in scheduler: %s", exc)
        finally:
            with SchedulerState.lock:
                SchedulerState.running = False
                persisted_count = SchedulerState.update_count
            self._persist_status(
                running=False,
                last_update=dt.datetime.now(dt.timezone.utc),
                update_count=persisted_count,
            )
            logger.warning("Scheduler loop finished")

    def _persist_status(
        self,
        *,
        running: bool,
        last_update: dt.datetime | None,
        update_count: int | None = None,
    ) -> None:
        if update_count is None:
            with SchedulerState.lock:
                update_count = SchedulerState.update_count
        try:
            self.pg_client.set_scheduler_status(
                running=running,
                last_update=last_update,
                update_count=update_count,
            )
        except Exception:  # pragma: no cover - defensive logging
            logger.warning("Unable to persist scheduler status", exc_info=True)


    def _send_to_broker(self, entities: list[dict]) -> bool:
        """Send the entities to Context-Broker"""
        try:
            for entity in entities:
                entity_id = entity.get("id")
                if not entity_id:
                    logger.warning("Entity ID is missing in the entity, skipping")
                    continue

                # Ensure that there is a subscription for QuantumLeap
                ql_client = self.services.quantumleap
                subscription_id = ql_client.get_subscription_id_from_entity_id(entity_id)
                if not ql_client.get_subscription(subscription_id):
                    ql_client.create_subscription(subscription_id, entity)

                # Create or update the entity in Context-Broker
                broker_client = self.services.broker
                if not broker_client.get_entity(entity_id):
                    broker_client.create_entity(entity_id, entity)
                    logger.info("Created entity %s", entity_id)
                else:
                    broker_client.update_entity(entity_id, entity)
                    logger.info("Updated entity %s", entity_id)

            logger.info("Successfully pushed %s NGSI-LD entities to Context-Broker", len(entities))
            return True
        except Exception:
            logger.error("Failed to push entities to Context-Broker", exc_info=True)
            return False



if __name__ == "__main__":
    configure_logging()
    Scheduler().run_forever()
