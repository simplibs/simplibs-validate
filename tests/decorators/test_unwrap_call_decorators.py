import asyncio
import functools
import inspect
import logging

import pytest

from simplibs.validate import log_this, unwrap_call_decorators, validate_call


def plain(data: int) -> int:
    return data


def foreign(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)

    return wrapper


def bare_foreign(func):
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)

    return wrapper


class Sample:
    def plain_method(self, data: int) -> int:
        return data

    @validate_call
    def validated(self, data: int) -> int:
        return data

    @log_this
    def logged(self, data: int) -> int:
        return data

    @log_this
    @validate_call
    def both(self, data: int) -> int:
        return data

    @validate_call
    @log_this
    def both_reversed(self, data: int) -> int:
        return data

    @foreign
    @validate_call
    def wrapped_by_foreign(self, data: int) -> int:
        return data

    @classmethod
    @log_this
    @validate_call
    def class_method(cls, data: int) -> tuple:
        return cls, data

    @staticmethod
    @validate_call
    def static_method(data: int) -> int:
        return data

    @log_this
    @validate_call
    async def asynchronous(self, data: int) -> int:
        return data


@pytest.mark.parametrize(
    "layers",
    [
        (),
        (validate_call,),
        (log_this,),
        (validate_call, log_this),
        (log_this, validate_call),
        (validate_call, validate_call, log_this, log_this),
        (log_this, validate_call, log_this, validate_call),
    ],
)
def test_every_stack_of_our_layers_is_removed(layers) -> None:
    func = plain
    for layer in layers:
        func = layer(func)

    assert unwrap_call_decorators(func) is plain


@pytest.mark.parametrize("decorator", [foreign, bare_foreign])
def test_a_foreign_decorator_is_a_boundary(decorator) -> None:
    inner = validate_call(log_this(plain))
    middle = decorator(inner)

    assert unwrap_call_decorators(middle) is middle
    assert unwrap_call_decorators(log_this(validate_call(middle))) is middle


@pytest.mark.parametrize("name", ["validated", "logged", "both", "both_reversed"])
def test_a_bound_method_keeps_self(name: str) -> None:
    obj = Sample()
    result = unwrap_call_decorators(getattr(obj, name))

    assert result.__self__ is obj
    assert list(inspect.signature(result).parameters) == ["data"]
    assert result("not checked") == "not checked"
    assert unwrap_call_decorators(result) is result


@pytest.mark.parametrize("name", ["plain_method", "wrapped_by_foreign"])
def test_a_bound_method_with_nothing_to_remove_is_the_very_object(name: str) -> None:
    bound = getattr(Sample(), name)

    assert unwrap_call_decorators(bound) is bound


def test_a_classmethod_keeps_cls() -> None:
    result = unwrap_call_decorators(Sample.class_method)

    assert result.__self__ is Sample
    assert result("x") == (Sample, "x")


def test_a_staticmethod_is_a_plain_function() -> None:
    result = unwrap_call_decorators(Sample.static_method)

    assert not inspect.ismethod(result)
    assert result("x") == "x"


@pytest.mark.parametrize("func", [Sample().asynchronous, validate_call(log_this(Sample().asynchronous))])
def test_async_stays_async(func) -> None:
    result = unwrap_call_decorators(func)

    assert inspect.iscoroutinefunction(result)
    assert asyncio.run(result("x")) == "x"


@pytest.mark.parametrize(
    "method",
    [Sample().validated, Sample.class_method, Sample().asynchronous, Sample().plain_method],
    ids=["validated", "classmethod", "async", "plain"],
)
def test_validate_call_works_on_a_method(method) -> None:
    decorated = validate_call(method)
    result = decorated(1)
    if inspect.iscoroutine(result):
        result = asyncio.run(result)

    assert result in (1, (Sample, 1))
    with pytest.raises(TypeError):
        outcome = decorated("x")
        asyncio.run(outcome)


def test_validate_call_on_a_validated_method_validates_once() -> None:
    decorated = validate_call(Sample().validated)

    # one layer above the bare bound method
    assert inspect.ismethod(decorated.__wrapped__)
    assert not hasattr(decorated.__wrapped__, "__wrapped__")


def test_log_this_on_a_logged_method_logs_once(caplog) -> None:
    decorated = log_this(Sample().logged)

    with caplog.at_level(logging.DEBUG):
        decorated(1)

    assert len(caplog.records) == 2  # one entry and one success record
    assert "self" not in caplog.records[0].getMessage()
