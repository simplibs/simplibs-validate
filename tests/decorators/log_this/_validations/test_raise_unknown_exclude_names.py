from typing import Any
import pytest
# Test tools
from simplibs.exception.testing import assert_exception_function
# Tested function and exception
from simplibs.exception import ParamError
from simplibs.validate.exceptions import SimplibsValidateError
from simplibs.validate.decorators.log_this._validations import raise_unknown_exclude_names


def sample(user, password):
    pass


@pytest.mark.parametrize(
    ("names", "known", "listed", "hints", "shown"),
    [
        (["pasword"], ("user", "password"), "'pasword'", ("Did you mean 'password' instead of 'pasword'?",), "user, password"),
        (["zzzzz"], ("user", "password"), "'zzzzz'", (), "user, password"),
        (["aa", "bb"], (), "'aa', 'bb'", (), "(none)"),
        (
            ["usr", "pasword"],
            ("user", "password"),
            "'usr', 'pasword'",
            ("Did you mean 'user' instead of 'usr'?", "Did you mean 'password' instead of 'pasword'?"),
            "user, password",
        ),
    ],
)
def test_raise_unknown_exclude_names_contract(
    subtests: Any,
    names: list[str],
    known: tuple[str, ...],
    listed: str,
    hints: tuple[str, ...],
    shown: str,
) -> None:
    exc = assert_exception_function(
        subtests,
        raise_unknown_exclude_names,
        invalid_params=(sample, names, known),
        exception_type=ParamError,
        error_name="LOG_THIS_UNKNOWN_EXCLUDE_NAME_ERROR",
        label="exclude",
        expected="Only names of parameters of sample().",
        value=tuple(names),
        problem=(
            f"sample() has no parameter {listed}, but 'exclude' of log_this() names it.",
            "A misspelled name masks nothing, so the secret would be written to the log in plain text.",
        ),
        how_to_fix=hints + (
            f"Parameters that can be masked: {shown}.",
            "Remove the unknown name from 'exclude'.",
        ),
        exception=(SimplibsValidateError, ValueError),
        verbose=False,
    )

    assert isinstance(exc, ValueError)
