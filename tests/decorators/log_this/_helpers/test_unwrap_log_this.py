import pytest
from typing import Callable, Any

# Tested function
from simplibs.validate.decorators.log_this._helpers.unwrap_log_this import (
    unwrap_log_this,
)


def base_function() -> str:
    return "original"


def test_unwrap_log_this_no_wrapper() -> None:
    assert unwrap_log_this(base_function) is base_function


def test_unwrap_log_this_single_layer() -> None:
    def wrapper():
        pass

    wrapper._is_log_this_wrapper = True
    wrapper.__wrapped__ = base_function

    assert unwrap_log_this(wrapper) is base_function


def test_unwrap_log_this_multiple_layers() -> None:
    def inner_wrapper():
        pass
    inner_wrapper._is_log_this_wrapper = True
    inner_wrapper.__wrapped__ = base_function

    def outer_wrapper():
        pass
    outer_wrapper._is_log_this_wrapper = True
    outer_wrapper.__wrapped__ = inner_wrapper

    assert unwrap_log_this(outer_wrapper) is base_function


def test_unwrap_log_this_stops_at_foreign_wrapper() -> None:
    def standard_decorator():
        pass
    # Foreign decorator without _is_log_this_wrapper attribute
    standard_decorator.__wrapped__ = base_function

    def log_wrapper():
        pass
    log_wrapper._is_log_this_wrapper = True
    log_wrapper.__wrapped__ = standard_decorator

    # Unwrapping must stop at 'standard_decorator' and preserve it
    assert unwrap_log_this(log_wrapper) is standard_decorator


def test_unwrap_log_this_missing_wrapped_attribute_safely_breaks() -> None:
    def broken_wrapper():
        pass

    broken_wrapper._is_log_this_wrapper = True
    # Intentionally missing __wrapped__ attribute

    # Should safely terminate loop and return the wrapper itself
    assert unwrap_log_this(broken_wrapper) is broken_wrapper


def test_unwrap_log_this_self_referencing_marker() -> None:
    def wrapper():
        pass

    wrapper._is_log_this_wrapper = wrapper
    wrapper.__wrapped__ = base_function

    assert unwrap_log_this(wrapper) is base_function


def test_unwrap_log_this_keeps_a_copied_marker() -> None:
    import functools

    def real_layer():
        pass

    real_layer._is_log_this_wrapper = real_layer
    real_layer.__wrapped__ = base_function

    @functools.wraps(real_layer)
    def foreign():
        pass

    assert foreign._is_log_this_wrapper is real_layer
    assert unwrap_log_this(foreign) is foreign


def test_unwrap_log_this_keeps_a_method_bound() -> None:
    from simplibs.validate import log_this

    class Sample:
        @log_this
        def method(self, data: int) -> int:
            return data

    obj = Sample()
    result = unwrap_log_this(obj.method)

    assert result.__self__ is obj
    assert result.__func__ is Sample.method.__wrapped__


def test_unwrap_log_this_returns_the_very_method_without_layers() -> None:
    class Sample:
        def method(self) -> None:
            pass

    bound = Sample().method

    assert unwrap_log_this(bound) is bound
