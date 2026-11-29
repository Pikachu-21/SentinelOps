
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class RuleState:
    rule_id: str
    pending_since: datetime | None = None
    last_evaluated_at: datetime | None = None
    consecutive_count: int = 0

    def __post_init__(self):
        if not self.rule_id.strip():
            raise ValueError("Rule ID cannot be empty")

        if self.consecutive_count < 0:
            raise ValueError("Consecutive count cannot be negative")
