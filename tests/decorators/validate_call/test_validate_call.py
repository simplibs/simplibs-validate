import pickle
import inspect
from collections.abc import Iterable
from typing import Any, Callable

import pytest

# Tested decorator and exceptions
from simplibs.exception import ParamError, ValidationError
from simplibs.rules import HasLength, greater_than
from simplibs.validate.decorators.validate_call.validate_call import validate_call


# ============================================================================
# Synchronous Functions Testing
# ============================================================================

def test_validate_call_bare_decorator_success() -> None:
    @validate_call
    def add(a: int, b: int) -> int:
        return a + b

    assert add(2, 3) == 5


def test_validate_call_bare_decorator_failure() -> None:
    @validate_call
    def add(a: int, b: int) -> int:
        return a + b

    with pytest.raises(ValidationError):
        add(2, "3")


def test_validate_call_with_check_filter() -> None:
    @validate_call(check=("a",))
    def process(a: int, b: str) -> str:
        return f"{a}-{b}"

    # 'a' is validated (int), 'b' is ignored even though it receives invalid type
    assert process(10, 123) == "10-123"

    with pytest.raises(ValidationError):
        process("invalid", "ok")


def test_validate_call_with_overrides() -> None:
    @validate_call(overrides={"b": greater_than(0)})
    def divide(a: int, b) -> float:
        return a / b

    assert divide(10, 2) == 5.0

    with pytest.raises(ValidationError):
        divide(10, -1)


def test_validate_call_sync_return_validation_success() -> None:
    @validate_call(check_return=True)
    def greet(name: str) -> str:
        return f"Hello, {name}"

    assert greet("Alice") == "Hello, Alice"


def test_validate_call_sync_return_validation_failure() -> None:
    @validate_call(check_return=True)
    def bad_calculator(a: int) -> int:
        return "not an int"  # Type violation

    with pytest.raises(ValidationError):
        bad_calculator(5)


def test_validate_call_check_return_missing_annotation_raises() -> None:
    with pytest.raises(ParamError) as exc_info:

        @validate_call(check_return=True)
        def no_return_annotation(a: int):
            return a

    assert exc_info.value.error_name == "VALIDATE_CALL_NO_RULE_FOR_RETURN_ERROR"


def test_validate_call_per_call_bypass_switch() -> None:
    @validate_call
    def process(data: int, *, _validate_call: bool = True) -> int:
        return data

    # Normal execution with validation
    assert process(10) == 10
    with pytest.raises(ValidationError):
        process("not_an_int")

    # Opt-out bypassing validation
    assert process("not_an_int", _validate_call=False) == "not_an_int"


# ============================================================================
# Asynchronous Functions Testing
# ============================================================================

@pytest.mark.asyncio
async def test_validate_call_async_success() -> None:
    @validate_call
    async def async_add(a: int, b: int) -> int:
        return a + b

    result = await async_add(5, 5)
    assert result == 10


@pytest.mark.asyncio
async def test_validate_call_async_param_failure() -> None:
    @validate_call
    async def async_add(a: int, b: int) -> int:
        return a + b

    with pytest.raises(ValidationError):
        await async_add("invalid", 5)


@pytest.mark.asyncio
async def test_validate_call_async_return_validation() -> None:
    @validate_call(check_return=True)
    async def async_fetch(valid: bool) -> str:
        if valid:
            return "data"
        return 12345

    assert await async_fetch(True) == "data"

    with pytest.raises(ValidationError):
        await async_fetch(False)


@pytest.mark.asyncio
async def test_validate_call_async_bypass_switch() -> None:
    @validate_call
    async def async_process(data: int, *, _validate_call: bool = True) -> int:
        return data

    assert await async_process(10) == 10
    assert await async_process("not_an_int", _validate_call=False) == "not_an_int"


def test_validate_call_prevents_double_wrapping() -> None:
    @validate_call
    @validate_call
    def add(a: int, b: int) -> int:
        return a + b

    # Funkce by měla bez problémů projít a neprovádět zdvojené vnitřní operace
    assert add(2, 3) == 5
    with pytest.raises(ValidationError):
        add(2, "3")

    # Ověříme, že wrapper má nastavený marker
    assert getattr(add, "_is_validate_call_wrapper", False) is add


