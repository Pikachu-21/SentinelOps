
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


-- Monitoring rules
CREATE TABLE IF NOT EXISTS monitoring_rules (
    rule_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    metric_name TEXT NOT NULL,
    operator TEXT NOT NULL,
    threshold REAL NOT NULL,
    severity TEXT NOT NULL,
    duration_seconds INTEGER NOT NULL DEFAULT 0,
    enabled INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL,

    CHECK (length(trim(rule_id)) > 0),
    CHECK (length(trim(name)) > 0),
    CHECK (length(trim(metric_name)) > 0),
    CHECK (operator IN ('>', '>=', '<', '<=', '==')),
    CHECK (severity IN ('info', 'warning', 'critical')),
    CHECK (duration_seconds >= 0),
    CHECK (enabled IN (0, 1))
);

-- Persistent evaluation state for duration-based rules
CREATE TABLE IF NOT EXISTS rule_states (
    rule_id TEXT PRIMARY KEY,
    pending_since TEXT,
    last_evaluated_at TEXT,
    consecutive_count INTEGER NOT NULL DEFAULT 0,

    CHECK (consecutive_count >= 0),

    FOREIGN KEY (rule_id)
        REFERENCES monitoring_rules(rule_id)
        ON DELETE CASCADE
);

-- Incident history
CREATE TABLE IF NOT EXISTS incidents (
    incident_id INTEGER PRIMARY KEY AUTOINCREMENT,
    rule_id TEXT NOT NULL,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    severity TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'active',
    triggered_value REAL NOT NULL,
    latest_value REAL NOT NULL,
    threshold_value REAL NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    resolved_at TEXT,

    CHECK (severity IN ('info', 'warning', 'critical')),
    CHECK (status IN ('active', 'resolved')),
    CHECK (
        (status = 'active' AND resolved_at IS NULL)
        OR
        (status = 'resolved' AND resolved_at IS NOT NULL)
    ),

    FOREIGN KEY (rule_id)
        REFERENCES monitoring_rules(rule_id)
        ON DELETE RESTRICT
);

-- Incident lookup indexes
CREATE INDEX IF NOT EXISTS idx_incidents_rule_status
    ON incidents(rule_id, status);

CREATE INDEX IF NOT EXISTS idx_incidents_created_at
    ON incidents(created_at);

-- Enforce one active incident per rule
CREATE UNIQUE INDEX IF NOT EXISTS idx_one_active_incident_per_rule
    ON incidents(rule_id)
    WHERE status = 'active';
"""
