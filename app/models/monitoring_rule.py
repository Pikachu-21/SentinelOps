
from dataclasses import dataclass
import math


SUPPORTED_OPERATORS = {">", ">=", "<", "<=", "=="}
SUPPORTED_SEVERITIES = {"info", "warning", "critical"}


@dataclass(frozen=True)
class MonitoringRule:
    rule_id: str
    name: str
    metric_name: str
    operator: str
    threshold: float
    severity: str
    duration_seconds: int = 0
    enabled: bool = True

    def __post_init__(self):
        if not self.rule_id.strip():
            raise ValueError("Rule ID cannot be empty")

        if not self.name.strip():
            raise ValueError("Rule name cannot be empty")

        if not self.metric_name.strip():
            raise ValueError("Metric name cannot be empty")

        if self.operator not in SUPPORTED_OPERATORS:
            raise ValueError(
                f"Unsupported operator: {self.operator}"
            )

        if self.severity not in SUPPORTED_SEVERITIES:
            raise ValueError(
                f"Unsupported severity: {self.severity}"
            )

        if not math.isfinite(self.threshold):
            raise ValueError("Threshold must be a finite number")

        if self.duration_seconds < 0:
            raise ValueError(
                "Duration cannot be negative"
            )
