from typing import Any
import pytest
# Test tools
from simplibs.exception.testing import assert_exception_function
# Tested function and exception
from simplibs.exception import ParamError
from simplibs.validate.exceptions import SimplibsValidateError
from simplibs.validate.decorators.log_this._validations import raise_invalid_exclude


@pytest.mark.parametrize("exclude", ["password", 5, (1,), {"a": 1}, None, b"password"])
def test_raise_invalid_exclude_contract(subtests: Any, exclude: Any) -> None:
    exc = assert_exception_function(
        subtests,
        raise_invalid_exclude,
        invalid_params=(exclude,),
        exception_type=ParamError,
        error_name="LOG_THIS_INVALID_EXCLUDE_ERROR",
        label="exclude",
        expected="A tuple (or list) of parameter names, e.g. exclude=('password',).",
        value=exclude,
        problem=(
            f"Option 'exclude={exclude!r}' of log_this() is not a collection of names.",
            "A single string would be searched as a text, so exclude='password' would also mask a parameter called 'word'.",
        ),
        how_to_fix=(
            "Pass a tuple of strings: exclude=('password',).",
            "Pass exclude=() to mask nothing.",
        ),
        exception=(SimplibsValidateError, TypeError),
        verbose=False,
    )

    assert isinstance(exc, TypeError)
