from datetime import datetime, timedelta, timezone

import pytest

from app.models.incident import Incident
from app.storage.database import Database
from app.storage.incident_repository import IncidentRepository
from app.storage.rule_repository import RuleRepository
from app.models.monitoring_rule import MonitoringRule


@pytest.fixture
def repository_setup(tmp_path):
    database = Database(tmp_path / "incident_repository.db")
    database.initialize()

    rule_repository = RuleRepository(database)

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

    rule_repository.create_rule(
        MonitoringRule(
            rule_id="memory_high",
            name="High Memory",
            metric_name="memory_usage",
            operator=">",
            threshold=90.0,
            severity="critical",
            duration_seconds=30,
        )
    )

    repository = IncidentRepository(database)

    return database, repository


@pytest.fixture
def base_time():
    return datetime(2026, 11, 29, 10, 0, tzinfo=timezone.utc)


def make_incident(base_time, **overrides):
    attributes = {
        "incident_id": None,
        "rule_id": "cpu_high",
        "title": "High CPU Usage",
        "description": "CPU usage exceeded the configured threshold.",
        "severity": "warning",
        "status": "active",
        "triggered_value": 85.0,
        "latest_value": 85.0,
        "threshold_value": 80.0,
        "created_at": base_time,
        "updated_at": base_time,
        "resolved_at": None,
    }

    attributes.update(overrides)

    return Incident(**attributes)


def test_create_incident(repository_setup, base_time):
    _, repository = repository_setup

    incident = make_incident(base_time)

    incident_id = repository.create_incident(incident)

    assert incident_id > 0

    saved_incident = repository.get_incident(incident_id)

    assert saved_incident is not None
    assert saved_incident.incident_id == incident_id
    assert saved_incident.rule_id == "cpu_high"
    assert saved_incident.status == "active"
    assert saved_incident.triggered_value == 85.0
    assert saved_incident.latest_value == 85.0
    assert saved_incident.threshold_value == 80.0


def test_create_incident_rejects_assigned_id(
    repository_setup,
    base_time,
):
    _, repository = repository_setup

    incident = make_incident(
        base_time,
        incident_id=10,
    )

    with pytest.raises(
        ValueError,
        match="New incidents must not have an assigned incident ID",
    ):
        repository.create_incident(incident)


def test_create_incident_rejects_resolved_incident(
    repository_setup,
    base_time,
):
    _, repository = repository_setup

    incident = make_incident(
        base_time,
        status="resolved",
        resolved_at=base_time,
    )

    with pytest.raises(
        ValueError,
        match="New incidents must have active status",
    ):
        repository.create_incident(incident)


def test_get_incident_returns_none_for_missing_id(
    repository_setup,
):
    _, repository = repository_setup

    assert repository.get_incident(999) is None


def test_get_active_incident_for_rule(
    repository_setup,
    base_time,
):
    _, repository = repository_setup

    incident_id = repository.create_incident(
        make_incident(base_time)
    )

    incident = repository.get_active_incident_for_rule(
        "cpu_high"
    )

    assert incident is not None
    assert incident.incident_id == incident_id
    assert incident.status == "active"


def test_get_active_incident_returns_none(
    repository_setup,
):
    _, repository = repository_setup

    incident = repository.get_active_incident_for_rule(
        "cpu_high"
    )

    assert incident is None


def test_get_incidents_returns_saved_incidents(
    repository_setup,
    base_time,
):
    _, repository = repository_setup

    first_id = repository.create_incident(
        make_incident(base_time)
    )

    second_id = repository.create_incident(
        make_incident(
            base_time + timedelta(seconds=10),
            rule_id="memory_high",
            title="High Memory Usage",
            severity="critical",
            threshold_value=90.0,
            triggered_value=95.0,
            latest_value=95.0,
        )
    )

    incidents = repository.get_incidents()

    assert len(incidents) == 2
    assert {incident.incident_id for incident in incidents} == {
        first_id,
        second_id,
    }


