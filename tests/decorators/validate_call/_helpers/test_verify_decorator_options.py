from typing import Any
import inspect
import pytest
from simplibs.exception import ParamError
from simplibs.rules import greater_than
from simplibs.validate.decorators.validate_call._helpers import verify_decorator_options


def sample(name: str, age: int = 0, *args: int, _validate_call: bool = True, **extra: str):
    pass


SIGNATURE = inspect.signature(sample)


def _verify(*, check=None, overrides=None, decorator="validate_call"):
    verify_decorator_options(decorator, sample, SIGNATURE, check=check, overrides=overrides)


# ============================================================================
# Accepted input
# ============================================================================

@pytest.mark.parametrize(
    "check",
    [None, (), ("name",), ["name", "age"], {"name"}, frozenset({"age"}), ("args",), ("extra",)],
)
def test_verify_decorator_options_accepts_valid_check(check: Any) -> None:
    assert _verify(check=check) is None


def test_verify_decorator_options_accepts_valid_overrides() -> None:
    assert _verify(overrides={"name": lambda v: True, "age": greater_than(-1)}) is None
    assert _verify(check=("name", "age"), overrides={"age": greater_than(-1)}) is None


# ============================================================================
# Shape of `check`
# ============================================================================

@pytest.mark.parametrize("check", ["name", 5, (1,), ("name", 2), {"name": 1}.items(), b"name"])
def test_verify_decorator_options_rejects_wrong_check(check: Any) -> None:
    with pytest.raises(ParamError) as info:
        _verify(check=check)

    assert info.value.error_name == "DECORATOR_INVALID_CHECK_ERROR"


# ============================================================================
# Shape of `overrides`
# ============================================================================

@pytest.mark.parametrize(
    "overrides",
    [[1], "name", {1: lambda v: True}, {"name": 5}, {"name": None}, {"name": "rule"}],
)
def test_verify_decorator_options_rejects_wrong_overrides(overrides: Any) -> None:
    with pytest.raises(ParamError) as info:
        _verify(overrides=overrides)

    assert info.value.error_name == "DECORATOR_INVALID_OVERRIDES_ERROR"


# ============================================================================
# Names
# ============================================================================

def test_verify_decorator_options_rejects_unknown_check_name() -> None:
    with pytest.raises(ParamError) as info:
        _verify(check=("name", "agee"))

    assert info.value.error_name == "DECORATOR_UNKNOWN_PARAMETER_ERROR"
    assert info.value.label == "check"
    assert info.value.value == ("agee",)


def test_verify_decorator_options_rejects_unknown_override_name() -> None:
    with pytest.raises(ParamError) as info:
        _verify(overrides={"nmae": lambda v: True})

    assert info.value.error_name == "DECORATOR_UNKNOWN_PARAMETER_ERROR"
    assert info.value.label == "overrides"


def test_verify_decorator_options_keyword_name_is_not_a_parameter() -> None:
    with pytest.raises(ParamError):
        _verify(check=("some_keyword",))


def test_verify_decorator_options_bypass_switch_is_not_a_target() -> None:
    with pytest.raises(ParamError):
        _verify(check=("_validate_call",))
    with pytest.raises(ParamError):
        _verify(overrides={"_validate_call": lambda v: True})


def test_verify_decorator_options_uses_the_decorators_name() -> None:
    with pytest.raises(ParamError) as info:
        _verify(check=("nmae",), decorator="validate_dataclass")

    assert info.value.error_name == "DECORATOR_UNKNOWN_PARAMETER_ERROR"


# ============================================================================
# Overrides left out by `check`
# ============================================================================

def test_verify_decorator_options_rejects_override_excluded_by_check() -> None:
    with pytest.raises(ParamError) as info:
        _verify(check=("name",), overrides={"age": lambda v: True})

    assert info.value.error_name == "DECORATOR_OVERRIDE_EXCLUDED_ERROR"
    assert info.value.value == ("age",)
