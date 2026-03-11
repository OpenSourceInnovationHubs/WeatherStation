-- Enable in template1 so all future created DBs inherit the extensions
\connect template1
CREATE EXTENSION IF NOT EXISTS timescaledb;
CREATE EXTENSION IF NOT EXISTS postgis;
-- Optional but useful for topology features
CREATE EXTENSION IF NOT EXISTS postgis_topology;

-- Create the TimescaleDB/PostGIS bridge if it exists in this image
DO $$
BEGIN
  IF EXISTS (SELECT 1 FROM pg_available_extensions WHERE name = 'timescaledb_postgis') THEN
    CREATE EXTENSION IF NOT EXISTS timescaledb_postgis;
  END IF;
END $$;

-- Also enable in the default 'postgres' database so you can use it right away
\connect postgres
CREATE EXTENSION IF NOT EXISTS timescaledb;
CREATE EXTENSION IF NOT EXISTS postgis;
DO $$
BEGIN
  IF EXISTS (SELECT 1 FROM pg_available_extensions WHERE name = 'timescaledb_postgis') THEN
    CREATE EXTENSION IF NOT EXISTS timescaledb_postgis;
  END IF;
END $$;


-- Create the 'weatherstation-db' database if it does not exist, and enable extensions there
\set db 'weatherstation-db'
SELECT format('CREATE DATABASE %I;', :'db')
WHERE NOT EXISTS (SELECT 1 FROM pg_database WHERE datname = :'db');
\gexec

\connect "weatherstation-db"
CREATE EXTENSION IF NOT EXISTS timescaledb;
CREATE EXTENSION IF NOT EXISTS postgis;
DO $$
BEGIN
  IF EXISTS (SELECT 1 FROM pg_available_extensions WHERE name = 'timescaledb_postgis') THEN
    CREATE EXTENSION IF NOT EXISTS timescaledb_postgis;
  END IF;
END $$;