def test_get_incidents_filters_by_rule(
    repository_setup,
    base_time,
):
    _, repository = repository_setup

    repository.create_incident(
        make_incident(base_time)
    )

    repository.create_incident(
        make_incident(
            base_time + timedelta(seconds=10),
            rule_id="memory_high",
            severity="critical",
            title="High Memory Usage",
            threshold_value=90.0,
            triggered_value=95.0,
            latest_value=95.0,
        )
    )

    incidents = repository.get_incidents(
        rule_id="cpu_high"
    )

    assert len(incidents) == 1
    assert incidents[0].rule_id == "cpu_high"


def test_get_incidents_filters_by_severity(
    repository_setup,
    base_time,
):
    _, repository = repository_setup

    repository.create_incident(
        make_incident(base_time)
    )

    repository.create_incident(
        make_incident(
            base_time + timedelta(seconds=10),
            rule_id="memory_high",
            severity="critical",
            title="High Memory Usage",
            threshold_value=90.0,
            triggered_value=95.0,
            latest_value=95.0,
        )
    )

    incidents = repository.get_incidents(
        severity="critical"
    )

    assert len(incidents) == 1
    assert incidents[0].severity == "critical"


def test_get_incidents_filters_by_status(
    repository_setup,
    base_time,
):
    _, repository = repository_setup

    incident_id = repository.create_incident(
        make_incident(base_time)
    )

    repository.resolve_incident(
        incident_id,
        base_time + timedelta(seconds=60),
    )

    active_incidents = repository.get_incidents(
        status="active"
    )

    resolved_incidents = repository.get_incidents(
        status="resolved"
    )

    assert active_incidents == []
    assert len(resolved_incidents) == 1
    assert resolved_incidents[0].incident_id == incident_id


def test_get_incidents_filters_by_time_range(
    repository_setup,
    base_time,
):
    _, repository = repository_setup

    repository.create_incident(
        make_incident(base_time)
    )

    first_incident = repository.get_active_incident_for_rule("cpu_high")

    repository.resolve_incident(
        first_incident.incident_id,
        base_time + timedelta(minutes=1),
    )

    repository.create_incident(
        make_incident(
            base_time + timedelta(minutes=10)
        )
    )

    incidents = repository.get_incidents(
        start_time=base_time + timedelta(minutes=5),
        end_time=base_time + timedelta(minutes=15),
    )

    assert len(incidents) == 1
    assert incidents[0].created_at == (
        base_time + timedelta(minutes=10)
    )


def test_get_incidents_respects_limit(
    repository_setup,
    base_time,
):
    _, repository = repository_setup

    for i in range(3):
        incident_time = base_time + timedelta(seconds=i)

        repository.create_incident(
            make_incident(incident_time)
        )

        incident = repository.get_active_incident_for_rule(
            "cpu_high"
        )

        repository.resolve_incident(
            incident.incident_id,
            incident_time,
        )


def test_get_incidents_rejects_invalid_limit(
    repository_setup,
):
    _, repository = repository_setup

    with pytest.raises(ValueError, match="Limit must be positive"):
        repository.get_incidents(limit=0)


def test_get_incidents_rejects_invalid_time_range(
    repository_setup,
    base_time,
):
    _, repository = repository_setup

    with pytest.raises(
        ValueError,
        match="Start time cannot be later than end time",
    ):
        repository.get_incidents(
            start_time=base_time + timedelta(minutes=5),
            end_time=base_time,
        )


def test_update_incident(
    repository_setup,
    base_time,
):
    _, repository = repository_setup

    incident_id = repository.create_incident(
        make_incident(base_time)
    )

    updated_time = base_time + timedelta(seconds=30)

    updated_incident = make_incident(
        base_time,
        incident_id=incident_id,
        latest_value=95.0,
        description="CPU usage remains elevated.",
        updated_at=updated_time,
    )

    assert repository.update_incident(
        updated_incident
    ) is True

    saved_incident = repository.get_incident(
        incident_id
    )

    assert saved_incident.latest_value == 95.0
    assert saved_incident.description == (
        "CPU usage remains elevated."
    )
    assert saved_incident.updated_at == updated_time
    assert saved_incident.triggered_value == 85.0
    assert saved_incident.status == "active"


def test_update_incident_returns_false_for_missing_id(
    repository_setup,
    base_time,
):
    _, repository = repository_setup

    incident = make_incident(
        base_time,
        incident_id=999,
        updated_at=base_time + timedelta(seconds=1),
    )

    assert repository.update_incident(incident) is False


