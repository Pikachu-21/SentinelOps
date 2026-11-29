from datetime import timezone

from app.models.metric import Metric


def test_metric_creation():
    metric = Metric.create(
        name="cpu_usage",
        value=25,
        unit="percent",
        source="cpu",
    )

    assert metric.name == "cpu_usage"
    assert metric.value == 25.0
    assert metric.unit == "percent"
    assert metric.source == "cpu"
    assert metric.timestamp.tzinfo is not None

    assert metric.timestamp.utcoffset() == timezone.utc.utcoffset(
        metric.timestamp
    )