from typing import Any
import pytest
# Test tools
from simplibs.exception.testing import assert_exception_function
# Tested function and exception
from simplibs.exception import ParamError
from simplibs.validate.exceptions import SimplibsValidateError
from simplibs.validate.decorators.validate_call._validations import raise_invalid_flag


@pytest.mark.parametrize(
    ("decorator", "name", "value"),
    [
        ("validate_call", "check_return", "yes"),
        ("validate_call", "materialize_iterators", 1),
        ("validate_call", "check_return", None),
        ("validate_call", "check_return", 0.0),
    ],
)
def test_raise_invalid_flag_contract(subtests: Any, decorator: str, name: str, value: Any) -> None:
    exc = assert_exception_function(
        subtests,
        raise_invalid_flag,
        invalid_params=(decorator, name, value),
        exception_type=ParamError,
        error_name="VALIDATE_CALL_INVALID_FLAG_ERROR",
        label=name,
        expected="True or False.",
        value=value,
        problem=(
            f"Option '{name}={value!r}' of {decorator}() is not a bool.",
            "A text or a number would be read as True, so the option would be switched on by accident.",
        ),
        how_to_fix=f"Pass {name}=True or {name}=False.",
        exception=(SimplibsValidateError, TypeError),
        verbose=False,
    )

    assert isinstance(exc, TypeError)
