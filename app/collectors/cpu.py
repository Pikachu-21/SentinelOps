import psutil

from app.collectors.base import BaseCollector
from app.models.metric import Metric


class CPUCollector(BaseCollector):

    def collect(self) -> list[Metric]:
        cpu_usage = psutil.cpu_percent(interval=0.1)

        return [
            Metric.create(
                name="cpu_usage",
                value=cpu_usage,
                unit="percent",
                source="cpu",
            )
        ]