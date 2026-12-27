import inspect
from dataclasses import dataclass
from typing import Any
import pytest
from simplibs.exception import ParamError, ValidationError
from simplibs.validate.decorators.validate_dataclass import validate_dataclass


# ============================================================================
# Basic & Bare Decorator Tests
# ============================================================================

def test_validate_dataclass_bare_success() -> None:
    @validate_dataclass
    @dataclass
    class User:
        name: str
        age: int

    user = User("Alice", 30)
    assert user.name == "Alice"
    assert user.age == 30


def test_validate_dataclass_bare_failure() -> None:
    @validate_dataclass
    @dataclass
    class User:
        name: str
        age: int

    with pytest.raises(ValidationError):
        User("Alice", "thirty")


def test_validate_dataclass_order_check_raises_param_error() -> None:
    with pytest.raises(ParamError) as exc_info:

        @validate_dataclass
        class PlainClass:
            name: str

    assert exc_info.value.error_name == "VALIDATE_DATACLASS_NOT_A_DATACLASS_ERROR"


# ============================================================================
# Check & Overrides Parameter Tests
# ============================================================================

def test_validate_dataclass_with_check_filter() -> None:
    @validate_dataclass(check=("name",))
    @dataclass
    class Config:
        name: str
        port: int

    # 'name' is validated (str), 'port' is ignored even though it receives invalid type
    cfg = Config("production", "8080")
    assert cfg.name == "production"
    assert cfg.port == "8080"

    with pytest.raises(ValidationError):
        Config(12345, 8080)


def test_validate_dataclass_with_overrides() -> None:
    @validate_dataclass(overrides={"age": lambda x: x >= 18})
    @dataclass
    class Account:
        username: str
        age: int

    acc = Account("john_doe", 20)
    assert acc.username == "john_doe"

    with pytest.raises(ValidationError):
        Account("underage", 16)


# ============================================================================
# Frozen Dataclass Behavior Tests
# ============================================================================

def test_validate_dataclass_frozen_dataclass() -> None:
    @validate_dataclass
    @dataclass(frozen=True)
    class ImmutablePoint:
        x: int
        y: int

    pt = ImmutablePoint(10, 20)
    assert pt.x == 10
    assert pt.y == 20

    with pytest.raises(ValidationError):
        ImmutablePoint("invalid", 20)


def test_validate_dataclass_prevents_double_wrapping() -> None:
    @validate_dataclass
    @validate_dataclass
    @dataclass
    class User:
        name: str
        age: int

    user = User("Alice", 30)
    assert user.name == "Alice"
    assert user.age == 30

    with pytest.raises(ValidationError):
        User("Alice", "thirty")

    # Ověříme, že __init__ má správně nastavený indikátor wrapperu
    assert getattr(User.__init__, "_is_validate_dataclass_wrapper", False) is User.__init__


def test_validate_dataclass_marker_without_wrapped_reference_is_still_handled() -> None:
    @validate_dataclass
    @dataclass
    class User:
        name: str
        age: int

    # Simulate a broken wrapper chain: marker present, __wrapped__ missing
    del User.__init__.__wrapped__

    validate_dataclass(User)

    assert User("Alice", 30).age == 30

    with pytest.raises(ValidationError):
        User("Alice", "thirty")


# ============================================================================
# Fields whose default is `inspect.Parameter.empty`
# ============================================================================

def test_validate_dataclass_empty_default_field_can_be_omitted() -> None:
    @validate_dataclass
    @dataclass
    class Slot:
        name: str
        annotation: Any = inspect.Parameter.empty

    slot = Slot("x")

    assert slot.name == "x"
    assert slot.annotation is inspect.Parameter.empty


def test_validate_dataclass_empty_default_field_can_be_given() -> None:
    @validate_dataclass
    @dataclass
    class Slot:
        name: str
        annotation: Any = inspect.Parameter.empty

    assert Slot("x", int).annotation is int


def test_validate_dataclass_empty_default_keyword_only_field_can_be_omitted() -> None:
    @validate_dataclass
    @dataclass(kw_only=True)
    class Slot:
        name: str
        annotation: Any = inspect.Parameter.empty

    slot = Slot(name="x")

    assert slot.annotation is inspect.Parameter.empty


def test_validate_dataclass_empty_default_other_fields_are_still_validated() -> None:
    @validate_dataclass
    @dataclass
    class Slot:
        name: str
        annotation: Any = inspect.Parameter.empty

    with pytest.raises(ValidationError):
        Slot(1)


def test_validate_dataclass_missing_required_field_is_still_a_type_error() -> None:
    @validate_dataclass
    @dataclass
    class User:
        name: str
        age: int

    with pytest.raises(TypeError, match="'age'"):
        User("Alice")


def test_validate_dataclass_too_many_arguments_is_still_a_type_error() -> None:
    @validate_dataclass
    @dataclass
    class User:
        name: str
        age: int

    with pytest.raises(TypeError):
        User("Alice", 30, 1)


