from dataclasses import dataclass, field
from simplibs.validate.decorators.validate_dataclass._helpers import find_factory_defaults


@dataclass
class Sample:
    plain: int
    with_default: int = 1
    items: list = field(default_factory=list)
    mapping: dict = field(default_factory=dict)
    hidden: list = field(default_factory=list, init=False)


@dataclass
class Child(Sample):
    extra: set = field(default_factory=set)


def test_find_factory_defaults_lists_only_init_factory_fields() -> None:
    assert find_factory_defaults(Sample) == frozenset({"items", "mapping"})


def test_find_factory_defaults_includes_inherited_fields() -> None:
    assert find_factory_defaults(Child) == frozenset({"items", "mapping", "extra"})


def test_find_factory_defaults_without_factories_is_empty() -> None:
    @dataclass
    class Plain:
        a: int = 0

    assert find_factory_defaults(Plain) == frozenset()
