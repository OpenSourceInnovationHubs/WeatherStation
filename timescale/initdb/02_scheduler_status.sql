-- Scheduler status tracking table for the background worker
CREATE TABLE IF NOT EXISTS scheduler_status (
    id SMALLINT PRIMARY KEY,
    running BOOLEAN NOT NULL DEFAULT FALSE,
    last_update TIMESTAMPTZ NULL,
    update_count BIGINT NOT NULL DEFAULT 0,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

INSERT INTO scheduler_status (id, running, last_update, update_count)
VALUES (1, FALSE, NULL, 0)
ON CONFLICT (id) DO NOTHING;
