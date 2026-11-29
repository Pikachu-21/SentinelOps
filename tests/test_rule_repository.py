
import sqlite3

import pytest

from app.models.monitoring_rule import MonitoringRule
from app.storage.database import Database
from app.storage.rule_repository import RuleRepository


@pytest.fixture
def database(tmp_path):
    db = Database(tmp_path / "sentinelops.db")
    db.initialize()
    return db


@pytest.fixture
def repository(database):
    return RuleRepository(database)


def create_rule(
    rule_id="cpu_high",
    name="High CPU Usage",
    metric_name="cpu_usage",
    operator=">",
    threshold=80.0,
    severity="warning",
    duration_seconds=0,
    enabled=True,
):
    return MonitoringRule(
        rule_id=rule_id,
        name=name,
        metric_name=metric_name,
        operator=operator,
        threshold=threshold,
        severity=severity,
        duration_seconds=duration_seconds,
        enabled=enabled,
    )


# --------------------------------------------------
# Rule creation tests
# --------------------------------------------------

def test_create_rule_persists_rule(repository, database):
    rule = create_rule()

    result = repository.create_rule(rule)

    assert result == rule

    with database.connect() as connection:
        row = connection.execute(
            """
            SELECT *
            FROM monitoring_rules
            WHERE rule_id = ?
            """,
            (rule.rule_id,),
        ).fetchone()

    assert row is not None
    assert row["name"] == rule.name
    assert row["metric_name"] == rule.metric_name
    assert row["operator"] == rule.operator
    assert row["threshold"] == rule.threshold
    assert row["severity"] == rule.severity
    assert row["duration_seconds"] == rule.duration_seconds
    assert row["enabled"] == 1
    assert row["created_at"]


def test_create_rule_preserves_disabled_state(repository, database):
    rule = create_rule(enabled=False)

    repository.create_rule(rule)

    with database.connect() as connection:
        row = connection.execute(
            """
            SELECT enabled
            FROM monitoring_rules
            WHERE rule_id = ?
            """,
            (rule.rule_id,),
        ).fetchone()

    assert row["enabled"] == 0


def test_create_rule_rejects_duplicate_id(repository):
    rule = create_rule()

    repository.create_rule(rule)

    with pytest.raises(sqlite3.IntegrityError):
        repository.create_rule(rule)


def test_create_rule_supports_caller_transaction(
    repository,
    database,
):
    rule = create_rule()

    with database.connect() as connection:
        repository.create_rule(rule, connection=connection)

        row = connection.execute(
            """
            SELECT rule_id
            FROM monitoring_rules
            WHERE rule_id = ?
            """,
            (rule.rule_id,),
        ).fetchone()

        assert row["rule_id"] == rule.rule_id


def test_create_rule_rolls_back_with_caller_transaction(
    repository,
    database,
):
    rule = create_rule()

    with pytest.raises(RuntimeError):
        with database.connect() as connection:
            repository.create_rule(rule, connection=connection)

            raise RuntimeError("Simulated transaction failure")

    assert repository.get_rule(rule.rule_id) is None


# --------------------------------------------------
# Rule retrieval tests
# --------------------------------------------------

def test_get_rule_returns_monitoring_rule(repository):
    rule = create_rule(
        duration_seconds=30,
        severity="critical",
    )

    repository.create_rule(rule)

    result = repository.get_rule(rule.rule_id)

    assert result == rule
    assert isinstance(result, MonitoringRule)


def test_get_rule_returns_none_for_missing_rule(repository):
    result = repository.get_rule("nonexistent")

    assert result is None


def test_get_rules_returns_all_rules(repository):
    rules = [
        create_rule(rule_id="cpu_high"),
        create_rule(
            rule_id="memory_high",
            name="High Memory Usage",
            metric_name="memory_usage",
            threshold=90.0,
        ),
    ]

    for rule in rules:
        repository.create_rule(rule)

    results = repository.get_rules()

    assert len(results) == 2
    assert {rule.rule_id for rule in results} == {
        "cpu_high",
        "memory_high",
    }


def test_get_rules_filters_enabled_rules(repository):
    repository.create_rule(
        create_rule(rule_id="cpu_high", enabled=True)
    )

    repository.create_rule(
        create_rule(
            rule_id="memory_high",
            name="High Memory Usage",
            metric_name="memory_usage",
            enabled=False,
        )
    )

    results = repository.get_rules(enabled_only=True)

    assert len(results) == 1
    assert results[0].rule_id == "cpu_high"


def test_get_rules_returns_empty_list(repository):
    assert repository.get_rules() == []


# --------------------------------------------------
# Rule update tests
# --------------------------------------------------

def test_update_rule_changes_configuration(repository):
    original = create_rule()

    repository.create_rule(original)

    updated = create_rule(
        threshold=95.0,
        severity="critical",
        duration_seconds=60,
    )

    result = repository.update_rule(updated)

    assert result is True

    stored = repository.get_rule(original.rule_id)

    assert stored.threshold == 95.0
    assert stored.severity == "critical"
    assert stored.duration_seconds == 60


def test_update_rule_returns_false_for_missing_rule(repository):
    result = repository.update_rule(
        create_rule(rule_id="missing")
    )

    assert result is False


# --------------------------------------------------
# Rule enable/disable tests
# --------------------------------------------------

def test_disable_rule(repository):
    rule = create_rule(enabled=True)

    repository.create_rule(rule)

    result = repository.set_rule_enabled(
        rule.rule_id,
        False,
    )

    assert result is True
    assert repository.get_rule(rule.rule_id).enabled is False


def test_enable_rule(repository):
    rule = create_rule(enabled=False)

    repository.create_rule(rule)

    result = repository.set_rule_enabled(
        rule.rule_id,
        True,
    )

    assert result is True
    assert repository.get_rule(rule.rule_id).enabled is True


def test_set_rule_enabled_returns_false_for_missing_rule(
    repository,
):
    result = repository.set_rule_enabled(
        "missing",
        False,
    )

    assert result is False


def test_set_rule_enabled_rejects_non_boolean_value(repository):
    with pytest.raises(ValueError):
        repository.set_rule_enabled("cpu_high", 1)


def test_set_rule_enabled_supports_caller_transaction(
    repository,
    database,
):
    rule = create_rule()
    repository.create_rule(rule)

    with database.connect() as connection:
        result = repository.set_rule_enabled(
            rule.rule_id,
            False,
            connection=connection,
        )

        assert result is True

    assert repository.get_rule(rule.rule_id).enabled is False
