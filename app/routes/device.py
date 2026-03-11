"""Endpoints related to the IoT‑Hub devices."""
from __future__ import annotations

from typing import Any

from flask import Blueprint, jsonify, request

from app.services.container import get_service_container
from app.utils.datetime_converter import DateTimeConverter

bp = Blueprint("device", __name__, url_prefix="/api")

# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------
def _parse_bool(val: str | None, *, default: bool = True) -> bool:
    """Return a boolean from various query‑string representations (1/0, true/false, yes/no)."""
    if val is None:
        return default
    return val.strip().lower() not in {"false", "0", "no"}



# ---------------------------------------------------------------------------
# /api/device  – basic devices info
# ---------------------------------------------------------------------------
@bp.route("/devices", methods=["GET"])
def devices_info():
    """Proxy the IoT‑Hub device JSON."""
    iot_client = get_service_container().magenta_iot
    info = iot_client.get_devices()
    if info is None:
        return jsonify(message="Devices information unavailable"), 503
    return jsonify(info)


# ---------------------------------------------------------------------------
# /api/device  – basic device info
# ---------------------------------------------------------------------------
@bp.route("/device", methods=["GET"])
def device_info():
    """Proxy the IoT‑Hub device JSON.

    Optional query parameters:
        id   - device id to pass to get_device_info()
        name - device name to pass to get_device_info()
    """
    iot_client = get_service_container().magenta_iot
    device_id = request.args.get("id")
    device_name = request.args.get("name")

    info = iot_client.get_device_info(id=device_id, name=device_name)
    if info is None:
        return jsonify(message="Device information unavailable"), 503
    return jsonify(info)


# ---------------------------------------------------------------------------
# /api/device/values – latest stored telemetry points
# ---------------------------------------------------------------------------
@bp.route("/device/values", methods=["GET"])
def device_values():
    """Return the latest time‑series points in ISO‑8601 format.

    Optional query string:
        id   - device id to pass to get_latest_values()
        name - device name to pass to get_latest_values()
        `?keys=temperature,humidity` → restrict to those fields only.
    """
    iot_client = get_service_container().magenta_iot
    device_id = request.args.get("id")
    device_name = request.args.get("name")
    keys_arg = request.args.get("keys")
    keys = keys_arg.split(",") if keys_arg else None

    raw = iot_client.get_latest_values(id=device_id, name=device_name, keys=keys)
    if raw is None:
        return jsonify(message="Values unavailable"), 503

    converted = {
        k: [
            {"ts": DateTimeConverter.ms_to_iso(int(point["ts"])), "value": point["value"]}
            for point in v
        ]
        for k, v in raw.items()
    }
    return jsonify(converted)


# ---------------------------------------------------------------------------
# /api/push‑values – push latest sensor readings
# ---------------------------------------------------------------------------
@bp.route("/push-values", methods=["POST"])
def push_values():
    """Push the newest OTT Hydromet readings to IoT‑Hub.

    **Query string**
        * `changedOnly=true` ← *default*  – only transmit readings whose value
          differs from the most recent value stored in IoT‑Hub.
        * `changedOnly=false`            – always transmit every reading.

    **JSON body (optional)**
        `{ "timestamp": "20250630T10:00:00" }` – Overrides the server time that
        gets attached to the telemetry in IoT‑Hub. Either compact or dashed ISO
        format is accepted.

    **Responses**
        * `200 OK`  – `{ "status": "ok", "pushed": <n> }` where `<n>` is the
          number of readings sent (might be *0* when nothing changed).
        * `4xx / 5xx` with explanatory message.
    """
    services = get_service_container()
    iot_client = services.magenta_iot
    ott_client = services.otthydromet
    # ---------------------------------------------------------------------
    # 1) Parse input
    # ---------------------------------------------------------------------
    req_json: dict[str, Any] = request.get_json(silent=True) or {}
    ts_str: str | None = req_json.get("timestamp")

    epoch_ms: int | None = None
    if ts_str is not None:
        epoch_ms = DateTimeConverter.iso_to_epoch_ms(ts_str)
        if epoch_ms is None:
            return (
                jsonify(
                    error="timestamp must be YYYYMMDDTHH:MM:SS or "
                    "YYYY-MM-DDTHH:MM:SS"
                ),
                400,
            )

    changed_only: bool = _parse_bool(request.args.get("changedOnly"), default=True)

    # ---------------------------------------------------------------------
    # 2) Ensure sensor list available – recreate session once if necessary
    # ---------------------------------------------------------------------
    if not ott_client.sensors:
        ott_client.recreate_session()
    if not ott_client.sensors:
        return jsonify(message="Sensor list unavailable"), 503

    # ---------------------------------------------------------------------
    # 3) Fetch current readings from OTT Hydromet
    # ---------------------------------------------------------------------
    readings: list[dict[str, Any]] | list[Any]
    if ts_str:
        readings = ott_client.current_readings(date_from=ts_str)
    else:
        readings = ott_client.current_readings(force=True)

    if not readings:
        return jsonify(message="No readings available"), 503

    # ---------------------------------------------------------------------
    # 4) When requested, keep *only* the readings whose value changed
    # ---------------------------------------------------------------------
    if changed_only:
        readings = iot_client.get_changed_values(readings)

    # Nothing new? – Return early.
    if not readings:
        return jsonify(status="ok", pushed=0), 200

    # ---------------------------------------------------------------------
    # 5) Send telemetry to IoT‑Hub
    # ---------------------------------------------------------------------
    success = iot_client.send_telemetry(readings, timestamp=epoch_ms)
    if not success:
        return jsonify(message="Failed to push to IoT‑Hub"), 502

    return jsonify(status="ok", pushed=len(readings)), 200
