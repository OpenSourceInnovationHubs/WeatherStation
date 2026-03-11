"""Service-level status & maintenance endpoints."""
from __future__ import annotations

from flask import Blueprint, jsonify, make_response

from app.services.container import get_service_container
from app.services.scheduler import SchedulerState

bp = Blueprint("status", __name__)


@bp.route("/status", methods=["GET"])
def status_report():
    """Return connectivity/auth flags for both external services."""
    services = get_service_container()
    otth_client = services.otthydromet
    iot_client = services.magenta_iot
    broker_client = services.broker
    ql_client = services.quantumleap
    pg_client = services.postgres

    add_conn = otth_client.check_connection()
    iot_conn = iot_client.check_connection()
    broker_conn = broker_client.check_connection()
    ql_conn = ql_client.check_connection()
    pg_conn = pg_client.check_connection()

    if add_conn and not otth_client.is_authenticated:
        otth_client.login()
    if iot_conn and not iot_client.is_authenticated:
        iot_client.login()
    pg_last_observed_at = pg_client.get_last_date_observed("etweatherobserved")
    scheduler_status = pg_client.get_scheduler_status() or {}
    ql_subscriptions = ql_client.get_subscriptions()
    ql_subscriptions_count=0 if ql_subscriptions is None else len(ql_subscriptions)

    scheduler_running = scheduler_status.get("running", SchedulerState.running)
    scheduler_last_update = scheduler_status.get("last_update", SchedulerState.last_update)
    scheduler_update_count = scheduler_status.get("update_count", SchedulerState.update_count)

    return jsonify(
        addUPI_connection_ok=add_conn,
        addUPI_authenticated=otth_client.is_authenticated,
        addUPI_session_id=otth_client.session_id,
        iotHub_connection_ok=iot_conn,
        iotHub_authenticated=iot_client.is_authenticated,
        iotHub_token=iot_client.token,
        broker_connection_ok=broker_conn,
        database_connection_string=
                f"{pg_client.host}:{pg_client.port}/{pg_client.database} as {pg_client.user}",
        database_connection_ok=pg_conn,
        database_last_observed_at=pg_last_observed_at,
        quantumleap_connection_ok=ql_conn,
        quantumleap_subscriptions_count=ql_subscriptions_count,
        scheduler_running=scheduler_running,
        scheduler_last_update=scheduler_last_update,
        scheduler_update_count=scheduler_update_count,
    )


@bp.route("/status/renew-session", methods=["POST"])
def renew_session():
    """Force a fresh addUPI session (logout → login)."""
    otth_client = get_service_container().otthydromet
    success = otth_client.recreate_session()
    code = 200 if success else 502
    return make_response(
        jsonify(
            success=success,
            addUPI_authenticated=otth_client.is_authenticated,
            session_id=otth_client.session_id,
        ),
        code,
    )


@bp.route("/status/renew-token", methods=["POST"])
def renew_token():
    """Force a fresh IoT-Hub access token (logout → login)."""
    iot_client = get_service_container().magenta_iot
    success = iot_client.recreate_token()
    code = 200 if success else 502
    return make_response(
        jsonify(
            success=success,
            iotHub_authenticated=iot_client.is_authenticated,
            token=iot_client.token,
        ),
        code,
    )


@bp.route("/status/clear-subscriptions", methods=["POST"])
def clear_subscriptions():
    """Delete all subscriptions for QuantumLeap."""
    ql_client = get_service_container().quantumleap
    ql_client.delete_subscriptions()
    return make_response(
        jsonify(
            quantumleap_subscriptions=ql_client.get_subscriptions(),
        ),
        200,
    )