def test_validate_call_validates_default_arguments() -> None:
    @validate_call
    def func_with_bad_default(a: int = "invalid_default") -> str:
        return str(a)

    # Volání bez argumentů musí selhat na validaci výchozí hodnoty
    with pytest.raises(ValidationError):
        func_with_bad_default()


# ============================================================================
# Variadic parameters (*args / **kwargs)
# ============================================================================

def test_validate_call_var_positional_success() -> None:
    @validate_call
    def total(*numbers: int) -> int:
        return sum(numbers)

    assert total(1, 2, 3) == 6


def test_validate_call_var_positional_empty() -> None:
    @validate_call
    def total(*numbers: int) -> int:
        return sum(numbers)

    assert total() == 0


def test_validate_call_var_positional_failure() -> None:
    @validate_call
    def total(*numbers: int) -> int:
        return sum(numbers)

    with pytest.raises(ValidationError):
        total(1, "2", 3)


def test_validate_call_var_positional_union_annotation() -> None:
    @validate_call
    def count(*param_sources: inspect.Parameter | Callable) -> int:
        return len(param_sources)

    parameter = inspect.Parameter("x", inspect.Parameter.POSITIONAL_ONLY)
    assert count(len, parameter) == 2

    with pytest.raises(ValidationError):
        count(len, 5)


def test_validate_call_var_positional_mixed_with_regular_parameters() -> None:
    @validate_call
    def join(sep: str, *parts: str) -> str:
        return sep.join(parts)

    assert join("-", "a", "b") == "a-b"

    with pytest.raises(ValidationError):
        join(1, "a")  # regular parameter fails

    with pytest.raises(ValidationError):
        join("-", "a", 2)  # variadic item fails


def test_validate_call_var_keyword_success() -> None:
    @validate_call
    def collect(**options: int) -> dict:
        return options

    assert collect(a=1, b=2) == {"a": 1, "b": 2}
    assert collect() == {}


def test_validate_call_var_keyword_failure() -> None:
    @validate_call
    def collect(**options: int) -> dict:
        return options

    with pytest.raises(ValidationError):
        collect(a=1, b="2")


def test_validate_call_var_positional_override_sees_whole_tuple() -> None:
    @validate_call(overrides={"numbers": HasLength(min_length=1)})
    def total(*numbers: int) -> int:
        return sum(numbers)

    assert total(1, 2) == 3

    with pytest.raises(ValidationError):
        total()  # empty tuple violates the override

    with pytest.raises(ValidationError):
        total("x")  # annotation still applies to each item


def test_validate_call_unannotated_variadic_parameters_are_skipped() -> None:
    @validate_call
    def loose(a: int, *args, **kwargs) -> tuple:
        return a, args, kwargs

    assert loose(1, "x", 2.5, k="v") == (1, ("x", 2.5), {"k": "v"})


def test_validate_call_check_filter_can_select_variadic_parameter() -> None:
    @validate_call(check=("numbers",))
    def process(label: str, *numbers: int) -> int:
        return sum(numbers)

    assert process(123, 1, 2) == 3  # 'label' is not checked

    with pytest.raises(ValidationError):
        process("ok", 1, "2")


def test_validate_call_var_positional_bypass_switch() -> None:
    @validate_call
    def total(*numbers: int, _validate_call: bool = True) -> tuple:
        return numbers

    assert total("x", _validate_call=False) == ("x",)

    with pytest.raises(ValidationError):
        total("x")


@pytest.mark.asyncio
async def test_validate_call_async_var_positional() -> None:
    @validate_call
    async def total(*numbers: int) -> int:
        return sum(numbers)

    assert await total(1, 2) == 3

    with pytest.raises(ValidationError):
        await total(1, "2")


@pytest.mark.asyncio
async def test_validate_call_async_var_keyword() -> None:
    @validate_call
    async def collect(**options: int) -> dict:
        return options

    assert await collect(a=1) == {"a": 1}

    with pytest.raises(ValidationError):
        await collect(a="1")


# ============================================================================
# Iterable[T] — default behavior (iterators are rejected)
# ============================================================================

def test_validate_call_iterable_rejects_one_shot_iterator_by_default() -> None:
    @validate_call
    def total(items: Iterable[int]) -> int:
        return sum(items)

    with pytest.raises(ValidationError):
        total(x for x in range(3))


