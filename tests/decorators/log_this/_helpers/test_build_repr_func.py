import logging
from collections import deque
from pathlib import PurePosixPath
import pytest

from simplibs.exception import ParamError
from simplibs.validate.decorators.log_this._helpers import build_repr_func


class _BrokenRepr:
    def __repr__(self) -> str:
        raise RuntimeError("repr is broken")


class _CountingRepr:
    """Counts how many times its repr is actually built."""
    calls = 0

    def __repr__(self) -> str:
        type(self).calls += 1
        return "item"


# ============================================================================
# max_items=None — plain, safe repr
# ============================================================================

def test_none_returns_plain_repr() -> None:
    repr_func = build_repr_func(None)
    big = list(range(1000))

    assert repr_func([1, 2, 3]) == "[1, 2, 3]"
    assert repr_func(big) == repr(big)


def test_none_survives_broken_repr() -> None:
    repr_func = build_repr_func(None)

    assert repr_func(_BrokenRepr()) == "<_BrokenRepr (repr failed)>"


# ============================================================================
# Validation of max_items
# ============================================================================

@pytest.mark.parametrize("invalid", [0, -1, True, False, "3", 2.5])
def test_invalid_max_items_raises(invalid: object) -> None:
    with pytest.raises(ParamError):
        build_repr_func(invalid)  # type: ignore[arg-type]


# ============================================================================
# Containers
# ============================================================================

def test_container_within_limit_is_untouched() -> None:
    repr_func = build_repr_func(10)

    assert repr_func([1, 2, 3]) == "[1, 2, 3]"
    assert repr_func(list(range(10))) == repr(list(range(10)))  # exactly at the limit


def test_list_over_limit_is_shortened_with_total() -> None:
    assert build_repr_func(3)(list(range(10))) == "[0, 1, 2, ...] (10 items)"


def test_minimal_limit() -> None:
    assert build_repr_func(1)([1, 2]) == "[1, ...] (2 items)"


def test_tuple_over_limit() -> None:
    assert build_repr_func(2)((1, 2, 3)) == "(1, 2, ...) (3 items)"


def test_deque_over_limit() -> None:
    assert build_repr_func(2)(deque([1, 2, 3])) == "deque([1, 2, ...]) (3 items)"


def test_dict_over_limit_keeps_insertion_order() -> None:
    assert build_repr_func(2)({i: i for i in range(5)}) == "{0: 0, 1: 1, ...} (5 items)"


def test_set_over_limit() -> None:
    result = build_repr_func(3)(set(range(100)))

    assert result.startswith("{")
    assert "..." in result
    assert result.endswith("(100 items)")


def test_frozenset_over_limit() -> None:
    result = build_repr_func(3)(frozenset(range(100)))

    assert result.startswith("frozenset({")
    assert result.endswith("(100 items)")


def test_nested_containers_are_limited_too() -> None:
    result = build_repr_func(2)([[1, 2, 3], [4, 5, 6], [7, 8, 9]])

    assert result == "[[1, 2, ...] (3 items), [4, 5, ...] (3 items), ...] (3 items)"


def test_only_needed_items_are_rendered() -> None:
    _CountingRepr.calls = 0

    build_repr_func(3)([_CountingRepr() for _ in range(1000)])

    assert _CountingRepr.calls == 3


# ============================================================================
# Text and other objects
# ============================================================================

def test_short_values_are_untouched() -> None:
    repr_func = build_repr_func(10)
    path = PurePosixPath("/home/me/project/src/pkg/module.py")

    assert repr_func("hello") == "'hello'"
    assert repr_func(path) == repr(path)


def test_long_string_is_cut() -> None:
    result = build_repr_func(10)("x" * 5000)

    assert len(result) < 300
    assert "..." in result


def test_huge_object_repr_is_cut() -> None:
    class Huge:
        def __repr__(self) -> str:
            return "H" * 5000

    result = build_repr_func(10)(Huge())

    assert len(result) < 300
    assert "..." in result


def test_container_subclass_falls_back_to_character_limit() -> None:
    class MyList(list):
        pass

    result = build_repr_func(3)(MyList(range(5000)))

    assert len(result) < 300


def test_broken_repr_inside_limited_repr() -> None:
    result = build_repr_func(10)(_BrokenRepr())

    assert result.startswith("<_BrokenRepr instance")


# ============================================================================
# General properties
# ============================================================================

def test_repr_func_is_stateless() -> None:
    repr_func = build_repr_func(3)
    data = list(range(10))

    assert repr_func(data) == repr_func(data)
    assert repr_func([1]) == "[1]"


# ============================================================================
# Dicts keep insertion order
# ============================================================================

def test_dict_keeps_insertion_order() -> None:
    repr_func = build_repr_func(10)

    assert repr_func({"z": 1, "a": 2, "m": 3}) == "{'z': 1, 'a': 2, 'm': 3}"


def test_dict_with_mixed_key_types_keeps_insertion_order() -> None:
    repr_func = build_repr_func(10)

    assert repr_func({"b": 1, 2: "x", "a": 3}) == "{'b': 1, 2: 'x', 'a': 3}"


def test_dict_cut_keeps_the_first_inserted_items_and_states_the_total() -> None:
    repr_func = build_repr_func(3)
    big = {key: index for index, key in enumerate("zyxwvu")}

    assert repr_func(big) == "{'z': 0, 'y': 1, 'x': 2, ...} (6 items)"


def test_nested_dict_keeps_insertion_order_too() -> None:
    repr_func = build_repr_func(10)

    assert repr_func({"b": {"y": 1, "x": 2}, "a": 0}) == "{'b': {'y': 1, 'x': 2}, 'a': 0}"


def test_empty_dict_and_depth_limit() -> None:
    repr_func = build_repr_func(10)

    assert repr_func({}) == "{}"

    import reprlib

    deep: dict = {}
    for _ in range(9):
        deep = {"k": deep or 1}
    stdlib = reprlib.Repr()

    assert "{...}" in repr_func(deep)
    assert repr_func(deep) == stdlib.repr(deep)


def test_dict_output_matches_reprlib_when_keys_are_already_sorted() -> None:
    import reprlib

    stdlib = reprlib.Repr()
    stdlib.maxdict = 10
    sample = {"a": 1, "b": [1, 2, 3], "c": {"x": None}}

    assert build_repr_func(10)(sample) == stdlib.repr(sample)


def test_set_is_still_sorted() -> None:
    repr_func = build_repr_func(10)

    assert repr_func({3, 1, 2}) == "{1, 2, 3}"
