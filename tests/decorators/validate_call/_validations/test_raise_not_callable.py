from typing import Any
import pytest
# Test tools
from simplibs.exception.testing import assert_exception_function
# Tested function and exception
from simplibs.exception import ParamError
from simplibs.validate.exceptions import SimplibsValidateError
from simplibs.validate.decorators.validate_call._validations import raise_not_callable


@pytest.mark.parametrize("func", [42, "check", ("name",), 3.5, None])
def test_raise_not_callable_contract(subtests: Any, func: Any) -> None:
    exc = assert_exception_function(
        subtests,
        raise_not_callable,
        invalid_params=(func,),
        exception_type=ParamError,
        error_name="VALIDATE_CALL_NOT_CALLABLE_ERROR",
        label="func",
        expected="A function (or another callable) to decorate.",
        value=func,
        problem=(
            f"validate_call() received {func!r}, which is not callable.",
            "The decorator can only wrap a function.",
        ),
        how_to_fix=(
            "Apply it directly above a function: @validate_call.",
            "Pass options as keywords only: @validate_call(check=('name',)).",
        ),
        exception=(SimplibsValidateError, TypeError),
        verbose=False,
    )

    assert isinstance(exc, TypeError)
