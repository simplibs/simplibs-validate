import pytest
from typing import Callable, Any

# Testovaná funkce
from simplibs.validate.decorators.validate_call._helpers.unwrap_validate_call import (
    unwrap_validate_call,
)


def base_function() -> str:
    return "original"


def test_unwrap_validate_call_no_wrapper() -> None:
    assert unwrap_validate_call(base_function) is base_function


def test_unwrap_validate_call_single_layer() -> None:
    def wrapper():
        pass

    wrapper._is_validate_call_wrapper = True
    wrapper.__wrapped__ = base_function

    assert unwrap_validate_call(wrapper) is base_function


def test_unwrap_validate_call_multiple_layers() -> None:
    def inner_wrapper():
        pass

    inner_wrapper._is_validate_call_wrapper = True
    inner_wrapper.__wrapped__ = base_function

    def outer_wrapper():
        pass

    outer_wrapper._is_validate_call_wrapper = True
    outer_wrapper.__wrapped__ = inner_wrapper

    assert unwrap_validate_call(outer_wrapper) is base_function


def test_unwrap_validate_call_stops_at_foreign_wrapper() -> None:
    def standard_decorator():
        pass

    # Běžný dekorátor bez markeru _is_validate_call_wrapper
    standard_decorator.__wrapped__ = base_function

    def validate_wrapper():
        pass

    validate_wrapper._is_validate_call_wrapper = True
    validate_wrapper.__wrapped__ = standard_decorator

    # Musí se odbalit pouze 'validate_wrapper', 'standard_decorator' se zachová
    assert unwrap_validate_call(validate_wrapper) is standard_decorator


def test_unwrap_validate_call_fallback_to_func() -> None:
    def method_wrapper():
        pass

    method_wrapper._is_validate_call_wrapper = True
    method_wrapper.__func__ = base_function

    assert unwrap_validate_call(method_wrapper) is base_function


def test_unwrap_validate_call_missing_both_attributes_safely_breaks() -> None:
    def broken_wrapper():
        pass

    broken_wrapper._is_validate_call_wrapper = True
    # Záměrně chybí __wrapped__ i __func__

    # Očekáváme bezpečné přerušení cyklu a vrácení samotného (nekompletního) wrapperu
    assert unwrap_validate_call(broken_wrapper) is broken_wrapper


def test_unwrap_validate_call_self_referencing_marker() -> None:
    def wrapper():
        pass

    wrapper._is_validate_call_wrapper = wrapper
    wrapper.__wrapped__ = base_function

    assert unwrap_validate_call(wrapper) is base_function


def test_unwrap_validate_call_keeps_a_copied_marker() -> None:
    import functools

    def real_layer():
        pass

    real_layer._is_validate_call_wrapper = real_layer
    real_layer.__wrapped__ = base_function

    @functools.wraps(real_layer)
    def foreign():
        pass

    # wraps copied the marker, which still points at the inner layer
    assert foreign._is_validate_call_wrapper is real_layer
    assert unwrap_validate_call(foreign) is foreign


def test_unwrap_validate_call_peels_own_layers_below_a_foreign_one() -> None:
    import functools

    def real_layer():
        pass

    real_layer._is_validate_call_wrapper = real_layer
    real_layer.__wrapped__ = base_function

    @functools.wraps(real_layer)
    def foreign():
        pass

    def outer():
        pass

    outer._is_validate_call_wrapper = outer
    outer.__wrapped__ = foreign

    assert unwrap_validate_call(outer) is foreign


def test_unwrap_validate_call_keeps_a_method_bound() -> None:
    from simplibs.validate import validate_call

    class Sample:
        @validate_call
        def method(self, data: int) -> int:
            return data

    obj = Sample()
    result = unwrap_validate_call(obj.method)

    assert result.__self__ is obj
    assert result.__func__ is Sample.method.__wrapped__


def test_unwrap_validate_call_returns_the_very_method_without_layers() -> None:
    class Sample:
        def method(self) -> None:
            pass

    bound = Sample().method

    assert unwrap_validate_call(bound) is bound
