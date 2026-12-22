from typing import Any
import pytest
# Test tools
from simplibs.exception.testing import assert_exception_function
# Tested function and exception
from simplibs.exception import ParamError
from simplibs.validate.exceptions import SimplibsValidateError
from simplibs.validate.decorators.validate_call._validations import raise_no_rule_for_checked_param


def sample(x, y):
    pass


@pytest.mark.parametrize("name", ["x", "y", "unannotated_parameter"])
def test_raise_no_rule_for_checked_param_contract(subtests: Any, name: str) -> None:
    exc = assert_exception_function(
        subtests,
        raise_no_rule_for_checked_param,
        invalid_params=(sample, name),
        exception_type=ParamError,
        error_name="VALIDATE_CALL_NO_RULE_FOR_PARAM_ERROR",
        label="check",
        expected="A parameter with a type annotation or an entry in overrides.",
        value=name,
        problem=(
            f"Parameter '{name}' of sample() was listed in 'check'.",
            "The parameter has neither a type annotation nor a custom override rule.",
        ),
        how_to_fix=(
            f"Add a type annotation to parameter '{name}'.",
            f"Provide an explicit rule entry: overrides={{'{name}': ...}}.",
            f"Remove '{name}' from the 'check' parameter list.",
        ),
        exception=(SimplibsValidateError, ValueError),
        verbose=False,
    )

    assert isinstance(exc, ValueError)
