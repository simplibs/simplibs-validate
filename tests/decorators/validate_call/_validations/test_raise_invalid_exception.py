from typing import Any
# Test tools
from simplibs.exception.testing import assert_exception_function
# Tested function and exception
from simplibs.exception import ParamError
from simplibs.validate.exceptions import SimplibsValidateError
from simplibs.validate.decorators.validate_call._validations import raise_invalid_exception


def test_raise_invalid_exception_contract(subtests: Any) -> None:
    exc = assert_exception_function(
        subtests,
        raise_invalid_exception,
        invalid_params=("validate_call", "Marker"),
        exception_type=ParamError,
        error_name="DECORATOR_INVALID_EXCEPTION_ERROR",
        label="exception",
        expected="An exception class, a non-empty tuple of exception classes or None.",
        value="Marker",
        problem=(
            "Option 'exception' of validate_call() cannot be used to mark validation errors.",
            "It must be derived from Exception, and not from OSError or ExceptionGroup.",
        ),
        how_to_fix="Pass the class itself, for example exception=MyLibraryError.",
        exception=(SimplibsValidateError, TypeError),
        verbose=False,
    )

    assert isinstance(exc, TypeError)
