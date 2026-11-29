
import operator as op

from app.models.metric import Metric
from app.models.rule_evaluation import RuleEvaluation
from app.models.rule_state import RuleState
from app.models.monitoring_rule import SUPPORTED_OPERATORS
from app.storage.rule_repository import RuleRepository
from app.storage.rule_state_repository import RuleStateRepository


class RuleEvaluator:
    """Evaluates monitoring rules and tracks consecutive observations."""

    _COMPARATORS = {
        ">": op.gt,
        ">=": op.ge,
        "<": op.lt,
        "<=": op.le,
        "==": op.eq,
    }

    def __init__(
        self,
        rule_repository: RuleRepository,
        rule_state_repository: RuleStateRepository,
    ):
        self.rule_repository = rule_repository
        self.rule_state_repository = rule_state_repository

    @staticmethod
    def compare(
        observed_value: float,
        operator: str,
        threshold: float,
    ) -> bool:
        if operator not in SUPPORTED_OPERATORS:
            raise ValueError(f"Unsupported operator: {operator}")

        return RuleEvaluator._COMPARATORS[operator](
            observed_value,
            threshold,
        )

    def evaluate(
        self,
        metrics: list[Metric],
    ) -> list[RuleEvaluation]:
        """Evaluate available metrics against all enabled rules."""

        metrics_by_name = {}

        for metric in metrics:
            if metric.name in metrics_by_name:
                raise ValueError(
                    f"Duplicate metric in evaluation batch: {metric.name}"
                )

            if metric.timestamp.tzinfo is None:
                raise ValueError(
                    f"Metric timestamp must be timezone-aware: {metric.name}"
                )

            metrics_by_name[metric.name] = metric

        results = []

        # All state reads and writes belong to one transaction.
        with self.rule_repository.database.connect() as connection:
            rules = self.rule_repository.get_rules(
                enabled_only=True,
                connection=connection,
            )

            for rule in rules:
                metric = metrics_by_name.get(rule.metric_name)

                # Missing metrics must not change pending state.
                if metric is None:
                    continue

                previous_state = self.rule_state_repository.get_state(
                    rule.rule_id,
                    connection=connection,
                )

                if (
                    previous_state is not None
                    and previous_state.last_evaluated_at is not None
                    and metric.timestamp <= previous_state.last_evaluated_at
                ):
                    raise ValueError(
                        f"Out-of-order observation for rule: {rule.rule_id}"
                    )

                condition_met = self.compare(
                    metric.value,
                    rule.operator,
                    rule.threshold,
                )

                if condition_met:
                    pending_since = (
                        previous_state.pending_since
                        if previous_state is not None
                        and previous_state.pending_since is not None
                        else metric.timestamp
                    )

                    consecutive_count = (
                        previous_state.consecutive_count
                        if previous_state is not None
                        else 0
                    ) + 1

                    state = RuleState(
                        rule_id=rule.rule_id,
                        pending_since=pending_since,
                        last_evaluated_at=metric.timestamp,
                        consecutive_count=consecutive_count,
                    )

                else:
                    state = RuleState(
                        rule_id=rule.rule_id,
                        pending_since=None,
                        last_evaluated_at=metric.timestamp,
                        consecutive_count=0,
                    )

                self.rule_state_repository.save_state(
                    state,
                    connection=connection,
                )

                duration_satisfied = False

                if condition_met and state.pending_since is not None:
                    elapsed = metric.timestamp - state.pending_since

                    duration_satisfied = (
                        elapsed.total_seconds() >= rule.duration_seconds
                    )

                results.append(
                    RuleEvaluation(
                    rule_id=rule.rule_id,
                    metric_name=metric.name,
                    observed_value=metric.value,
                    threshold=rule.threshold,
                    operator=rule.operator,
                    severity=rule.severity,
                    evaluated_at=metric.timestamp,
                    condition_met=condition_met,
                    duration_satisfied=duration_satisfied,
                    pending_since=state.pending_since,
                )
            )

        return results
