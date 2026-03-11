"""Utility functions for date-time conversions."""
from datetime import datetime, timezone
import re


class DateTimeConverter:
    """Utility class for converting date-time strings."""

    def __init__(self, ts):
        self.datetime = datetime.now(tz=timezone.utc)

        if ts:
            if isinstance(ts, str):
                self.datetime = self.from_iso8601(ts)
            elif isinstance(ts, datetime):
                self.datetime = ts
            elif isinstance(ts, int):
                self.datetime = self.from_unix_epoch_ms(ts)


    def isoformat(self) -> str:
        """Return the datetime as an ISO 8601 string with timezone.

        Returns:
            str: The date-time string in ISO 8601 format with timezone.
        """
        return self.datetime.isoformat()


    def isoformatZ(self) -> str:
        """Return the datetime as an ISO 8601 string with timezone.

        Returns:
            str: The date-time string in ISO 8601 format with timezone.
        """
        return self.datetime.isoformat().replace("+00:00", "Z")


    @staticmethod
    def from_iso8601(dt_string: str) -> datetime:
        """Convert various date-time string formats to ISO 8601 with timezone.

        Args:
            dt_string (str): The date-time string to convert.

        Returns:
            str: The converted date-time string in ISO 8601 format with timezone.
        """

        # Try Python's ISO parser first (handles microseconds + timezone offsets)
        try:
            parsed = datetime.fromisoformat(dt_string)
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=timezone.utc)
            return parsed
        except ValueError:
            pass

        # if dt_string uses YYYY-MM-DDThh:mm:ss, append timezone
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}", dt_string):
            return (datetime.strptime(dt_string, "%Y-%m-%dT%H:%M:%S")
                    .replace(tzinfo=timezone.utc))
        # if dt_string uses YYYYMMDDThh:mm:ss, convert briefly
        if re.fullmatch(r"\d{8}T\d{2}:\d{2}:\d{2}", dt_string):
            return (datetime.strptime(dt_string, "%Y%m%dT%H:%M:%S")
                    .replace(tzinfo=timezone.utc))

        raise ValueError(f"Unsupported date-time format: {dt_string}")


    @staticmethod
    def from_unix_epoch_ms(epoch_ms: int) -> datetime:
        """Convert epoch milliseconds to a datetime object with timezone.

        Args:
            epoch_ms (int): The epoch time in milliseconds.

        Returns:
            datetime: The corresponding datetime object with timezone.
        """
        return datetime.fromtimestamp(epoch_ms / 1000, tz=timezone.utc)


    @staticmethod
    def iso_to_epoch_ms(ts_str: str) -> int | None:
        """Convert either “YYYYMMDDTHH:MM:SS” or “YYYY‑MM‑DDTHH:MM:SS” → epoch‑ms UTC."""
        for fmt in ("%Y%m%dT%H:%M:%S", "%Y-%m-%dT%H:%M:%S"):
            try:
                return int(
                    datetime.strptime(ts_str, fmt)
                    .replace(tzinfo=timezone.utc)
                    .timestamp()
                    * 1000
                )
            except ValueError:
                continue
        return None


    @staticmethod
    def ms_to_iso(ms: int) -> str:
        """Convert epoch‑ms → ISO‑8601 “YYYY‑MM‑DDTHH:MM:SSZ”."""
        return datetime.utcfromtimestamp(ms / 1000).strftime("%Y-%m-%dT%H:%M:%SZ")