def test_validate_call_iterable_accepts_reiterable_collections_by_default() -> None:
    @validate_call
    def total(items: Iterable[int]) -> int:
        return sum(items)

    assert total([1, 2]) == 3
    assert total((1, 2)) == 3
    assert total({1, 2}) == 3
    assert total(range(3)) == 3


def test_validate_call_bare_iterable_accepts_iterator_by_default() -> None:
    @validate_call
    def first(items: Iterable) -> int:
        return next(iter(items))

    iterator = iter([7, 8])
    assert first(iterator) == 7
    assert next(iterator) == 8  # nothing was consumed by validation


# ============================================================================
# materialize_iterators=True
# ============================================================================

def test_validate_call_materialize_iterators_function_receives_tuple() -> None:
    @validate_call(materialize_iterators=True)
    def collect(items: Iterable[int]) -> object:
        return items

    assert collect(x for x in range(3)) == (0, 1, 2)
    assert isinstance(collect(iter([1])), tuple)


def test_validate_call_materialize_iterators_result_is_reiterable() -> None:
    @validate_call(materialize_iterators=True)
    def twice(items: Iterable[int]) -> int:
        return sum(items) + sum(items)

    assert twice(x for x in range(4)) == 12


def test_validate_call_materialize_iterators_keyword_argument() -> None:
    @validate_call(materialize_iterators=True)
    def collect(*, items: Iterable[int]) -> object:
        return items

    assert collect(items=iter([1, 2])) == (1, 2)


def test_validate_call_materialize_iterators_validates_items() -> None:
    @validate_call(materialize_iterators=True)
    def total(items: Iterable[int]) -> int:
        return sum(items)

    with pytest.raises(ValidationError):
        total(x for x in [1, "2"])


def test_validate_call_materialize_iterators_keeps_defaults_working() -> None:
    @validate_call(materialize_iterators=True)
    def total(items: Iterable[int], bonus: int = 5) -> int:
        return sum(items) + bonus

    assert total(iter([1, 2])) == 8
    assert total(iter([1, 2]), 10) == 13
    assert total(iter([1, 2]), bonus=1) == 4


def test_validate_call_materialize_iterators_optional_annotation() -> None:
    @validate_call(materialize_iterators=True)
    def collect(items: Iterable[int] | None = None) -> object:
        return items

    assert collect(iter([1, 2])) == (1, 2)
    assert collect(None) is None
    assert collect() is None


def test_validate_call_materialize_iterators_keeps_collections_untouched() -> None:
    @validate_call(materialize_iterators=True)
    def collect(items: Iterable[int]) -> object:
        return items

    data = [1, 2, 3]
    assert collect(data) is data


def test_validate_call_materialize_iterators_leaves_bare_iterable_lazy() -> None:
    @validate_call(materialize_iterators=True)
    def pair(typed: Iterable[int], lazy: Iterable) -> tuple:
        return typed, lazy

    lazy = iter([1, 2])
    typed_result, lazy_result = pair(iter([3]), lazy)

    assert typed_result == (3,)
    assert lazy_result is lazy


def test_validate_call_materialize_iterators_bypass_switch_passes_through() -> None:
    @validate_call(materialize_iterators=True)
    def collect(items: Iterable[int], *, _validate_call: bool = True) -> object:
        return items

    iterator = iter([1, 2])
    assert collect(iterator, _validate_call=False) is iterator


def test_validate_call_materialize_iterators_with_return_validation() -> None:
    @validate_call(materialize_iterators=True, check_return=True)
    def total(items: Iterable[int]) -> int:
        return sum(items)

    assert total(x for x in range(4)) == 6


def test_validate_call_materialize_iterators_with_check_filter() -> None:
    @validate_call(materialize_iterators=True, check=("items",))
    def total(items: Iterable[int], other: str) -> int:
        return sum(items)

    assert total(iter([1, 2]), 123) == 3  # 'other' is not checked


@pytest.mark.asyncio
async def test_validate_call_materialize_iterators_async() -> None:
    @validate_call(materialize_iterators=True)
    async def collect(items: Iterable[int]) -> object:
        return items

    assert await collect(iter([1, 2])) == (1, 2)

    with pytest.raises(ValidationError):
        await collect(iter(["x"]))


