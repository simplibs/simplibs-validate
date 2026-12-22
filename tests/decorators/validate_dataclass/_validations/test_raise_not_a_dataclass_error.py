from typing import Any
import pytest
# Test tools
from simplibs.exception.testing import assert_exception_function
# Tested function and exception
from simplibs.exception import ParamError
from simplibs.validate.exceptions import SimplibsValidateError
from simplibs.validate.decorators.validate_dataclass._validations import raise_not_a_dataclass_error


class PlainClass:
    pass


@pytest.mark.parametrize(
    ("cls", "cls_name"),
    [
        (PlainClass, "PlainClass"),
        (int, "int"),
        (42, "42"),
        ("text", "text"),
    ],
)
def test_raise_not_a_dataclass_error_contract(subtests: Any, cls: Any, cls_name: str) -> None:
    exc = assert_exception_function(
        subtests,
        raise_not_a_dataclass_error,
        invalid_params=(cls,),
        exception_type=ParamError,
        error_name="VALIDATE_DATACLASS_NOT_A_DATACLASS_ERROR",
        label="cls",
        expected="A class decorated with @dataclasses.dataclass.",
        value=cls,
        problem=(
            f"Class '{cls_name}' is not a dataclass.",
            "@validate_dataclass requires @dataclass to have already generated its __init__.",
        ),
        how_to_fix=(
            f"Add @dataclasses.dataclass above @validate_dataclass on {cls_name}.",
            "Ensure the decorators apply bottom-up so @dataclass runs first.",
        ),
        exception=(SimplibsValidateError, TypeError),
        verbose=False,
    )

    assert isinstance(exc, TypeError)
