from typing import Any
import pytest
# Test tools
from simplibs.exception.testing import assert_exception_function
# Tested function and exception
from simplibs.exception import ParamError
from simplibs.validate.exceptions import SimplibsValidateError
from simplibs.validate.decorators.validate_call._validations import raise_unresolvable_annotation


def sample(x):
    pass


@pytest.mark.parametrize(
    "error",
    [NameError("name 'Missing' is not defined"), TypeError("unsupported operand"), ValueError("")],
)
def test_raise_unresolvable_annotation_contract(subtests: Any, error: Exception) -> None:
    exc = assert_exception_function(
        subtests,
        raise_unresolvable_annotation,
        invalid_params=(sample, error),
        exception_type=ParamError,
        error_name="VALIDATE_CALL_UNRESOLVABLE_ANNOTATION_ERROR",
        label="sample",
        expected="Annotations whose names exist in the module of the function when it is first called.",
        value=f"{type(error).__name__}: {error}",
        problem=(
            "The annotations of sample() could not be resolved.",
            f"Evaluating them failed with {type(error).__name__}: {error}",
        ),
        how_to_fix=(
            "Import the name at module level (not only under TYPE_CHECKING).",
            "Define the referenced class at module level, not inside another function.",
            "Check the annotation for a typo.",
            "Use a real object instead of a string, or drop the annotation and use 'overrides'.",
        ),
        exception=(SimplibsValidateError, TypeError),
        verbose=False,
    )

    assert isinstance(exc, TypeError)
    assert exc.__cause__ is error
