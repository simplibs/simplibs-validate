from typing import Any
import pytest
# Test tools
from simplibs.exception.testing import assert_exception_function
# Tested function and exception
from simplibs.exception import ParamError
from simplibs.validate.exceptions import SimplibsValidateError
from simplibs.validate.decorators.validate_call._validations import raise_unknown_parameter_names


def sample(name, age):
    pass


@pytest.mark.parametrize(
    ("decorator", "option", "names", "known", "listed", "hints", "shown"),
    [
        ("validate_call", "check", ["nmae"], ("name", "age"), "'nmae'", ("Did you mean 'name' instead of 'nmae'?",), "name, age"),
        ("validate_dataclass", "overrides", ["zzzzz"], ("name", "age"), "'zzzzz'", (), "name, age"),
        ("validate_call", "check", ["aa", "bb"], (), "'aa', 'bb'", (), "(none)"),
        (
            "validate_call",
            "overrides",
            ["nmae", "agee"],
            ("name", "age"),
            "'nmae', 'agee'",
            ("Did you mean 'name' instead of 'nmae'?", "Did you mean 'age' instead of 'agee'?"),
            "name, age",
        ),
    ],
)
def test_raise_unknown_parameter_names_contract(
    subtests: Any,
    decorator: str,
    option: str,
    names: list[str],
    known: tuple[str, ...],
    listed: str,
    hints: tuple[str, ...],
    shown: str,
) -> None:
    exc = assert_exception_function(
        subtests,
        raise_unknown_parameter_names,
        invalid_params=(decorator, sample, option, names, known),
        exception_type=ParamError,
        error_name="DECORATOR_UNKNOWN_PARAMETER_ERROR",
        label=option,
        expected="Only names of parameters of sample().",
        value=tuple(names),
        problem=(
            f"sample() has no parameter {listed}, but '{option}' of {decorator}() names it.",
            "Such an entry would never run, so the value would pass unchecked.",
        ),
        how_to_fix=hints + (
            f"Parameters that can be named: {shown}.",
            f"Remove the unknown name from '{option}'.",
        ),
        exception=(SimplibsValidateError, ValueError),
        verbose=False,
    )

    assert isinstance(exc, ValueError)
