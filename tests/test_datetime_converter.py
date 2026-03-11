from datetime import datetime, timezone

from app.utils.datetime_converter import DateTimeConverter


def test_from_iso8601_with_microseconds_and_timezone():
    iso_value = "2025-11-18T08:33:35.669081+00:00"

    result = DateTimeConverter.from_iso8601(iso_value)

    assert result == datetime(2025, 11, 18, 8, 33, 35, 669081, tzinfo=timezone.utc)
