# syntax=docker/dockerfile:1

########################
# 1. build / deps tier #
########################
FROM python:3.12-slim AS builder

# Speed-ups and good defaults
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /build

# System libs needed for wheels that use native code
RUN apt-get update -qq && \
    apt-get install -y --no-install-recommends build-essential && \
    rm -rf /var/lib/apt/lists/*

# Copy only the lock / requirements first (leverages Docker cache)
COPY requirements.txt .

# Pre-compile requirements into wheels
# (Build wheels for project deps **and gunicorn**)
RUN pip install --upgrade pip wheel \
 && pip wheel --no-cache-dir --no-deps -r requirements.txt -w /wheels \
 && pip wheel --no-cache-dir --no-deps gunicorn -w /wheels


########################
# 2. slim runtime tier #
########################
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_HOME=/opt/weatherstation-service 

WORKDIR ${APP_HOME}

# Install curl for the healthcheck
RUN apt-get update && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*

# Install Python deps from the wheelhouse created above
COPY --from=builder /wheels /wheels
RUN pip install --no-cache-dir /wheels/* && \
    rm -rf /wheels

# Copy application code
COPY app ./app
COPY POIs.csv .
COPY requirements.txt ./
COPY entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod +x /usr/local/bin/entrypoint.sh

# Create non-root user for security
RUN adduser --disabled-password --gecos '' appuser && \
    chown -R appuser:appuser ${APP_HOME}
USER appuser

EXPOSE 8080
ENV FLASK_ENV=production

#ENTRYPOINT ["/usr/local/bin/entrypoint.sh"] # for gunicorn
CMD ["flask", "run", "--host", "0.0.0.0", "--port", "8080"]
