from unittest.mock import patch

from app.collectors.cpu import CPUCollector


def test_cpu_collector_returns_metric():
    with patch(
        "app.collectors.cpu.psutil.cpu_percent",
        return_value=42.5,
    ):
        collector = CPUCollector()
        metrics = collector.collect()

    assert len(metrics) == 1

    metric = metrics[0]

    assert metric.name == "cpu_usage"
    assert metric.value == 42.5
    assert metric.unit == "percent"
    assert metric.source == "cpu"
    assert metric.timestamp.tzinfo is not None