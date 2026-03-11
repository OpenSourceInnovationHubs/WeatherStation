#!/usr/bin/env bash
set -euo pipefail

# Activate any virtualenv-specific hooks here if needed

# Default command starts gunicorn with 4 workers
exec gunicorn \
    --bind "0.0.0.0:${GUNICORN_PORT:-8080}" \
    --workers 1 \
    --worker-class sync \
    "app:create_app()"
