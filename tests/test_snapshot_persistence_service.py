
import pytest

from app.models.metric import Metric
from app.models.process import ProcessInfo
from app.models.snapshot import SystemSnapshot
from app.storage.database import Database
from app.storage.snapshot_persistence_service import (
    SnapshotPersistenceService,
)


@pytest.fixture
def database(tmp_path):
    db = Database(tmp_path / "test_sentinelops.db")
    db.initialize()
    return db


@pytest.fixture
def service(database):
    return SnapshotPersistenceService(database)


@pytest.fixture
def sample_snapshot():
    from datetime import datetime, timezone

    timestamp = datetime.now(timezone.utc)

    metrics = [
        Metric(
            name="cpu_usage",
            value=45.5,
            unit="percent",
            timestamp=timestamp,
            source="system",
        ),
        Metric(
            name="memory_usage",
            value=62.3,
            unit="percent",
            timestamp=timestamp,
            source="system",
        ),
    ]

    processes = [
        ProcessInfo(
            pid=1001,
            name="python",
            cpu_percent=12.5,
            memory_mb=150.0,
        ),
        ProcessInfo(
            pid=1002,
            name="bash",
            cpu_percent=3.2,
            memory_mb=25.0,
        ),
    ]

    return SystemSnapshot(
        timestamp=timestamp,
        metrics=metrics,
        processes=processes,
    )


def test_save_snapshot_persists_all_records(
    service, database, sample_snapshot
):
    result = service.save_snapshot(sample_snapshot)

    assert result.snapshot_id > 0
    assert result.metrics_saved == 2
    assert result.processes_saved == 2

    with database.connect() as connection:
        snapshot = connection.execute(
            "SELECT * FROM snapshots WHERE snapshot_id = ?",
            (result.snapshot_id,),
        ).fetchone()

        metrics = connection.execute(
            "SELECT * FROM metrics WHERE snapshot_id = ?",
            (result.snapshot_id,),
        ).fetchall()

        processes = connection.execute(
            "SELECT * FROM processes WHERE snapshot_id = ?",
            (result.snapshot_id,),
        ).fetchall()

    assert snapshot is not None
    assert len(metrics) == 2
    assert len(processes) == 2


def test_save_snapshot_returns_correct_counts(
    service, sample_snapshot
):
    result = service.save_snapshot(sample_snapshot)

    assert result.metrics_saved == len(sample_snapshot.metrics)
    assert result.processes_saved == len(sample_snapshot.processes)


def test_transaction_rolls_back_when_metric_insert_fails(
    service, database, sample_snapshot
):
    # An invalid metric value violates the NOT NULL constraint.
    invalid_metric = Metric(
        name="invalid_metric",
        value=None,
        unit="percent",
        timestamp=sample_snapshot.timestamp,
        source="test",
    )

    invalid_snapshot = SystemSnapshot(
        timestamp=sample_snapshot.timestamp,
        metrics=[invalid_metric],
        processes=sample_snapshot.processes,
    )

    with pytest.raises(Exception):
        service.save_snapshot(invalid_snapshot)

    with database.connect() as connection:
        snapshot_count = connection.execute(
            "SELECT COUNT(*) FROM snapshots"
        ).fetchone()[0]

    assert snapshot_count == 0


def test_transaction_rolls_back_when_process_insert_fails(
    service, database, sample_snapshot
):
    # Duplicate PIDs violate the composite primary key.
    duplicate_processes = [
        ProcessInfo(
            pid=2001,
            name="python",
            cpu_percent=10.0,
            memory_mb=100.0,
        ),
        ProcessInfo(
            pid=2001,
            name="python_duplicate",
            cpu_percent=5.0,
            memory_mb=50.0,
        ),
    ]

    invalid_snapshot = SystemSnapshot(
        timestamp=sample_snapshot.timestamp,
        metrics=sample_snapshot.metrics,
        processes=duplicate_processes,
    )

    with pytest.raises(Exception):
        service.save_snapshot(invalid_snapshot)

    with database.connect() as connection:
        snapshot_count = connection.execute(
            "SELECT COUNT(*) FROM snapshots"
        ).fetchone()[0]

        metric_count = connection.execute(
            "SELECT COUNT(*) FROM metrics"
        ).fetchone()[0]

        process_count = connection.execute(
            "SELECT COUNT(*) FROM processes"
        ).fetchone()[0]

    assert snapshot_count == 0
    assert metric_count == 0
    assert process_count == 0
