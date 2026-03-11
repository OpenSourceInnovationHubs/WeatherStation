"""Kubernetes-style liveness and readiness probes."""
from __future__ import annotations

import datetime as dt

from flask import Blueprint, jsonify

bp = Blueprint("health", __name__)


@bp.route("/health", methods=["GET"])
def health():
    """Lightweight liveness probe."""
    return jsonify(status="ok", ts=dt.datetime.utcnow().isoformat() + "Z")


@bp.route("/ready", methods=["GET"])
def ready():
    """Readiness probe (add deeper checks when integrations are ready)."""
    # e.g., try hitting Magenta IoT or FIWARE here.
    return jsonify(status="ready")
