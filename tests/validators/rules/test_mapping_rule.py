import pytest
from typing import Any
from simplibs.sentinels import UNSET
from simplibs.rules.testing import assert_rule_contract
from simplibs.validate.validators.rules import mapping_rule


def test_mapping_rule_default_contract(subtests: Any) -> None:
    assert_rule_contract(
        subtests,
        rule=mapping_rule(),
        valid_values=[{}, {"a": 1}],
        invalid_values=[[("a", 1)], "a:1", None, 123, {1, 2}],
        rule_factory=mapping_rule,
        deep_check=True,
        verbose=False,
    )


def test_mapping_rule_has_key_none_sentinel_distinction(subtests: Any) -> None:
    # Dict MUST contain the explicit key `None`
    assert_rule_contract(
        subtests,
        rule=mapping_rule(has_key=None),
        valid_values=[{None: "value"}, {None: 1, "a": 2}],
        invalid_values=[{}, {"a": 2}],
        deep_check=True,
        verbose=False,
    )


def test_mapping_rule_keys_and_length_constraints(subtests: Any) -> None:
    assert_rule_contract(
        subtests,
        rule=mapping_rule(
            min_length=2,
            max_length=3,
            has_key="id",
            has_keys=("name", "role"),
        ),
        valid_values=[
            {"id": 1, "name": "Alice", "role": "admin"},
        ],
        invalid_values=[
            {"id": 1, "name": "Alice"},                 # Missing "role" & fails min_length=2
            {"id": 1, "name": "A", "role": "r", "x": 1}, # Exceeds max_length=3
            {"name": "Alice", "role": "admin"},          # Missing "id"
        ],
        deep_check=True,
        verbose=False,
    )


def test_mapping_rule_invalid_init_parameters(subtests: Any) -> None:
    assert_rule_contract(
        subtests,
        rule=mapping_rule(),
        valid_values=[{"a": 1}],
        invalid_values=[123, "not_a_dict", None],
        rule_factory=mapping_rule,
        invalid_init_params=[
            ((), {"length": 2, "min_length": 1}),
        ],
        verbose=False,
    )


def test_mapping_rule_accepts_any_mapping(subtests: Any) -> None:
    import collections
    import os
    import types

    assert_rule_contract(
        subtests,
        rule=mapping_rule(),
        valid_values=[
            {"a": 1},
            collections.OrderedDict(a=1),
            collections.defaultdict(list),
            types.MappingProxyType({"a": 1}),
            collections.ChainMap({"a": 1}),
            collections.UserDict(a=1),
            os.environ,
        ],
        invalid_values=[[("a", 1)], "a:1", b"a:1", None, 123, {1, 2}, (("a", 1),)],
        deep_check=True,
        verbose=False,
    )


def test_mapping_rule_constraints_work_on_a_read_only_mapping(subtests: Any) -> None:
    import types

    assert_rule_contract(
        subtests,
        rule=mapping_rule(min_length=1, has_key="id", has_keys=("name",)),
        valid_values=[types.MappingProxyType({"id": 1, "name": "A"})],
        invalid_values=[types.MappingProxyType({}), types.MappingProxyType({"id": 1})],
        deep_check=True,
        verbose=False,
    )


@pytest.mark.parametrize("has_keys", ["ab", b"ab", 5])
def test_has_keys_must_be_a_collection_of_keys(has_keys) -> None:
    with pytest.raises(TypeError):
        mapping_rule(has_keys=has_keys)


def test_has_keys_accepts_any_collection() -> None:
    assert mapping_rule(has_keys={"a": 1}.keys()).validate({"a": 2}, return_bool=True) is True
