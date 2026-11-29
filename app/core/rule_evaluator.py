import operator as op

from app.models.monitoring_rule import SUPPORTED_OPERATORS


class RuleEvaluator:
    """Evaluates monitoring rule conditions against observed values."""

    _COMPARATORS = {
        ">": op.gt,
        ">=": op.ge,
        "<": op.lt,
        "<=": op.le,
        "==": op.eq,
    }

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