# ============================================================================
# default_factory, InitVar, input checks, foreign decorators
# ============================================================================

def test_validate_dataclass_default_factory_omitted_is_not_validated() -> None:
    from dataclasses import field

    @validate_dataclass
    @dataclass
    class Basket:
        owner: str
        items: list = field(default_factory=list)
        tags: dict[str, int] = field(default_factory=dict)

    basket = Basket("Alice")

    assert basket.items == []
    assert basket.tags == {}


def test_validate_dataclass_default_factory_explicit_value_is_validated() -> None:
    from dataclasses import field

    @validate_dataclass
    @dataclass
    class Basket:
        items: list = field(default_factory=list)

    assert Basket(items=[1]).items == [1]
    with pytest.raises(ValidationError):
        Basket(items="not a list")


def test_validate_dataclass_plain_default_is_still_validated() -> None:
    @validate_dataclass
    @dataclass
    class Broken:
        count: int = "zero"  # type: ignore[assignment]

    with pytest.raises(ValidationError):
        Broken()


def test_validate_dataclass_initvar_is_validated_as_its_type() -> None:
    from dataclasses import InitVar

    @validate_dataclass
    @dataclass
    class Scaled:
        value: int
        scale: InitVar[int] = 1

        def __post_init__(self, scale: int) -> None:
            self.value *= scale

    assert Scaled(2, 3).value == 6
    assert Scaled(2).value == 2
    with pytest.raises(ValidationError):
        Scaled(2, "three")


@pytest.mark.parametrize(
    ("options", "error_name"),
    [
        ({"check": ("nmae",)}, "DECORATOR_UNKNOWN_PARAMETER_ERROR"),
        ({"overrides": {"nmae": lambda v: True}}, "DECORATOR_UNKNOWN_PARAMETER_ERROR"),
        ({"check": ("name",), "overrides": {"age": lambda v: True}}, "DECORATOR_OVERRIDE_EXCLUDED_ERROR"),
        ({"check": "name"}, "DECORATOR_INVALID_CHECK_ERROR"),
        ({"overrides": [1]}, "DECORATOR_INVALID_OVERRIDES_ERROR"),
    ],
)
def test_validate_dataclass_rejects_wrong_options_at_decoration(options: Any, error_name: Any) -> None:
    @dataclass
    class Person:
        name: str
        age: int

    with pytest.raises(ParamError) as info:
        validate_dataclass(Person, **options)

    assert info.value.error_name == error_name


def test_validate_dataclass_accepts_check_as_list() -> None:
    @validate_dataclass(check=["name"])
    @dataclass
    class Person:
        name: str
        age: int

    assert Person("Alice", "unchecked").age == "unchecked"


def test_validate_dataclass_reapplied_does_not_stack_validators() -> None:
    calls: list[str] = []

    @dataclass
    class Item:
        name: str

    validate_dataclass(Item)
    first = Item.__init__
    validate_dataclass(Item)

    assert Item.__init__.__wrapped__ is first.__wrapped__
    assert Item.__init__._is_validate_dataclass_wrapper is Item.__init__


def test_validate_dataclass_keeps_a_foreign_decorator_on_init() -> None:
    import functools

    calls: list[int] = []

    @validate_dataclass
    @dataclass
    class Item:
        name: str

    original = Item.__init__

    @functools.wraps(original)
    def foreign(self, *args, **kwargs):
        calls.append(1)
        return original(self, *args, **kwargs)

    Item.__init__ = foreign
    validate_dataclass(Item)

    Item("ok")
    assert calls == [1]
    with pytest.raises(ValidationError):
        Item(5)


# --- exception= ---------------------------------------------------------------


class _LibraryError(Exception):
    pass


def test_validate_dataclass_exception_marks_field_errors() -> None:
    @validate_dataclass(exception=_LibraryError)
    @dataclass
    class Item:
        count: int

    with pytest.raises(_LibraryError) as info:
        Item("1")

    assert isinstance(info.value, TypeError)


def test_validate_dataclass_exception_does_not_touch_errors_of_post_init() -> None:
    @validate_dataclass(exception=_LibraryError)
    @dataclass
    class Item:
        count: int

        def __post_init__(self) -> None:
            raise KeyError(self.count)

    with pytest.raises(KeyError) as info:
        Item(1)

    assert not isinstance(info.value, _LibraryError)


def test_validate_dataclass_exception_is_checked_when_applied() -> None:
    with pytest.raises(ParamError) as info:
        validate_dataclass(exception=())

    assert info.value.error_name == "DECORATOR_INVALID_EXCEPTION_ERROR"


def test_later_changes_of_overrides_have_no_effect() -> None:
    overrides = {"data": lambda value: value > 0}

    @validate_dataclass(overrides=overrides)
    @dataclass
    class Sample:
        data: "_DefinedLater"

    overrides.clear()
    globals()["_DefinedLater"] = int
    with pytest.raises(ValueError):
        Sample(-5)
