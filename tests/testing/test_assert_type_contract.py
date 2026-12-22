from typing import Annotated, Any
import pytest
from _pytest.outcomes import Failed

from simplibs.exception import ValidationError
from simplibs.rules import Rule, SimplibsRulesError
from simplibs.validate.testing import assert_type_contract
from simplibs.rules import Rule


class DummyPositiveIntRule(Rule):
    """Rule checking positive integer values."""

    def is_valid(self, value: Any) -> bool:
        return isinstance(value, int) and value > 0

    def build_exception(
        self, value: Any, value_name: str = "value", context: str = ""
    ) -> ValidationError:
        return ValidationError(
            problem="Value must be positive integer.",
            expected="Integer > 0.",
            how_to_fix="Provide positive integer.",
            label=value_name,
            value=value,
            context=context,
            error_name="NOT_POSITIVE_INT",
            exception=(SimplibsRulesError, ValueError),
        )


ValidAnnotatedType = Annotated[int, DummyPositiveIntRule()]


class DummyCompoundRule(Rule):
    """Rule returning different error names and exception types based on value."""

    def is_valid(self, value: Any) -> bool:
        return False

    def build_exception(
        self, value: Any, value_name: str = "value", context: str = ""
    ) -> ValidationError:
        if isinstance(value, str):
            err_name = "TYPE_ERROR"
            exc_type = TypeError
        else:
            err_name = "RANGE_ERROR"
            exc_type = ValueError

        return ValidationError(
            problem="Invalid value.",
            expected="Valid value.",
            how_to_fix="Fix value.",
            label=value_name,
            value=value,
            context=context,
            error_name=err_name,
            exception=(SimplibsRulesError, exc_type),
        )


CompoundAnnotatedType = Annotated[Any, DummyCompoundRule()]


class DummyBrokenTypeRule(Rule):
    """Rule returning unexpected error_name in exception."""

    def is_valid(self, value: Any) -> bool:
        return isinstance(value, int) and value > 0

    def build_exception(
        self, value: Any, value_name: str = "value", context: str = ""
    ) -> ValidationError:
        return ValidationError(
            problem="Error",
            expected="5",
            how_to_fix="Provide 5",
            label=value_name,
            value=value,
            context=context,
            error_name="ACTUAL_ERROR_NAME",
        )


BrokenAnnotatedType = Annotated[int, DummyBrokenTypeRule()]


def test_assert_type_contract_full_success(subtests: Any) -> None:
    assert_type_contract(
        subtests,
        type_=ValidAnnotatedType,
        valid_values=[1, 42],
        invalid_values=[-1, 0],
        expected_error_name="NOT_POSITIVE_INT",
        expected_exception_type=ValueError,
        check_validate_call=True,
        deep_check=True,
        verbose=False,
    )


def test_assert_type_contract_sequence_metadata_success(subtests: Any) -> None:
    assert_type_contract(
        subtests,
        type_=CompoundAnnotatedType,
        valid_values=[],
        invalid_values=["bad_str", -10],
        expected_error_name=["TYPE_ERROR", "RANGE_ERROR"],
        expected_exception_type=[TypeError, ValueError],
        check_validate_call=True,
        deep_check=True,
        verbose=False,
    )


def test_assert_type_contract_without_validate_call_check(subtests: Any) -> None:
    assert_type_contract(
        subtests,
        type_=ValidAnnotatedType,
        valid_values=[1, 42],
        invalid_values=[-1, 0],
        check_validate_call=False,
        verbose=False,
    )


def test_assert_type_contract_fails_on_rule_contract_mismatch(subtests: Any) -> None:
    with pytest.raises((AssertionError, Failed)):
        assert_type_contract(
            subtests,
            type_=BrokenAnnotatedType,
            valid_values=[1],
            invalid_values=[-1],
            expected_error_name="EXPECTED_ERROR_NAME",  # Mismatches ACTUAL
            verbose=False,
        )


class PositiveIntRule(Rule):
    """Rule checking positive integer values, with a pinned description."""

    def is_valid(self, value: Any) -> bool:
        return isinstance(value, int) and value > 0

    def build_exception(
        self, value: Any, value_name: str = "value", context: str = ""
    ) -> ValidationError:
        return ValidationError(
            problem="Value must be positive integer.",
            expected="Integer > 0.",
            how_to_fix="Provide positive integer.",
            label=value_name,
            value=value,
            context=context,
            error_name="NOT_POSITIVE_INT",
            exception=ValueError,
        )

    def describe(self) -> str:
        return "positive integer"


PositiveInt = Annotated[int, PositiveIntRule()]


def test_expected_description_matching_passes(subtests: Any) -> None:
    assert_type_contract(
        subtests,
        type_=PositiveInt,
        valid_values=[1, 42],
        invalid_values=[0, -1],
        # `Annotated[int, rule]` is decomposed into the type check and the rule, joined by AllOf
        expected_description="int & positive integer",
        verbose=False,
    )


def test_expected_description_mismatch_fails(subtests: Any) -> None:
    with pytest.raises((AssertionError, Failed), match="describe"):
        assert_type_contract(
            subtests,
            type_=PositiveInt,
            valid_values=[1],
            invalid_values=[0],
            expected_description="natural number",
            verbose=False,
        )


def test_description_is_not_checked_when_not_given(subtests: Any) -> None:
    assert_type_contract(
        subtests,
        type_=PositiveInt,
        valid_values=[1],
        invalid_values=[0],
        verbose=False,
    )
