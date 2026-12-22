from typing import Any
import pytest
# Test tools
from simplibs.exception.testing import assert_exception_function
# Tested function and exception
from simplibs.exception import ParamError
from simplibs.validate.exceptions import SimplibsValidateError
from simplibs.validate.decorators.validate_call._validations import raise_invalid_check


@pytest.mark.parametrize("decorator", ["validate_call", "validate_dataclass"])
@pytest.mark.parametrize("check", ["name", 5, (1, 2), {"a": 1}, b"name"])
def test_raise_invalid_check_contract(subtests: Any, decorator: str, check: Any) -> None:
    exc = assert_exception_function(
        subtests,
        raise_invalid_check,
        invalid_params=(decorator, check),
        exception_type=ParamError,
        error_name="DECORATOR_INVALID_CHECK_ERROR",
        label="check",
        expected="A tuple (or list) of parameter names, e.g. check=('name', 'age').",
        value=check,
        problem=(
            f"Option 'check={check!r}' of {decorator}() is not a collection of names.",
            "A single string would be read as a text to search in, not as one name.",
        ),
        how_to_fix=(
            "Pass a tuple of strings: check=('name',).",
            "Pass check=None to validate every annotated parameter.",
        ),
        exception=(SimplibsValidateError, TypeError),
        verbose=False,
    )

    assert isinstance(exc, TypeError)
