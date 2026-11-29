
import pytest

from app.core.rule_evaluator import RuleEvaluator

import pytest
from datetime import datetime, timedelta, timezone

from app.core.rule_evaluator import RuleEvaluator
from app.models.metric import Metric
from app.models.monitoring_rule import MonitoringRule
from app.storage.database import Database
from app.storage.rule_repository import RuleRepository
from app.storage.rule_state_repository import RuleStateRepository


@pytest.mark.parametrize(
    "observed, operator, threshold, expected",
    [
        (85.0, ">", 80.0, True),
        (80.0, ">", 80.0, False),
        (75.0, ">", 80.0, False),

        (80.0, ">=", 80.0, True),
        (85.0, ">=", 80.0, True),
        (75.0, ">=", 80.0, False),

        (15.0, "<", 20.0, True),
        (20.0, "<", 20.0, False),
        (25.0, "<", 20.0, False),

        (20.0, "<=", 20.0, True),
        (15.0, "<=", 20.0, True),
        (25.0, "<=", 20.0, False),

        (80.0, "==", 80.0, True),
        (80.01, "==", 80.0, False),
        (79.99, "==", 80.0, False),
    ],
)
def test_compare_supported_operators(
    observed,
    operator,
    threshold,
    expected,
):
    result = RuleEvaluator.compare(
        observed,
        operator,
        threshold,
    )

    assert result is expected


def test_compare_rejects_unsupported_operator():
    with pytest.raises(ValueError, match="Unsupported operator"):
        RuleEvaluator.compare(85.0, "!=", 80.0)


@pytest.fixture
def evaluator_setup(tmp_path):
    database = Database(tmp_path / "evaluator.db")
    database.initialize()

    rule_repository = RuleRepository(database)
    state_repository = RuleStateRepository(database)

    rule_repository.create_rule(
        MonitoringRule(
            rule_id="cpu_high",
            name="High CPU",
            metric_name="cpu_usage",
            operator=">",
            threshold=80.0,
            severity="warning",
            duration_seconds=60,
        )
    )

    evaluator = RuleEvaluator(
        rule_repository,
        state_repository,
    )

    return database, rule_repository, state_repository, evaluator


@pytest.fixture
def base_time():
    return datetime(2026, 11, 29, 10, 0, tzinfo=timezone.utc)


def make_metric(value, timestamp, name="cpu_usage"):
    return Metric(
        name=name,
        value=value,
        unit="percent",
        timestamp=timestamp,
        source="test",
    )


def test_first_violation_starts_pending_state(
    evaluator_setup, base_time
):
    _, _, state_repository, evaluator = evaluator_setup

    results = evaluator.evaluate([
        make_metric(85.0, base_time)
    ])

    state = state_repository.get_state("cpu_high")

    assert len(results) == 1
    assert results[0].condition_met is True
    assert results[0].duration_satisfied is False
    assert results[0].pending_since == base_time

    assert state.pending_since == base_time
    assert state.last_evaluated_at == base_time
    assert state.consecutive_count == 1


def test_consecutive_violations_increment_count(
    evaluator_setup, base_time
):
    _, _, state_repository, evaluator = evaluator_setup

    evaluator.evaluate([make_metric(85.0, base_time)])

    second_time = base_time + timedelta(seconds=10)

    evaluator.evaluate([
        make_metric(88.0, second_time)
    ])

    state = state_repository.get_state("cpu_high")

    assert state.pending_since == base_time
    assert state.last_evaluated_at == second_time
    assert state.consecutive_count == 2


def test_healthy_observation_resets_pending_state(
    evaluator_setup, base_time
):
    _, _, state_repository, evaluator = evaluator_setup

    evaluator.evaluate([make_metric(85.0, base_time)])

    healthy_time = base_time + timedelta(seconds=10)

    results = evaluator.evaluate([
        make_metric(65.0, healthy_time)
    ])

    state = state_repository.get_state("cpu_high")

    assert results[0].condition_met is False
    assert results[0].pending_since is None

    assert state.pending_since is None
    assert state.last_evaluated_at == healthy_time
    assert state.consecutive_count == 0


def test_new_violation_after_reset_starts_new_sequence(
    evaluator_setup, base_time
):
    _, _, state_repository, evaluator = evaluator_setup

    evaluator.evaluate([make_metric(85.0, base_time)])

    healthy_time = base_time + timedelta(seconds=10)
    evaluator.evaluate([make_metric(65.0, healthy_time)])

    new_violation_time = base_time + timedelta(seconds=20)
    evaluator.evaluate([
        make_metric(90.0, new_violation_time)
    ])

    state = state_repository.get_state("cpu_high")

    assert state.pending_since == new_violation_time
    assert state.consecutive_count == 1


