
import logging
from datetime import datetime, timezone

from app.collectors.cpu import CPUCollector
from app.collectors.memory import MemoryCollector
from app.collectors.disk import DiskCollector
from app.collectors.process import ProcessCollector

from app.models.metric import Metric
from app.models.process import ProcessInfo
from app.models.snapshot import SystemSnapshot


logger = logging.getLogger(__name__)


class MonitoringEngine:
    def __init__(self):
        self.metric_collectors = [
            CPUCollector(),
            MemoryCollector(),
            DiskCollector(),
        ]

        self.process_collector = ProcessCollector()

    def collect_snapshot(self) -> SystemSnapshot:
        metrics: list[Metric] = []
        processes: list[ProcessInfo] = []

        timestamp = datetime.now(timezone.utc)

        for collector in self.metric_collectors:
            try:
                metrics.extend(collector.collect())

            except Exception:
                logger.exception(
                    "Collector %s failed.",
                    collector.__class__.__name__,
                )

        try:
            processes = self.process_collector.collect()

        except Exception:
            logger.exception("Process collector failed.")

        return SystemSnapshot(
            timestamp=timestamp,
            metrics=metrics,
            processes=processes,
        )
