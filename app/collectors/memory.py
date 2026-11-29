import psutil

from app.collectors.base import BaseCollector
from app.models.metric import Metric


class MemoryCollector(BaseCollector):

    def collect(self) -> list[Metric]:
        memory = psutil.virtual_memory()

        return [
            Metric.create(
                name="memory_usage",
                value=memory.percent,
                unit="percent",
                source="memory",
            ),
            Metric.create(
                name="memory_used",
                value=memory.used / (1024 ** 2),
                unit="MB",
                source="memory",
            ),
            Metric.create(
                name="memory_available",
                value=memory.available / (1024 ** 2),
                unit="MB",
                source="memory",
            ),
        ]