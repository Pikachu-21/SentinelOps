from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass(frozen=True)
class Metric:
    name: str
    value: float
    unit: str
    timestamp: datetime
    source: str

    @classmethod
    def create(
        cls,
        name: str,
        value: float,
        unit: str,
        source: str,
    ) -> "Metric":
        return cls(
            name=name,
            value=float(value),
            unit=unit,
            timestamp=datetime.now(timezone.utc),
            source=source,
        )