def test_missing_metric_preserves_existing_state(
    evaluator_setup, base_time
):
    _, _, state_repository, evaluator = evaluator_setup

    evaluator.evaluate([make_metric(85.0, base_time)])

    previous_state = state_repository.get_state("cpu_high")

    results = evaluator.evaluate([
        make_metric(50.0, base_time + timedelta(seconds=10),
                    name="memory_usage")
    ])

    current_state = state_repository.get_state("cpu_high")

    assert results == []
    assert current_state == previous_state


def test_disabled_rule_is_not_evaluated(
    evaluator_setup, base_time
):
    _, rule_repository, state_repository, evaluator = evaluator_setup

    rule_repository.set_rule_enabled("cpu_high", False)

    results = evaluator.evaluate([
        make_metric(95.0, base_time)
    ])

    assert results == []
    assert state_repository.get_state("cpu_high") is None


def test_zero_duration_rule_triggers_immediately(
    evaluator_setup, base_time
):
    _, rule_repository, _, evaluator = evaluator_setup

    rule_repository.update_rule(
        MonitoringRule(
            rule_id="cpu_high",
            name="High CPU",
            metric_name="cpu_usage",
            operator=">",
            threshold=80.0,
            severity="warning",
            duration_seconds=0,
        )
    )

    results = evaluator.evaluate([
        make_metric(85.0, base_time)
    ])

    assert results[0].condition_met is True
    assert results[0].duration_satisfied is True


def test_rejects_duplicate_metrics(
    evaluator_setup, base_time
):
    _, _, _, evaluator = evaluator_setup

    with pytest.raises(ValueError, match="Duplicate metric"):
        evaluator.evaluate([
            make_metric(85.0, base_time),
            make_metric(90.0, base_time),
        ])


def test_rejects_naive_metric_timestamp(evaluator_setup):
    _, _, _, evaluator = evaluator_setup

    naive_time = datetime(2026, 11, 29, 10, 0)

    with pytest.raises(ValueError, match="timezone-aware"):
        evaluator.evaluate([
            make_metric(85.0, naive_time)
        ])


def test_rejects_out_of_order_observation(
    evaluator_setup, base_time
):
    _, _, state_repository, evaluator = evaluator_setup

    evaluator.evaluate([make_metric(85.0, base_time)])

    earlier_time = base_time - timedelta(seconds=1)

    with pytest.raises(ValueError, match="Out-of-order"):
        evaluator.evaluate([
            make_metric(90.0, earlier_time)
        ])

    state = state_repository.get_state("cpu_high")

    assert state.last_evaluated_at == base_time
    assert state.consecutive_count == 1

def test_duration_not_yet_satisfied(
    evaluator_setup, base_time
):
    _, _, state_repository, evaluator = evaluator_setup

    first = make_metric(85.0, base_time)
    second = make_metric(
        90.0,
        base_time + timedelta(seconds=30),
    )

    evaluator.evaluate([first])
    results = evaluator.evaluate([second])

    assert len(results) == 1
    assert results[0].condition_met is True
    assert results[0].duration_satisfied is False
    assert results[0].pending_since == base_time

def test_duration_satisfied_at_exact_boundary(
    evaluator_setup, base_time
):
    _, _, state_repository, evaluator = evaluator_setup

    first = make_metric(85.0, base_time)
    second = make_metric(
        90.0,
        base_time + timedelta(seconds=60),
    )

    evaluator.evaluate([first])
    results = evaluator.evaluate([second])

    assert len(results) == 1
    assert results[0].condition_met is True
    assert results[0].duration_satisfied is True
    assert results[0].pending_since == base_time

def test_duration_satisfied_after_threshold(
    evaluator_setup, base_time
):
    _, _, state_repository, evaluator = evaluator_setup

    first = make_metric(85.0, base_time)
    second = make_metric(
        90.0,
        base_time + timedelta(seconds=90),
    )

    evaluator.evaluate([first])
    results = evaluator.evaluate([second])

    assert len(results) == 1
    assert results[0].condition_met is True
    assert results[0].duration_satisfied is True
    assert results[0].pending_since == base_time

def test_duration_restarts_after_healthy_observation(
    evaluator_setup, base_time
):
    _, _, state_repository, evaluator = evaluator_setup

    evaluator.evaluate([
        make_metric(85.0, base_time)
    ])

    evaluator.evaluate([
        make_metric(
            75.0,
            base_time + timedelta(seconds=30),
        )
    ])

    results = evaluator.evaluate([
        make_metric(
            90.0,
            base_time + timedelta(seconds=90),
        )
    ])

    assert len(results) == 1
    assert results[0].condition_met is True
    assert results[0].duration_satisfied is False

    assert results[0].pending_since == (
        base_time + timedelta(seconds=90)
    )