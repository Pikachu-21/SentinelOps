
import logging

import psutil

from app.collectors.base import BaseCollector
from app.models.metric import Metric


logger = logging.getLogger(__name__)


class DiskCollector(BaseCollector):
    def __init__(self, mount_point: str = "/"):
        self.mount_point = mount_point

    def collect(self) -> list[Metric]:
        try:
            disk = psutil.disk_usage(self.mount_point)

        except OSError as exc:
            logger.warning(
                "Unable to collect disk metrics for %s: %s",
                self.mount_point,
                exc,
            )
            return []

        megabytes = 1024 ** 2

        return [
            Metric.create(
                name="disk_usage",
                value=disk.percent,
                unit="percent",
                source="disk",
            ),
            Metric.create(
                name="disk_used",
                value=disk.used / megabytes,
                unit="MB",
                source="disk",
            ),
            Metric.create(
                name="disk_free",
                value=disk.free / megabytes,
                unit="MB",
                source="disk",
            ),
            Metric.create(
                name="disk_total",
                value=disk.total / megabytes,
                unit="MB",
                source="disk",
            ),
        ]
