
from types import SimpleNamespace
from unittest.mock import patch

import psutil

from app.collectors.process import ProcessCollector
from app.models.process import ProcessInfo


def test_process_collector_returns_process_info():
    mock_process = SimpleNamespace(
        info={
            "pid": 1234,
            "name": "python",
            "memory_info": SimpleNamespace(
                rss=100 * 1024 * 1024
            ),
        },
        cpu_percent=lambda interval=None: 12.5,
    )

    with patch(
        "app.collectors.process.psutil.process_iter",
        return_value=[mock_process],
    ):

        collector = ProcessCollector()
        processes = collector.collect()

    assert len(processes) == 1

    process = processes[0]

    assert isinstance(process, ProcessInfo)
    assert process.pid == 1234
    assert process.name == "python"
    assert process.cpu_percent == 12.5
    assert process.memory_mb == 100.0


def test_process_collector_skips_process_with_missing_attributes():
    mock_process = SimpleNamespace(
        info={
            "pid": 5678,
            "name": None,
            "memory_info": None,
        },
        cpu_percent=lambda interval=None: 0.0,
    )

    with patch(
        "app.collectors.process.psutil.process_iter",
        return_value=[mock_process],
    ):

        collector = ProcessCollector()
        processes = collector.collect()

    assert processes == []


def test_process_collector_handles_no_such_process():
    mock_process = SimpleNamespace(
        info={
            "pid": 9999,
            "name": "vanishing_process",
            "memory_info": SimpleNamespace(
                rss=50 * 1024 * 1024
            ),
        },
        cpu_percent=lambda interval=None: (
            _raise_no_such_process()
        ),
    )

    with patch(
        "app.collectors.process.psutil.process_iter",
        return_value=[mock_process],
    ):

        collector = ProcessCollector()
        processes = collector.collect()

    assert processes == []


def _raise_no_such_process():
    raise psutil.NoSuchProcess(pid=9999)
