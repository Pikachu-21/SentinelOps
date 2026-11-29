
from datetime import datetime, timedelta, timezone
import sqlite3

import pytest

from app.models.metric import Metric
from app.storage.database import Database
from app.storage.metric_repository import MetricRepository


@pytest.fixture
def database(tmp_path):
    db = Database(tmp_path / "sentinelops.db")
    db.initialize()

    with db.connect() as connection:
        connection.execute(
            """
            INSERT INTO snapshots (timestamp)
            VALUES (?)
            """,
            ("2026-11-29T00:00:00+00:00",),
        )

    return db


@pytest.fixture
def repository(database):
    return MetricRepository(database)


@pytest.fixture
def snapshot_id(database):
    with database.connect() as connection:
        result = connection.execute(
            "SELECT snapshot_id FROM snapshots"
        ).fetchone()

    return result["snapshot_id"]


def create_metric(name, value, unit, source):
    return Metric(
        name=name,
        value=value,
        unit=unit,
        timestamp=datetime.now(timezone.utc),
        source=source,
    )


# --------------------------------------------------
# Metric persistence tests
# --------------------------------------------------

def test_save_metrics_inserts_batch(
    repository,
    database,
    snapshot_id,
):
    metrics = [
        create_metric("cpu_usage", 45.2, "percent", "cpu"),
        create_metric("memory_usage", 67.5, "percent", "memory"),
    ]

    inserted = repository.save_metrics(snapshot_id, metrics)

    assert inserted == 2

    with database.connect() as connection:
        rows = connection.execute(
            """
            SELECT name
            FROM metrics
            WHERE snapshot_id = ?
            ORDER BY metric_id
            """,
            (snapshot_id,),
        ).fetchall()

    assert len(rows) == 2
    assert rows[0]["name"] == "cpu_usage"
    assert rows[1]["name"] == "memory_usage"


def test_save_metrics_returns_zero_for_empty_batch(
    repository,
    database,
    snapshot_id,
):
    inserted = repository.save_metrics(snapshot_id, [])

    assert inserted == 0

    with database.connect() as connection:
        count = connection.execute(
            """
            SELECT COUNT(*) AS total
            FROM metrics
            WHERE snapshot_id = ?
            """,
            (snapshot_id,),
        ).fetchone()["total"]

    assert count == 0


def test_save_metrics_preserves_metric_values(
    repository,
    database,
    snapshot_id,
):
    metric = create_metric(
        "disk_usage",
        72.4,
        "percent",
        "disk",
    )

    repository.save_metrics(snapshot_id, [metric])

    with database.connect() as connection:
        row = connection.execute(
            """
            SELECT name, value, unit, source, timestamp
            FROM metrics
            WHERE snapshot_id = ?
            """,
            (snapshot_id,),
        ).fetchone()

    assert row["name"] == metric.name
    assert row["value"] == metric.value
    assert row["unit"] == metric.unit
    assert row["source"] == metric.source
    assert row["timestamp"] == metric.timestamp.isoformat()


def test_save_metrics_rolls_back_invalid_batch(
    repository,
    database,
    snapshot_id,
):
    valid_metric = create_metric(
        "cpu_usage",
        50.0,
        "percent",
        "cpu",
    )

    invalid_metric = create_metric(
        None,
        60.0,
        "percent",
        "memory",
    )

    with pytest.raises(sqlite3.IntegrityError):
        repository.save_metrics(
            snapshot_id,
            [valid_metric, invalid_metric],
        )

    with database.connect() as connection:
        count = connection.execute(
            """
            SELECT COUNT(*) AS total
            FROM metrics
            WHERE snapshot_id = ?
            """,
            (snapshot_id,),
        ).fetchone()["total"]

    assert count == 0


# --------------------------------------------------
# Historical metric retrieval tests
# --------------------------------------------------

def test_get_metrics_returns_chronological_records(
    repository,
    snapshot_id,
):
    now = datetime.now(timezone.utc)

    metrics = [
        Metric(
            name="cpu_usage",
            value=75.0,
            unit="%",
            timestamp=now + timedelta(minutes=2),
            source="cpu",
        ),
        Metric(
            name="cpu_usage",
            value=25.0,
            unit="%",
            timestamp=now,
            source="cpu",
        ),
    ]

    repository.save_metrics(snapshot_id, metrics)

    results = repository.get_metrics(
        metric_name="cpu_usage"
    )

    assert len(results) == 2
    assert results[0].value == 25.0
    assert results[1].value == 75.0


def test_get_metrics_filters_by_time_range(
    repository,
    snapshot_id,
):
    now = datetime.now(timezone.utc)

    metrics = [
        Metric(
            name="cpu_usage",
            value=20.0,
            unit="%",
            timestamp=now - timedelta(hours=2),
            source="cpu",
        ),
        Metric(
            name="cpu_usage",
            value=40.0,
            unit="%",
            timestamp=now,
            source="cpu",
        ),
        Metric(
            name="cpu_usage",
            value=60.0,
            unit="%",
            timestamp=now + timedelta(hours=2),
            source="cpu",
        ),
    ]

    repository.save_metrics(snapshot_id, metrics)

    results = repository.get_metrics(
        start_time=now - timedelta(minutes=30),
        end_time=now + timedelta(minutes=30),
    )

    assert len(results) == 1
    assert results[0].value == 40.0


def test_get_metrics_respects_limit(
    repository,
    snapshot_id,
):
    now = datetime.now(timezone.utc)

    metrics = [
        Metric(
            name="memory_usage",
            value=float(value),
            unit="MB",
            timestamp=now + timedelta(minutes=value),
            source="memory",
        )
        for value in range(5)
    ]

    repository.save_metrics(snapshot_id, metrics)

    results = repository.get_metrics(
        metric_name="memory_usage",
        limit=3,
    )

    assert len(results) == 3


def test_get_metrics_returns_empty_list(repository):
    results = repository.get_metrics(
        metric_name="nonexistent_metric"
    )

    assert results == []


def test_get_metrics_rejects_invalid_limit(repository):
    with pytest.raises(ValueError):
        repository.get_metrics(limit=0)
