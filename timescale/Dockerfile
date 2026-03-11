FROM timescale/timescaledb-ha:pg15-all

# Ship all init scripts (extensions + schema) so container init is self-contained.
COPY ./initdb/ /docker-entrypoint-initdb.d/
