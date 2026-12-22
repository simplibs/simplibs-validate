from typing import Any
from simplibs.rules import is_integer
from simplibs.rules.testing import assert_rule_contract
from simplibs.validate.validators.rules import container_rule


def test_container_rule_default_contract(subtests: Any) -> None:
    assert_rule_contract(
        subtests,
        rule=container_rule(),
        valid_values=[[1, 2], (1, 2), {1, 2}, {"a": 1}],
        invalid_values=[123, 45.6, True, None, "hello"],
        rule_factory=container_rule,
        deep_check=True,
        verbose=False,
    )


def test_container_rule_length_constraints(subtests: Any) -> None:
    assert_rule_contract(
        subtests,
        rule=container_rule(min_length=2, max_length=4),
        valid_values=[[1, 2], (1, 2, 3), {1, 2, 3, 4}],
        invalid_values=[[1], [1, 2, 3, 4, 5]],
        deep_check=True,
        verbose=False,
    )

    assert_rule_contract(
        subtests,
        rule=container_rule(length=3),
        valid_values=[[1, 2, 3], (1, 2, 3)],
        invalid_values=[[1, 2], [1, 2, 3, 4]],
        deep_check=True,
        verbose=False,
    )


def test_container_rule_membership_and_uniqueness(subtests: Any) -> None:
    assert_rule_contract(
        subtests,
        rule=container_rule(
            unique=True,
            has_item=2,
            subset_of={1, 2, 3, 4},
            superset_of={1, 2},
            for_each=is_integer,
        ),
        valid_values=[[1, 2, 3], (2, 1, 4)],
        invalid_values=[
            [1, 1, 2],       # Duplicate items
            [1, 3, 4],       # Missing item 2
            [1, 2, 5],       # 5 not in subset_of
            [2, 3],          # Missing 1 from superset_of
            [1, 2, "3"],     # Non-integer item
        ],
        deep_check=True,
        verbose=False,
    )


def test_container_rule_invalid_init_parameters(subtests: Any) -> None:
    assert_rule_contract(
        subtests,
        rule=container_rule(),
        valid_values=[[1]],
        invalid_values=[123, None],
        rule_factory=container_rule,
        invalid_init_params=[
            ((), {"length": 3, "min_length": 1}),
            ((), {"length": 3, "max_length": 5}),
        ],
        verbose=False,
    )


def test_container_rule_has_item_none_is_a_real_constraint(subtests: Any) -> None:
    assert_rule_contract(
        subtests,
        rule=container_rule(has_item=None),
        valid_values=[[None], [1, None], (None, 2)],
        invalid_values=[[1], [], (1, 2)],
        deep_check=True,
        verbose=False,
    )


def test_container_rule_without_has_item_is_unconstrained(subtests: Any) -> None:
    rule = container_rule()

    assert rule.is_valid([1, 2]) is True
    assert rule.is_valid([]) is True
