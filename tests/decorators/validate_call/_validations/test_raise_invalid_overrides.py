from typing import Any
import pytest
# Test tools
from simplibs.exception.testing import assert_exception_function
# Tested function and exception
from simplibs.exception import ParamError
from simplibs.validate.exceptions import SimplibsValidateError
from simplibs.validate.decorators.validate_call._validations import raise_invalid_overrides


@pytest.mark.parametrize(
    ("decorator", "overrides", "reason"),
    [
        ("validate_call", [1], "It is a list, not a dict."),
        ("validate_dataclass", "age", "It is a str, not a dict."),
        ("validate_call", {1: len}, "The key 1 is not a string."),
        ("validate_dataclass", {"age": 5}, "The value for 'age' is neither a Rule nor a callable: 5."),
    ],
)
def test_raise_invalid_overrides_contract(subtests: Any, decorator: str, overrides: Any, reason: str) -> None:
    exc = assert_exception_function(
        subtests,
        raise_invalid_overrides,
        invalid_params=(decorator, overrides, reason),
        exception_type=ParamError,
        error_name="DECORATOR_INVALID_OVERRIDES_ERROR",
        label="overrides",
        expected="A dict mapping parameter names (str) to a Rule or a callable predicate.",
        value=overrides,
        problem=(
            f"Option 'overrides' of {decorator}() is not valid.",
            reason,
        ),
        how_to_fix=(
            "Pass a dict: overrides={'age': greater_than(0)}.",
            "Build it with override_rules(age=greater_than(0)).",
            "Pass overrides=None when there is nothing to add.",
        ),
        exception=(SimplibsValidateError, TypeError),
        verbose=False,
    )

    assert isinstance(exc, TypeError)
