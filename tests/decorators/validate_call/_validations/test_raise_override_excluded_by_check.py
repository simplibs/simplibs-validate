from typing import Any
import pytest
# Test tools
from simplibs.exception.testing import assert_exception_function
# Tested function and exception
from simplibs.exception import ParamError
from simplibs.validate.exceptions import SimplibsValidateError
from simplibs.validate.decorators.validate_call._validations import raise_override_excluded_by_check


def sample(name, age):
    pass


@pytest.mark.parametrize(
    ("decorator", "names", "listed"),
    [
        ("validate_call", ["age"], "'age'"),
        ("validate_dataclass", ["age", "name"], "'age', 'name'"),
    ],
)
def test_raise_override_excluded_by_check_contract(subtests: Any, decorator: str, names: list[str], listed: str) -> None:
    exc = assert_exception_function(
        subtests,
        raise_override_excluded_by_check,
        invalid_params=(decorator, sample, names),
        exception_type=ParamError,
        error_name="DECORATOR_OVERRIDE_EXCLUDED_ERROR",
        label="overrides",
        expected="Overrides only for parameters that are also listed in 'check'.",
        value=tuple(names),
        problem=(
            f"{decorator}() has overrides for {listed} of sample(), but 'check' does not list them.",
            "The override of a parameter that is not checked would never run.",
        ),
        how_to_fix=(
            f"Add {listed} to 'check'.",
            "Remove the override, or drop 'check' to validate every parameter.",
        ),
        exception=(SimplibsValidateError, ValueError),
        verbose=False,
    )

    assert isinstance(exc, ValueError)
