
SCHEMA = """
CREATE TABLE IF NOT EXISTS snapshots (
    snapshot_id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS metrics (
    metric_id INTEGER PRIMARY KEY AUTOINCREMENT,
    snapshot_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    value REAL NOT NULL,
    unit TEXT NOT NULL,
    timestamp TEXT NOT NULL,
    source TEXT NOT NULL,

    FOREIGN KEY (snapshot_id)
        REFERENCES snapshots(snapshot_id)
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS processes (
    snapshot_id INTEGER NOT NULL,
    pid INTEGER NOT NULL,
    name TEXT NOT NULL,
    cpu_percent REAL NOT NULL,
    memory_mb REAL NOT NULL,

    PRIMARY KEY (snapshot_id, pid),

    FOREIGN KEY (snapshot_id)
        REFERENCES snapshots(snapshot_id)
        ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_snapshots_timestamp
    ON snapshots(timestamp);

CREATE INDEX IF NOT EXISTS idx_metrics_name_timestamp
    ON metrics(name, timestamp);

CREATE INDEX IF NOT EXISTS idx_metrics_snapshot_id
    ON metrics(snapshot_id);

CREATE INDEX IF NOT EXISTS idx_processes_name
    ON processes(name);
"""
