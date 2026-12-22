from typing import Any
import inspect
import pytest
from simplibs.exception import ParamError
from simplibs.validate.decorators.log_this._helpers import verify_exclude


def plain(user, password): ...
def with_kwargs(user, **credentials): ...


def _verify(func, exclude):
    return verify_exclude(func, inspect.signature(func), exclude)


@pytest.mark.parametrize("exclude", [(), ("password",), ["password"], {"password"}, frozenset({"user", "password"})])
def test_verify_exclude_returns_a_frozenset(exclude: Any) -> None:
    assert _verify(plain, exclude) == frozenset(exclude)
    assert isinstance(_verify(plain, exclude), frozenset)


@pytest.mark.parametrize("exclude", ["password", 5, None, (1,), ("password", 2), b"password"])
def test_verify_exclude_rejects_wrong_shape(exclude: Any) -> None:
    with pytest.raises(ParamError) as info:
        _verify(plain, exclude)

    assert info.value.error_name == "LOG_THIS_INVALID_EXCLUDE_ERROR"


def test_verify_exclude_rejects_unknown_name() -> None:
    with pytest.raises(ParamError) as info:
        _verify(plain, ("pasword",))

    assert info.value.error_name == "LOG_THIS_UNKNOWN_EXCLUDE_NAME_ERROR"
    assert info.value.value == ("pasword",)


def test_verify_exclude_allows_unknown_name_with_var_keyword() -> None:
    assert _verify(with_kwargs, ("password",)) == frozenset({"password"})


def test_verify_exclude_still_checks_shape_with_var_keyword() -> None:
    with pytest.raises(ParamError):
        _verify(with_kwargs, "password")
