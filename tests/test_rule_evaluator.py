
import pytest

from app.core.rule_evaluator import RuleEvaluator


@pytest.mark.parametrize(
    "observed, operator, threshold, expected",
    [
        (85.0, ">", 80.0, True),
        (80.0, ">", 80.0, False),
        (75.0, ">", 80.0, False),

        (80.0, ">=", 80.0, True),
        (85.0, ">=", 80.0, True),
        (75.0, ">=", 80.0, False),

        (15.0, "<", 20.0, True),
        (20.0, "<", 20.0, False),
        (25.0, "<", 20.0, False),

        (20.0, "<=", 20.0, True),
        (15.0, "<=", 20.0, True),
        (25.0, "<=", 20.0, False),

        (80.0, "==", 80.0, True),
        (80.01, "==", 80.0, False),
        (79.99, "==", 80.0, False),
    ],
)
def test_compare_supported_operators(
    observed,
    operator,
    threshold,
    expected,
):
    result = RuleEvaluator.compare(
        observed,
        operator,
        threshold,
    )

    assert result is expected


def test_compare_rejects_unsupported_operator():
    with pytest.raises(ValueError, match="Unsupported operator"):
        RuleEvaluator.compare(85.0, "!=", 80.0)
