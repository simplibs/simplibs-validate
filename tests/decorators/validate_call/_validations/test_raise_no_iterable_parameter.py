from typing import Any
import pytest
# Test tools
from simplibs.exception.testing import assert_exception_function
# Tested function and exception
from simplibs.exception import ParamError
from simplibs.validate.exceptions import SimplibsValidateError
from simplibs.validate.decorators.validate_call._validations import raise_no_iterable_parameter


def dummy_function():
    pass


def another_function(a, b):
    pass


@pytest.mark.parametrize("func", [dummy_function, another_function])
def test_raise_no_iterable_parameter_contract(subtests: Any, func: Any) -> None:
    exc = assert_exception_function(
        subtests,
        raise_no_iterable_parameter,
        invalid_params=(func,),
        exception_type=ParamError,
        error_name="VALIDATE_CALL_NO_ITERABLE_PARAM_ERROR",
        label="materialize_iterators",
        expected="A function with at least one validated parameter annotated as Iterable[T].",
        value=True,
        problem=(
            f"{func.__qualname__}() has no validated parameter annotated as Iterable[T].",
            "The flag would never change anything.",
        ),
        how_to_fix=(
            "Annotate the parameter as Iterable[T] (for example Iterable[int]).",
            "Make sure the parameter is not excluded by the 'check' parameter list.",
            "Remove materialize_iterators=True.",
        ),
        exception=(SimplibsValidateError, ValueError),
        verbose=False,
    )

    assert isinstance(exc, ValueError)
