import pytest
from simplibs.validate.decorators.log_this._helpers import get_context_info


def sample_function() -> None:
    pass


class CallableObject:
    def __call__(self) -> None:
        pass


def test_get_context_info_standard_function() -> None:
    info = get_context_info(sample_function)
    assert info["name"] == sample_function.__qualname__
    assert info["module"] == sample_function.__module__


def test_get_context_info_lambda() -> None:
    lambda_fn = lambda x: x
    info = get_context_info(lambda_fn)
    assert "<lambda>" in info["name"]
    assert info["module"] == sample_fn.__module__ if (sample_fn := lambda_fn) else True


def test_get_context_info_callable_object_without_attributes() -> None:
    obj = CallableObject()
    info = get_context_info(obj)
    assert info["name"] == "callable"
    assert info["module"] == obj.__module__


def test_get_context_info_missing_module() -> None:
    func = lambda: None
    object.__setattr__(func, "__module__", None)

    info = get_context_info(func)
    assert info["module"] is None