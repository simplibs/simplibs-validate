import asyncio
import functools
import logging

import pytest

from simplibs.validate import (
    get_call_decorator_settings,
    log_this,
    unwrap_call_decorators,
    validate_call,
)


def plain(data: int, password: str = "x") -> int:
    return data


def positive(value: int) -> bool:
    return value > 0


def foreign(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)

    return wrapper


def test_no_layers() -> None:
    assert get_call_decorator_settings(plain) == (None, None)


def test_default_options_differ_from_no_layer() -> None:
    settings = get_call_decorator_settings(validate_call(plain))
    assert settings.validate_call == {
        "check": None, "overrides": None, "check_return": False,
        "materialize_iterators": False, "exception": None,
    }
    assert settings.log_this is None


@pytest.mark.parametrize("log_outside", [True, False])
def test_both_kinds_in_any_order(log_outside: bool) -> None:
    logger = logging.getLogger("settings-test")
    options = {"exclude": ["password"], "logger": logger, "max_items": 3}
    if log_outside:
        func = log_this(validate_call(plain, check=["data"], exception=KeyError), **options)
    else:
        func = validate_call(log_this(plain, **options), check=["data"], exception=KeyError)
    settings = get_call_decorator_settings(func)
    assert settings.validate_call["check"] == ("data",)
    assert settings.validate_call["exception"] is KeyError
    assert settings.log_this["exclude"] == ("password",)
    assert settings.log_this["logger"] is logger
    assert settings.log_this["max_items"] == 3


def test_the_outermost_layer_of_a_kind_wins() -> None:
    inner = validate_call(plain, exception=KeyError)
    func = validate_call(log_this(inner), exception=LookupError)
    assert get_call_decorator_settings(func).validate_call["exception"] is LookupError


@pytest.mark.parametrize("decorator", [validate_call, log_this])
def test_a_foreign_decorator_is_a_boundary(decorator) -> None:
    assert get_call_decorator_settings(foreign(decorator(plain))) == (None, None)


def test_bound_method() -> None:
    class Sample:
        @log_this(log_result=False)
        @validate_call(check=("data",))
        def method(self, data: int) -> int:
            return data

    settings = get_call_decorator_settings(Sample().method)
    assert settings.validate_call["check"] == ("data",)
    assert settings.log_this["log_result"] is False


def test_async_function() -> None:
    async def fetch(data: int) -> int:
        return data

    func = log_this(validate_call(fetch, check_return=True), level=20)
    settings = get_call_decorator_settings(func)
    assert settings.validate_call["check_return"] is True
    assert settings.log_this["level"] == 20
    assert asyncio.run(func(1)) == 1


def test_rebuilding_keeps_validation_and_masking(caplog) -> None:
    original = validate_call(log_this(plain, exclude=("password",)), overrides={"data": positive}, exception=KeyError)
    settings = get_call_decorator_settings(original)
    rebuilt = log_this(
        validate_call(unwrap_call_decorators(original), **settings.validate_call), **settings.log_this
    )
    caplog.set_level(logging.DEBUG)
    with pytest.raises(KeyError):
        rebuilt(-5, password="secret")
    assert rebuilt(5, password="secret") == 5
    assert "secret" not in caplog.text


def test_later_changes_do_not_reach_the_layer() -> None:
    overrides = {"data": positive}
    func = validate_call(plain, overrides=overrides)
    overrides.clear()
    get_call_decorator_settings(func).validate_call["overrides"].clear()
    assert get_call_decorator_settings(func).validate_call["overrides"] == {"data": positive}
