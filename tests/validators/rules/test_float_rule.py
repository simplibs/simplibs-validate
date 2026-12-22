from typing import Any
import math
import pytest
from simplibs.rules.testing import assert_rule_contract
from simplibs.validate.validators.rules import float_rule


def test_float_rule_default_contract(subtests: Any) -> None:
    # 1. Base contract test with standard values (excluding NaN to avoid IEEE 754 nan == nan issue)
    assert_rule_contract(
        subtests,
        rule=float_rule(),
        valid_values=[0.0, 3.14, -42.5],
        invalid_values=[
            math.inf, -math.inf,
            10, "3.14", True, None,
        ],
        rule_factory=float_rule,
        deep_check=True,
        verbose=False,
    )

    # 2. Verify math.nan invalidation explicitly
    rule = float_rule()
    assert rule.is_valid(math.nan) is False


def test_float_rule_non_finite_allowed(subtests: Any) -> None:
    # 1. Standard values contract test
    assert_rule_contract(
        subtests,
        rule=float_rule(finite=False),
        valid_values=[0.0, 3.14, math.inf, -math.inf],
        invalid_values=[10, "3.14", True, None],
        rule_factory=float_rule,
        deep_check=True,
        verbose=False,
    )

    # 2. Verify math.nan validity explicitly (avoiding nan == nan in deep_check)
    rule = float_rule(finite=False)
    assert rule.is_valid(math.nan) is True
    assert math.isnan(rule.validate(math.nan, return_value=True))


def test_float_rule_numeric_constraints(subtests: Any) -> None:
    assert_rule_contract(
        subtests,
        rule=float_rule(
            positive=True,
            greater_than=1.0,
            less_or_equal=10.0,
            close_to_target=5.0,
            close_to_abs_tol=0.5,
            not_equals=5.0,
        ),
        valid_values=[4.8, 5.2],
        invalid_values=[
            5.0,     # Fails not_equals
            0.5,     # Fails greater_than / close_to
            5.8,     # Outside close_to tolerance
            -2.0,    # Fails positive / greater_than
        ],
        deep_check=True,
        verbose=False,
    )


def test_float_rule_negative_flag(subtests: Any) -> None:
    assert_rule_contract(
        subtests,
        rule=float_rule(negative=True),
        valid_values=[-0.1, -42.5],
        invalid_values=[0.0, 3.14, -math.inf, -1],
        deep_check=True,
        verbose=False,
    )


def test_float_rule_greater_or_equal(subtests: Any) -> None:
    assert_rule_contract(
        subtests,
        rule=float_rule(greater_or_equal=2.5),
        valid_values=[2.5, 3.0],
        invalid_values=[2.4, -1.0],
        deep_check=True,
        verbose=False,
    )


def test_float_rule_less_than(subtests: Any) -> None:
    assert_rule_contract(
        subtests,
        rule=float_rule(less_than=2.5),
        valid_values=[2.4, -1.0],
        invalid_values=[2.5, 3.0],
        deep_check=True,
        verbose=False,
    )


def test_float_rule_in_range_is_inclusive(subtests: Any) -> None:
    assert_rule_contract(
        subtests,
        rule=float_rule(in_range=(1.0, 2.0)),
        valid_values=[1.0, 1.5, 2.0],
        invalid_values=[0.9, 2.1, "1.5"],
        deep_check=True,
        verbose=False,
    )


def test_float_rule_equals(subtests: Any) -> None:
    assert_rule_contract(
        subtests,
        rule=float_rule(equals=1.5),
        valid_values=[1.5],
        invalid_values=[1.6, 0.0, 1],
        deep_check=True,
        verbose=False,
    )


def test_float_rule_is_in(subtests: Any) -> None:
    assert_rule_contract(
        subtests,
        rule=float_rule(is_in={1.5, 2.5}),
        valid_values=[1.5, 2.5],
        invalid_values=[3.5, 0.0],
        deep_check=True,
        verbose=False,
    )


def test_float_rule_not_in(subtests: Any) -> None:
    assert_rule_contract(
        subtests,
        rule=float_rule(not_in={1.5, 2.5}),
        valid_values=[3.5, 0.0],
        invalid_values=[1.5, 2.5],
        deep_check=True,
        verbose=False,
    )
