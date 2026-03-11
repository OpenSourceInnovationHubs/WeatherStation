""""Simple wrapper around asynchronous PostgreSQL connections."""
import os
import asyncio
import logging
from datetime import datetime
from typing import Any, Dict

import asyncpg

logger = logging.getLogger(__name__)

class PostgresClient:
    """Simple wrapper around asynchronous PostgreSQL connections."""
    def __init__(self):
        self.user = os.getenv("POSTGRES_DB_USER")
        self.password = os.getenv("POSTGRES_DB_PASS")
        self.database = os.getenv("POSTGRES_DB_NAME")
        self.host = os.getenv("POSTGRES_HOST")
        self.port = os.getenv("POSTGRES_PORT")

    async def _async_connect(self):
        """Establish a connection to the PostgreSQL database asynchronously."""
        logger.info("Connecting to PostgreSQL at %s:%s as %s", self.host, self.port, self.user)
        return await asyncpg.connect(
            user=self.user,
            password=self.password,
            database=self.database,
            host=self.host,
            port=self.port
        )

    def check_connection(self) -> bool:
        """Check if the database connection can be established synchronously."""
        async def _check():
            try:
                conn = await self._async_connect()
                await conn.close()
                return True
            except Exception:
                return False

        return asyncio.run(_check())

    def get_last_date_observed(self, tablename:str) -> str | None:
        """Get the most recent date observed from the specified table synchronously."""
        async def _get_last_date():
            query = f"SELECT MAX(dateobserved) FROM {tablename}"
            try:
                conn = await self._async_connect()
                result = await conn.fetchval(query)
                await conn.close()
                if result:
                    iso_date = result.isoformat()
                    logger.info("Last date observed for %s: %s", tablename, iso_date)
                    return iso_date
                return None
            except Exception as e:
                logger.warning("Error executing query on %s: %s", tablename, e)
                return None

        return asyncio.run(_get_last_date())

    def set_scheduler_status(
        self,
        *,
        running: bool,
        last_update: datetime | None,
        update_count: int,
    ) -> None:
        """Persist the most recent scheduler heartbeat into TimescaleDB."""

        async def _set_status():
            query = """
                INSERT INTO scheduler_status (id, running, last_update, update_count, updated_at)
                VALUES (1, $1, $2, $3, NOW())
                ON CONFLICT (id) DO UPDATE SET
                    running = EXCLUDED.running,
                    last_update = EXCLUDED.last_update,
                    update_count = EXCLUDED.update_count,
                    updated_at = NOW();
            """
            conn = await self._async_connect()
            try:
                await conn.execute(query, running, last_update, update_count)
            finally:
                await conn.close()

        try:
            asyncio.run(_set_status())
        except Exception as exc:  # pragma: no cover - defensive logging
            logger.warning("Failed to persist scheduler status: %s", exc)

    def get_scheduler_status(self) -> Dict[str, Any] | None:
        """Fetch the latest scheduler status snapshot from TimescaleDB."""

        async def _get_status():
            query = """
                SELECT running, last_update, update_count, updated_at
                FROM scheduler_status
                WHERE id = 1
            """
            conn = await self._async_connect()
            try:
                return await conn.fetchrow(query)
            finally:
                await conn.close()

        try:
            row = asyncio.run(_get_status())
        except Exception as exc:
            logger.warning("Failed to fetch scheduler status: %s", exc)
            return None

        if not row:
            return None

        last_update = row["last_update"]
        updated_at = row["updated_at"]
        return {
            "running": row["running"],
            "last_update": last_update.isoformat() if last_update else None,
            "update_count": row["update_count"],
            "updated_at": updated_at.isoformat() if updated_at else None,
        }
