"""CLI entrypoint to run the background scheduler as a dedicated process."""
from __future__ import annotations

from app.logging_config import configure_logging
from app.services.scheduler import Scheduler


def main() -> None:
    """Configure logging and start the scheduler loop."""
    configure_logging()
    Scheduler().run_forever()


if __name__ == "__main__":  # pragma: no cover - integration entrypoint
    main()