def test_validate_call_materialize_iterators_without_flag_each_call_is_independent() -> None:
    @validate_call(materialize_iterators=True)
    def with_flag(items: Iterable[int]) -> object:
        return items

    @validate_call
    def without_flag(items: Iterable[int]) -> object:
        return items

    assert with_flag(iter([1])) == (1,)

    with pytest.raises(ValidationError):
        without_flag(iter([1]))


# ============================================================================
# materialize_iterators=True — decoration-time guard
# ============================================================================

def test_validate_call_materialize_iterators_without_iterable_parameter_raises() -> None:
    with pytest.raises(ParamError) as exc_info:

        @validate_call(materialize_iterators=True)
        def plain(a: int) -> int:
            return a

    assert exc_info.value.error_name == "VALIDATE_CALL_NO_ITERABLE_PARAM_ERROR"


def test_validate_call_materialize_iterators_with_only_bare_iterable_raises() -> None:
    with pytest.raises(ParamError) as exc_info:

        @validate_call(materialize_iterators=True)
        def lazy(items: Iterable) -> None:
            return None

    assert exc_info.value.error_name == "VALIDATE_CALL_NO_ITERABLE_PARAM_ERROR"


def test_validate_call_materialize_iterators_excluded_by_check_raises() -> None:
    with pytest.raises(ParamError) as exc_info:

        @validate_call(materialize_iterators=True, check=("k",))
        def total(items: Iterable[int], k: int) -> int:
            return k

    assert exc_info.value.error_name == "VALIDATE_CALL_NO_ITERABLE_PARAM_ERROR"


def test_validate_call_materialize_iterators_variadic_iterable_raises() -> None:
    with pytest.raises(ParamError) as exc_info:

        @validate_call(materialize_iterators=True)
        def gather(*groups: Iterable[int]) -> int:
            return 0

    assert exc_info.value.error_name == "VALIDATE_CALL_NO_ITERABLE_PARAM_ERROR"


# ============================================================================
# Parameters whose default is `inspect.Parameter.empty`
# ============================================================================

def test_validate_call_empty_default_can_be_omitted() -> None:
    @validate_call
    def build(name: str, *, annotation: Any = inspect.Parameter.empty) -> tuple:
        return (name, annotation)

    assert build("x") == ("x", inspect.Parameter.empty)


def test_validate_call_empty_default_can_be_given() -> None:
    @validate_call
    def build(name: str, *, annotation: Any = inspect.Parameter.empty) -> tuple:
        return (name, annotation)

    assert build("x", annotation=int) == ("x", int)


def test_validate_call_empty_default_positional_parameter_can_be_omitted() -> None:
    @validate_call
    def build(name: str, annotation: Any = inspect.Parameter.empty) -> tuple:
        return (name, annotation)

    assert build("x") == ("x", inspect.Parameter.empty)
    assert build("x", int) == ("x", int)


def test_validate_call_signature_empty_default_can_be_omitted() -> None:
    @validate_call
    def compose(parameters: list, return_annotation: Any = inspect.Signature.empty) -> tuple:
        return (parameters, return_annotation)

    assert compose([]) == ([], inspect.Signature.empty)


def test_validate_call_empty_default_omitted_parameter_is_not_validated() -> None:
    @validate_call
    def read(value: int = inspect.Parameter.empty) -> object:
        return value

    assert read() is inspect.Parameter.empty


def test_validate_call_empty_default_given_value_is_still_validated() -> None:
    @validate_call
    def read(value: int = inspect.Parameter.empty) -> object:
        return value

    assert read(3) == 3

    with pytest.raises(ValidationError):
        read("x")


def test_validate_call_empty_default_other_parameters_are_still_validated() -> None:
    @validate_call
    def build(name: str, *, annotation: Any = inspect.Parameter.empty) -> tuple:
        return (name, annotation)

    with pytest.raises(ValidationError):
        build(1)


def test_validate_call_empty_default_bypass_switch() -> None:
    @validate_call
    def build(
        name: str,
        *,
        annotation: Any = inspect.Parameter.empty,
        _validate_call: bool = True,
    ) -> tuple:
        return (name, annotation)

    assert build(1, _validate_call=False) == (1, inspect.Parameter.empty)

    with pytest.raises(ValidationError):
        build(1)


@pytest.mark.asyncio
async def test_validate_call_empty_default_async() -> None:
    @validate_call
    async def build(name: str, *, annotation: Any = inspect.Parameter.empty) -> tuple:
        return (name, annotation)

    assert await build("x") == ("x", inspect.Parameter.empty)

    with pytest.raises(ValidationError):
        await build(1)


