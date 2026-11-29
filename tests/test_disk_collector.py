
from types import SimpleNamespace
from unittest.mock import patch

from app.collectors.disk import DiskCollector


def test_disk_collector_returns_metrics():
    mock_disk = SimpleNamespace(
        total=1024 * 1024 * 1024,
        used=512 * 1024 * 1024,
        free=512 * 1024 * 1024,
        percent=50.0,
    )

    with patch(
        "app.collectors.disk.psutil.disk_usage",
        return_value=mock_disk,
    ) as mock_usage:

        collector = DiskCollector()
        metrics = collector.collect()

    mock_usage.assert_called_once_with("/")

    assert len(metrics) == 4

    metrics_by_name = {
        metric.name: metric for metric in metrics
    }

    assert metrics_by_name["disk_usage"].value == 50.0
    assert metrics_by_name["disk_used"].value == 512.0
    assert metrics_by_name["disk_free"].value == 512.0
    assert metrics_by_name["disk_total"].value == 1024.0

    for metric in metrics:
        assert metric.source == "disk"
        assert metric.timestamp.tzinfo is not None


def test_disk_collector_supports_custom_mount_point():
    mock_disk = SimpleNamespace(
        total=1000,
        used=500,
        free=500,
        percent=50.0,
    )

    with patch(
        "app.collectors.disk.psutil.disk_usage",
        return_value=mock_disk,
    ) as mock_usage:

        collector = DiskCollector(mount_point="/tmp")
        collector.collect()

    mock_usage.assert_called_once_with("/tmp")


def test_disk_collector_handles_os_error():
    with patch(
        "app.collectors.disk.psutil.disk_usage",
        side_effect=OSError("Permission denied"),
    ):

        collector = DiskCollector(mount_point="/restricted")
        metrics = collector.collect()

    assert metrics == []
