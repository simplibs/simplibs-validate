from typing import Any
import inspect

import pytest

# Tested helper
from simplibs.validate.decorators.validate_call._helpers.resolve_parameter_annotation import (
    resolve_parameter_annotation,
)


def _param(func, name: str) -> inspect.Parameter:
    """Return one parameter of the given function."""
    return inspect.signature(func).parameters[name]


def regular(a: int, b: int | str, /, c: float, *, d: list[int]): ...
def variadic(*args: int, **kwargs: str): ...
def variadic_union(*args: int | str, **kwargs: int | None): ...
def variadic_generic(*args: list[int], **kwargs: dict[str, int]): ...


# ============================================================================
# Regular parameters stay untouched
# ============================================================================

@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("a", int),            # positional-only
        ("b", int | str),      # positional-only, union
        ("c", float),          # positional-or-keyword
        ("d", list[int]),      # keyword-only
    ],
)
def test_resolve_parameter_annotation_regular_parameter_is_unchanged(name: Any, expected: Any) -> None:
    assert resolve_parameter_annotation(_param(regular, name)) == expected


# ============================================================================
# Variadic parameters
# ============================================================================

def test_resolve_parameter_annotation_var_positional() -> None:
    assert resolve_parameter_annotation(_param(variadic, "args")) == tuple[int, ...]


def test_resolve_parameter_annotation_var_keyword() -> None:
    assert resolve_parameter_annotation(_param(variadic, "kwargs")) == dict[str, str]


def test_resolve_parameter_annotation_var_positional_union() -> None:
    assert resolve_parameter_annotation(_param(variadic_union, "args")) == tuple[int | str, ...]


def test_resolve_parameter_annotation_var_keyword_union() -> None:
    assert resolve_parameter_annotation(_param(variadic_union, "kwargs")) == dict[str, int | None]


def test_resolve_parameter_annotation_var_positional_generic_item() -> None:
    assert resolve_parameter_annotation(_param(variadic_generic, "args")) == tuple[list[int], ...]


def test_resolve_parameter_annotation_var_keyword_generic_item() -> None:
    assert resolve_parameter_annotation(_param(variadic_generic, "kwargs")) == dict[str, dict[str, int]]


# ============================================================================
# InitVar[T] -> T
# ============================================================================

def test_resolve_parameter_annotation_initvar_is_unwrapped() -> None:
    from dataclasses import InitVar

    def func(scale: InitVar[int], labels: InitVar[list[str]]): ...

    assert resolve_parameter_annotation(_param(func, "scale")) is int
    assert resolve_parameter_annotation(_param(func, "labels")) == list[str]


def test_resolve_parameter_annotation_initvar_keeps_annotated_metadata() -> None:
    from dataclasses import InitVar
    from typing import Annotated

    def func(scale: InitVar[Annotated[int, "meta"]]): ...

    assert resolve_parameter_annotation(_param(func, "scale")) == Annotated[int, "meta"]