# ============================================================================
# Binding errors that must stay TypeErrors (partial binding)
# ============================================================================

def test_validate_call_missing_required_argument_is_still_a_type_error() -> None:
    @validate_call
    def add(a: int, b: int) -> int:
        return a + b

    with pytest.raises(TypeError, match="'b'"):
        add(1)


def test_validate_call_too_many_arguments_is_still_a_type_error() -> None:
    @validate_call
    def add(a: int, b: int) -> int:
        return a + b

    with pytest.raises(TypeError):
        add(1, 2, 3)


def test_validate_call_unknown_keyword_is_still_a_type_error() -> None:
    @validate_call
    def add(a: int, b: int) -> int:
        return a + b

    with pytest.raises(TypeError, match="'c'"):
        add(1, 2, c=3)


@pytest.mark.asyncio
async def test_validate_call_async_missing_required_argument_is_still_a_type_error() -> None:
    @validate_call
    async def add(a: int, b: int) -> int:
        return a + b

    with pytest.raises(TypeError, match="'b'"):
        await add(1)


# ============================================================================
# materialize_iterators=True together with `empty` defaults
# ============================================================================

def test_validate_call_materialize_iterators_with_omitted_empty_default() -> None:
    @validate_call(materialize_iterators=True)
    def collect(items: Iterable[int], *, annotation: Any = inspect.Parameter.empty) -> tuple:
        return (items, annotation)

    assert collect(iter([1, 2])) == ((1, 2), inspect.Parameter.empty)


def test_validate_call_materialize_iterators_with_empty_default_gap() -> None:
    @validate_call(materialize_iterators=True)
    def collect(
        items: Iterable[int],
        marker: Any = inspect.Parameter.empty,
        limit: int = 5,
    ) -> tuple:
        return (items, marker, limit)

    assert collect(iter([1, 2])) == ((1, 2), inspect.Parameter.empty, 5)


# ============================================================================
# Input checks of the decorator's own options
# ============================================================================

def _sample(name: str, age: int = 0) -> str:
    return name


@pytest.mark.parametrize(
    ("options", "error_name"),
    [
        ({"check": ("nmae",)}, "DECORATOR_UNKNOWN_PARAMETER_ERROR"),
        ({"overrides": {"nmae": lambda v: True}}, "DECORATOR_UNKNOWN_PARAMETER_ERROR"),
        ({"check": ("name",), "overrides": {"age": lambda v: True}}, "DECORATOR_OVERRIDE_EXCLUDED_ERROR"),
        ({"check": "name"}, "DECORATOR_INVALID_CHECK_ERROR"),
        ({"overrides": [1]}, "DECORATOR_INVALID_OVERRIDES_ERROR"),
        ({"overrides": {"name": 5}}, "DECORATOR_INVALID_OVERRIDES_ERROR"),
        ({"check_return": "yes"}, "VALIDATE_CALL_INVALID_FLAG_ERROR"),
        ({"materialize_iterators": 1}, "VALIDATE_CALL_INVALID_FLAG_ERROR"),
    ],
)
def test_validate_call_rejects_wrong_options_at_decoration(options: Any, error_name: Any) -> None:
    with pytest.raises(ParamError) as info:
        validate_call(_sample, **options)

    assert info.value.error_name == error_name


def test_validate_call_flag_error_is_raised_before_the_function_is_known() -> None:
    with pytest.raises(ParamError) as info:
        validate_call(check_return="yes")

    assert info.value.error_name == "VALIDATE_CALL_INVALID_FLAG_ERROR"


@pytest.mark.parametrize("value", [42, "check", ("name",), 3.5])
def test_validate_call_rejects_non_callable(value: Any) -> None:
    with pytest.raises(ParamError) as info:
        validate_call(value)

    assert info.value.error_name == "VALIDATE_CALL_NOT_CALLABLE_ERROR"


@pytest.mark.parametrize("check", [("name",), ["name"], {"name"}, frozenset({"name"}), ()])
def test_validate_call_accepts_any_collection_of_names_in_check(check: Any) -> None:
    wrapped = validate_call(_sample, check=check)

    assert wrapped("x") == "x"


