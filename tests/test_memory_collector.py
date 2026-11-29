from types import SimpleNamespace
from unittest.mock import patch

from app.collectors.memory import MemoryCollector


def test_memory_collector_returns_metrics():
    mock_memory = SimpleNamespace(
        percent=65.0,
        used=512 * 1024 * 1024,
        available=256 * 1024 * 1024,
    )

    with patch(
        "app.collectors.memory.psutil.virtual_memory",
        return_value=mock_memory,
    ):
        collector = MemoryCollector()
        metrics = collector.collect()

    assert len(metrics) == 3

    metrics_by_name = {
        metric.name: metric for metric in metrics
    }

    assert metrics_by_name["memory_usage"].value == 65.0
    assert metrics_by_name["memory_used"].value == 512.0
    assert metrics_by_name["memory_available"].value == 256.0

    for metric in metrics:
        assert metric.source == "memory"
        assert metric.timestamp.tzinfo is not None