def test_update_incident_rejects_missing_id(
    repository_setup,
    base_time,
):
    _, repository = repository_setup

    incident = make_incident(
        base_time,
        incident_id=None,
    )

    with pytest.raises(
        ValueError,
        match="Incident ID is required for updating",
    ):
        repository.update_incident(incident)


def test_update_incident_rejects_resolved_object(
    repository_setup,
    base_time,
):
    _, repository = repository_setup

    incident = make_incident(
        base_time,
        incident_id=1,
        status="resolved",
        resolved_at=base_time,
    )

    with pytest.raises(
        ValueError,
        match="Only active incidents can be updated",
    ):
        repository.update_incident(incident)


def test_resolve_incident(
    repository_setup,
    base_time,
):
    _, repository = repository_setup

    incident_id = repository.create_incident(
        make_incident(base_time)
    )

    resolution_time = base_time + timedelta(seconds=60)

    assert repository.resolve_incident(
        incident_id,
        resolution_time,
    ) is True

    incident = repository.get_incident(
        incident_id
    )

    assert incident is not None
    assert incident.status == "resolved"
    assert incident.resolved_at == resolution_time
    assert incident.updated_at == resolution_time


def test_resolve_incident_returns_false_when_already_resolved(
    repository_setup,
    base_time,
):
    _, repository = repository_setup

    incident_id = repository.create_incident(
        make_incident(base_time)
    )

    resolution_time = base_time + timedelta(seconds=60)

    repository.resolve_incident(
        incident_id,
        resolution_time,
    )

    assert repository.resolve_incident(
        incident_id,
        resolution_time + timedelta(seconds=10),
    ) is False


def test_resolve_incident_returns_false_for_missing_id(
    repository_setup,
    base_time,
):
    _, repository = repository_setup

    assert repository.resolve_incident(
        999,
        base_time,
    ) is False


def test_resolve_incident_rejects_time_before_creation(
    repository_setup,
    base_time,
):
    _, repository = repository_setup

    incident_id = repository.create_incident(
        make_incident(base_time)
    )

    with pytest.raises(
        ValueError,
        match="Resolution timestamp cannot precede creation",
    ):
        repository.resolve_incident(
            incident_id,
            base_time - timedelta(seconds=1),
        )


def test_create_incident_supports_caller_transaction(
    repository_setup,
    base_time,
):
    database, repository = repository_setup

    with database.connect() as connection:
        incident_id = repository.create_incident(
            make_incident(base_time),
            connection=connection,
        )

        assert repository.get_active_incident_for_rule(
            "cpu_high",
            connection=connection,
        ) is not None

    assert repository.get_incident(incident_id) is not None


def test_create_incident_rolls_back_with_caller_transaction(
    repository_setup,
    base_time,
):
    database, repository = repository_setup

    incident_id = None

    with pytest.raises(RuntimeError):
        with database.connect() as connection:
            incident_id = repository.create_incident(
                make_incident(base_time),
                connection=connection,
            )

            raise RuntimeError("Simulated transaction failure")

    assert repository.get_incident(incident_id) is None


def test_update_incident_supports_caller_transaction(
    repository_setup,
    base_time,
):
    database, repository = repository_setup

    incident_id = repository.create_incident(
        make_incident(base_time)
    )

    updated_incident = make_incident(
        base_time,
        incident_id=incident_id,
        latest_value=95.0,
        updated_at=base_time + timedelta(seconds=30),
    )

    with database.connect() as connection:
        assert repository.update_incident(
            updated_incident,
            connection=connection,
        ) is True

    saved_incident = repository.get_incident(
        incident_id
    )

    assert saved_incident.latest_value == 95.0


def test_resolve_incident_supports_caller_transaction(
    repository_setup,
    base_time,
):
    database, repository = repository_setup

    incident_id = repository.create_incident(
        make_incident(base_time)
    )

    resolution_time = base_time + timedelta(seconds=60)

    with database.connect() as connection:
        assert repository.resolve_incident(
            incident_id,
            resolution_time,
            connection=connection,
        ) is True

    incident = repository.get_incident(
        incident_id
    )

    assert incident.status == "resolved"