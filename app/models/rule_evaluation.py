
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class RuleEvaluation:
    rule_id: str
    metric_name: str
    observed_value: float
    threshold: float
    operator: str
    severity: str
    evaluated_at: datetime
    condition_met: bool
    duration_satisfied: bool
    pending_since: datetime | None = None
