
from datetime import datetime, timezone

import pytest
import sqlite3

from app.models.rule_state import RuleState
from app.storage.database import Database
from app.storage.rule_repository import RuleRepository
from app.storage.rule_state_repository import RuleStateRepository
from app.models.monitoring_rule import MonitoringRule


@pytest.fixture
def database(tmp_path):
    db = Database(tmp_path / "test.db")
    db.initialize()

    # Rule states reference monitoring rules through a foreign key.
    RuleRepository(db).create_rule(
        MonitoringRule(
            rule_id="cpu_high",
            name="High CPU Usage",
            metric_name="cpu_usage",
            operator=">",
            threshold=80.0,
            severity="warning",
            duration_seconds=120,
        )
    )

    return db


@pytest.fixture
def repository(database):
    return RuleStateRepository(database)


def test_get_state_returns_none_when_state_does_not_exist(repository):
    assert repository.get_state("cpu_high") is None


def test_save_and_retrieve_state(repository):
    pending_since = datetime(2026, 11, 29, 10, 0, tzinfo=timezone.utc)
    last_evaluated_at = datetime(2026, 11, 29, 10, 1, tzinfo=timezone.utc)

    state = RuleState(
        rule_id="cpu_high",
        pending_since=pending_since,
        last_evaluated_at=last_evaluated_at,
        consecutive_count=2,
    )

    repository.save_state(state)

    retrieved = repository.get_state("cpu_high")

    assert retrieved == state


def test_save_state_updates_existing_state(repository):
    first_state = RuleState(
        rule_id="cpu_high",
        pending_since=datetime(2026, 11, 29, 10, 0, tzinfo=timezone.utc),
        last_evaluated_at=datetime(2026, 11, 29, 10, 1, tzinfo=timezone.utc),
        consecutive_count=2,
    )

    updated_state = RuleState(
        rule_id="cpu_high",
        pending_since=first_state.pending_since,
        last_evaluated_at=datetime(2026, 11, 29, 10, 2, tzinfo=timezone.utc),
        consecutive_count=3,
    )

    repository.save_state(first_state)
    repository.save_state(updated_state)

    assert repository.get_state("cpu_high") == updated_state


def test_reset_pending_state(repository):
    repository.save_state(
        RuleState(
            rule_id="cpu_high",
            pending_since=datetime(2026, 11, 29, 10, 0, tzinfo=timezone.utc),
            last_evaluated_at=datetime(2026, 11, 29, 10, 1, tzinfo=timezone.utc),
            consecutive_count=2,
        )
    )

    healthy_time = datetime(2026, 11, 29, 10, 2, tzinfo=timezone.utc)

    reset_state = repository.reset_pending_state(
        "cpu_high",
        healthy_time,
    )

    assert reset_state.pending_since is None
    assert reset_state.last_evaluated_at == healthy_time
    assert reset_state.consecutive_count == 0
    assert repository.get_state("cpu_high") == reset_state


def test_save_state_supports_caller_owned_transaction(database, repository):
    state = RuleState(
        rule_id="cpu_high",
        pending_since=datetime(2026, 11, 29, 10, 0, tzinfo=timezone.utc),
        last_evaluated_at=datetime(2026, 11, 29, 10, 1, tzinfo=timezone.utc),
        consecutive_count=2,
    )

    with database.connect() as connection:
        repository.save_state(state, connection=connection)

    assert repository.get_state("cpu_high") == state


def test_save_state_rolls_back_with_caller_transaction(database, repository):
    state = RuleState(
        rule_id="cpu_high",
        pending_since=datetime(2026, 11, 29, 10, 0, tzinfo=timezone.utc),
        last_evaluated_at=datetime(2026, 11, 29, 10, 1, tzinfo=timezone.utc),
        consecutive_count=2,
    )

    with pytest.raises(RuntimeError):
        with database.connect() as connection:
            repository.save_state(state, connection=connection)
            raise RuntimeError("Simulated failure")

    assert repository.get_state("cpu_high") is None


def test_state_requires_existing_rule(repository):
    state = RuleState(
        rule_id="unknown_rule",
        pending_since=None,
        last_evaluated_at=None,
        consecutive_count=0,
    )

    with pytest.raises(sqlite3.IntegrityError):
        repository.save_state(state)


def test_rule_state_rejects_negative_consecutive_count():
    with pytest.raises(ValueError, match="Consecutive count"):
        RuleState(
            rule_id="cpu_high",
            consecutive_count=-1,
        )
