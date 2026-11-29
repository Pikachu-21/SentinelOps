
from dataclasses import dataclass
from datetime import datetime

from app.models.metric import Metric
from app.models.process import ProcessInfo


@dataclass(frozen=True)
class SystemSnapshot:
    timestamp: datetime
    metrics: list[Metric]
    processes: list[ProcessInfo]
