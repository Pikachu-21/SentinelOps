import pytest
from datetime import datetime, timedelta, timezone

from app.storage.database import Database
from app.storage.snapshot_repository import SnapshotRepository


@pytest.fixture
def repository(tmp_path):
    database = Database(tmp_path / "sentinelops.db")
    database.initialize()

    return SnapshotRepository(database)


def test_save_snapshot_returns_generated_id(repository):
    timestamp = datetime.now(timezone.utc)

    snapshot_id = repository.save_snapshot(timestamp)

    assert isinstance(snapshot_id, int)
    assert snapshot_id > 0


def test_get_snapshots_returns_saved_records(repository):
    timestamp = datetime.now(timezone.utc)

    repository.save_snapshot(timestamp)
    snapshots = repository.get_snapshots()

    assert len(snapshots) == 1
    assert snapshots[0].timestamp == timestamp
    assert snapshots[0].snapshot_id == 1


def test_get_snapshots_orders_newest_first(repository):
    older = datetime(2026, 11, 27, tzinfo=timezone.utc)
    newer = datetime(2026, 11, 29, tzinfo=timezone.utc)

    repository.save_snapshot(older)
    repository.save_snapshot(newer)

    snapshots = repository.get_snapshots()

    assert snapshots[0].timestamp == newer
    assert snapshots[1].timestamp == older


def test_get_snapshots_filters_by_time_range(repository):
    first = datetime(2026, 11, 27, tzinfo=timezone.utc)
    second = datetime(2026, 11, 28, tzinfo=timezone.utc)
    third = datetime(2026, 11, 29, tzinfo=timezone.utc)

    repository.save_snapshot(first)
    repository.save_snapshot(second)
    repository.save_snapshot(third)

    snapshots = repository.get_snapshots(
        start_time=second,
        end_time=third,
    )

    assert len(snapshots) == 2
    assert snapshots[0].timestamp == third
    assert snapshots[1].timestamp == second


def test_get_snapshots_respects_limit(repository):
    for day in range(27, 30):
        repository.save_snapshot(
            datetime(2026, 11, day, tzinfo=timezone.utc)
        )

    snapshots = repository.get_snapshots(limit=2)

    assert len(snapshots) == 2
    assert snapshots[0].timestamp.day == 29
    assert snapshots[1].timestamp.day == 28


def test_get_snapshots_returns_empty_list(repository):
    assert repository.get_snapshots() == []


def test_get_snapshots_rejects_invalid_limit(repository):
    with pytest.raises(ValueError, match="Limit must be greater than zero"):
        repository.get_snapshots(limit=0)