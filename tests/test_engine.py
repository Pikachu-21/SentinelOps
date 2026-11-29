
from unittest.mock import patch

from app.core.engine import MonitoringEngine
from app.models.metric import Metric
from app.models.process import ProcessInfo


def test_engine_collects_metrics_and_processes():
    mock_metrics = [
        Metric.create(
            name="cpu_usage",
            value=20.0,
            unit="percent",
            source="cpu",
        )
    ]

    mock_processes = [
        ProcessInfo(
            pid=1234,
            name="python",
            cpu_percent=5.0,
            memory_mb=50.0,
        )
    ]

    with (
        patch(
            "app.core.engine.CPUCollector.collect",
            return_value=mock_metrics,
        ),
        patch(
            "app.core.engine.MemoryCollector.collect",
            return_value=[],
        ),
        patch(
            "app.core.engine.DiskCollector.collect",
            return_value=[],
        ),
        patch(
            "app.core.engine.ProcessCollector.collect",
            return_value=mock_processes,
        ),
    ):

        engine = MonitoringEngine()
        snapshot = engine.collect_snapshot()

    assert len(snapshot.metrics) == 1
    assert snapshot.metrics[0].name == "cpu_usage"

    assert len(snapshot.processes) == 1
    assert snapshot.processes[0].pid == 1234

    assert snapshot.timestamp.tzinfo is not None


def test_engine_continues_when_metric_collector_fails():
    mock_metrics = [
        Metric.create(
            name="memory_usage",
            value=60.0,
            unit="percent",
            source="memory",
        )
    ]

    with (
        patch(
            "app.core.engine.CPUCollector.collect",
            side_effect=RuntimeError("CPU collection failure"),
        ),
        patch(
            "app.core.engine.MemoryCollector.collect",
            return_value=mock_metrics,
        ),
        patch(
            "app.core.engine.DiskCollector.collect",
            return_value=[],
        ),
        patch(
            "app.core.engine.ProcessCollector.collect",
            return_value=[],
        ),
    ):

        engine = MonitoringEngine()
        snapshot = engine.collect_snapshot()

    assert len(snapshot.metrics) == 1
    assert snapshot.metrics[0].name == "memory_usage"
    assert snapshot.processes == []


def test_engine_continues_when_process_collector_fails():
    mock_metrics = [
        Metric.create(
            name="cpu_usage",
            value=30.0,
            unit="percent",
            source="cpu",
        )
    ]

    with (
        patch(
            "app.core.engine.CPUCollector.collect",
            return_value=mock_metrics,
        ),
        patch(
            "app.core.engine.MemoryCollector.collect",
            return_value=[],
        ),
        patch(
            "app.core.engine.DiskCollector.collect",
            return_value=[],
        ),
        patch(
            "app.core.engine.ProcessCollector.collect",
            side_effect=RuntimeError("Process collection failure"),
        ),
    ):

        engine = MonitoringEngine()
        snapshot = engine.collect_snapshot()

    assert len(snapshot.metrics) == 1
    assert snapshot.metrics[0].name == "cpu_usage"
    assert snapshot.processes == []
