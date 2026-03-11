"""Placeholder REST endpoints for weather data access."""
from __future__ import annotations

from flask import Blueprint, Response, jsonify, request

from app.services.container import get_service_container

bp = Blueprint("weather", __name__, url_prefix="/api")


@bp.route("/observations", methods=["GET"])
def list_observations() -> tuple[Response, int]:
    """Return a placeholder response until the endpoint is implemented."""
    return jsonify(message="Not implemented"), 501


@bp.route("/sensors", methods=["GET"])
def list_sensors() -> Response | tuple[Response, int]:
    """Return the cached flat sensor list or ``503`` when unavailable."""
    otth_client = get_service_container().otthydromet
    sensors = otth_client.sensors
    if not sensors:
        otth_client.recreate_session()
        sensors = otth_client.sensors

    if not sensors:
        return jsonify(message="Sensor list unavailable"), 503
    return jsonify(sensors=sensors)


@bp.route("/values", methods=["GET"])
def list_values() -> Response | tuple[Response, int]:
    """Return the latest sensor readings, optionally filtered by timestamp."""
    otth_client = get_service_container().otthydromet
    # Ensure sensor list exists — renew session once if necessary
    if not otth_client.sensors:
        otth_client.recreate_session()
    if not otth_client.sensors:
        return jsonify(message="Sensor list unavailable"), 503

    ts = request.args.get("timestamp")
    if ts and len(ts.replace("-", "")) != 17:  # rudimentary check
        return jsonify(error="timestamp format must be YYYYMMDDTHH:MM:SS"), 400

    readings = (
        otth_client.current_readings(date_from=ts)
        if ts
        else otth_client.current_readings(force=True)
    )
    if not readings:
        return jsonify(message="Values unavailable"), 503
    return jsonify(values=readings)