def test_validate_call_valid_options_still_validate() -> None:
    @validate_call(check=("age",), overrides={"age": greater_than(0)})
    def person(name: str, age: int) -> str:
        return name

    assert person(1, 5) == 1  # `name` is unchecked
    with pytest.raises(ValidationError):
        person("x", 0)


def test_validate_call_check_return_none_annotation() -> None:
    @validate_call(check_return=True)
    def ok() -> None:
        return None

    @validate_call(check_return=True)
    def bad() -> None:
        return 1

    assert ok() is None
    with pytest.raises(ValidationError):
        bad()


# ============================================================================
# Foreign decorators survive re-decoration
# ============================================================================

def test_validate_call_keeps_a_foreign_decorator_between_two_layers() -> None:
    import functools

    calls: list[int] = []

    def foreign(func):
        @functools.wraps(func)
        def inner(*args, **kwargs):
            calls.append(1)
            return func(*args, **kwargs)
        return inner

    @validate_call
    def double(x: int) -> int:
        return x * 2

    again = validate_call(foreign(double))

    assert again(2) == 4
    assert calls == [1]
    with pytest.raises(ValidationError):
        again("a")


def test_validate_call_wrapper_marker_points_at_itself() -> None:
    @validate_call
    def sync(x: int) -> int:
        return x

    @validate_call
    async def asynchronous(x: int) -> int:
        return x

    assert sync._is_validate_call_wrapper is sync
    assert asynchronous._is_validate_call_wrapper is asynchronous


# --- exception= ---------------------------------------------------------------


class _LibraryError(Exception):
    pass


class _SecondError(Exception):
    pass


@pytest.mark.parametrize("exception", [_LibraryError, (_LibraryError, _SecondError)])
def test_validate_call_exception_marks_argument_and_return_errors(exception) -> None:
    @validate_call(check_return=True, exception=exception)
    def echo(x: int) -> str:
        return x

    for bad in ("1", 1):
        with pytest.raises(_LibraryError) as info:
            echo(bad)
        assert isinstance(info.value, TypeError)
        classes = exception if isinstance(exception, tuple) else (exception,)
        assert all(isinstance(info.value, cls) for cls in classes)


async def test_validate_call_exception_marks_errors_of_async_functions() -> None:
    @validate_call(check_return=True, exception=_LibraryError)
    async def echo(x: int) -> str:
        return x

    for bad in ("1", 1):
        with pytest.raises(_LibraryError):
            await echo(bad)


def test_validate_call_exception_does_not_touch_errors_of_the_function() -> None:
    @validate_call(exception=_LibraryError)
    def fail(x: int) -> None:
        raise KeyError(x)

    with pytest.raises(KeyError) as info:
        fail(1)

    assert not isinstance(info.value, _LibraryError)


def test_validate_call_reapplied_without_exception_drops_the_marker() -> None:
    @validate_call(exception=_LibraryError)
    def f(x: int) -> None:
        pass

    with pytest.raises(TypeError) as info:
        validate_call(f)("1")

    assert not isinstance(info.value, _LibraryError)


def test_validate_call_exception_is_checked_when_applied() -> None:
    with pytest.raises(ParamError) as info:
        validate_call(exception="nope")

    assert info.value.error_name == "DECORATOR_INVALID_EXCEPTION_ERROR"


async def test_validate_call_without_exception_adds_no_marker() -> None:
    @validate_call(check_return=True)
    async def echo(x: int) -> str:
        return x

    for bad in ("1", 1):
        with pytest.raises(TypeError) as info:
            await echo(bad)
        assert not isinstance(info.value, _LibraryError)


def test_validate_call_marked_error_survives_pickle() -> None:
    @validate_call(exception=_LibraryError)
    def f(x: int) -> None:
        pass

    with pytest.raises(_LibraryError) as info:
        f("1")

    restored = pickle.loads(pickle.dumps(info.value))
    assert isinstance(restored, _LibraryError)
    assert isinstance(restored, TypeError)
    assert restored.error_name == info.value.error_name


def test_validate_call_exception_keeps_the_outer_context() -> None:
    @validate_call(exception=_LibraryError)
    def f(x: int) -> None:
        pass

    with pytest.raises(_LibraryError) as info:
        try:
            raise KeyError("outer")
        except KeyError:
            f("1")

    assert isinstance(info.value.__context__, KeyError)
    assert not info.value.__suppress_context__
