from simplibs.validate import mapping_rule
from typing import Any
import re
from dataclasses import dataclass
import pytest
# Tested class and the library
import simplibs.validate
from simplibs.exception import ParamError
from simplibs.rules import greater_than
from simplibs.validate import (
    SimplibsValidateError,
    log_this,
    override_rules,
    validate_call,
    validate_dataclass,
    validated_type,
)

# The static rules (the marker file, `exception=` of every card, the names of the errors)
# are checked over the sources in `tests/test_exception_origin.py`.


# ============================================================================
# The marker as a class
# ============================================================================

def test_the_marker_is_public_from_the_root_and_from_exceptions() -> None:
    from simplibs.validate.exceptions import SimplibsValidateError as from_package

    assert from_package is SimplibsValidateError
    assert "SimplibsValidateError" in simplibs.validate.__all__


def test_the_marker_mixes_into_a_card_next_to_a_builtin() -> None:
    class Combined(SimplibsValidateError, ValueError):
        pass

    error = Combined("boom")

    assert isinstance(error, SimplibsValidateError)
    assert isinstance(error, ValueError)
    assert not isinstance(error, TypeError)


# ============================================================================
# Every raised card carries the marker and a builtin — checked at run time
# ============================================================================

def _plain(name: str, age: int = 0) -> None: ...
def _unannotated_parameter(x): ...
def _no_return_annotation(x: int): ...
def _unresolvable(x: "NoSuchNameAnywhere"): ...  # noqa: F821


class _NotADataclass:
    pass


@dataclass
class _Person:
    name: str


TRIGGERS = [
    pytest.param(lambda: validate_call(42), TypeError, id="validate_call-not-callable"),
    pytest.param(lambda: validate_call(_plain, check_return="yes"), TypeError, id="validate_call-flag"),
    pytest.param(lambda: validate_call(_plain, check="name"), TypeError, id="validate_call-check-shape"),
    pytest.param(lambda: validate_call(_plain, overrides=[1]), TypeError, id="validate_call-overrides-shape"),
    pytest.param(lambda: validate_call(_plain, check=("nmae",)), ValueError, id="validate_call-unknown-name"),
    pytest.param(
        lambda: validate_call(_plain, check=("name",), overrides={"age": lambda v: True}),
        ValueError,
        id="validate_call-override-excluded",
    ),
    pytest.param(lambda: validate_call(_unannotated_parameter, check=("x",)), ValueError, id="validate_call-no-rule-for-param"),
    pytest.param(lambda: validate_call(_no_return_annotation, check_return=True), ValueError, id="validate_call-no-rule-for-return"),
    pytest.param(lambda: validate_call(_plain, materialize_iterators=True), ValueError, id="validate_call-no-iterable"),
    pytest.param(lambda: validate_call(_unresolvable)(1), TypeError, id="validate_call-unresolvable-annotation"),
    pytest.param(lambda: validate_dataclass(_NotADataclass), TypeError, id="validate_dataclass-not-a-dataclass"),
    pytest.param(lambda: validate_dataclass(_Person, check=("nmae",)), ValueError, id="validate_dataclass-unknown-name"),
    pytest.param(lambda: log_this(_plain, exclude="name"), TypeError, id="log_this-exclude-shape"),
    pytest.param(lambda: log_this(_plain, exclude=("nmae",)), ValueError, id="log_this-unknown-exclude-name"),
    pytest.param(lambda: log_this(_plain, max_items=0), ValueError, id="log_this-max-items"),
    pytest.param(lambda: log_this(_plain, level="INFO"), TypeError, id="log_this-level"),
    pytest.param(lambda: log_this(_plain, log_result="no"), TypeError, id="log_this-flag"),
    pytest.param(lambda: log_this(_plain, logger="root"), TypeError, id="log_this-logger"),
    pytest.param(lambda: log_this(42), TypeError, id="log_this-not-callable"),
    pytest.param(lambda: mapping_rule(has_keys="ab"), TypeError, id="mapping_rule-has-keys"),
    pytest.param(lambda: override_rules(age=123), ValueError, id="override_rules-invalid"),
    pytest.param(lambda: validated_type(int), ValueError, id="validated_type-missing-rule"),
    pytest.param(lambda: validated_type(int, 123), ValueError, id="validated_type-rule-invalid"),
]


@pytest.mark.parametrize(("trigger", "builtin"), TRIGGERS)
def test_every_configuration_error_carries_the_marker_and_its_builtin(trigger: Any, builtin: Any) -> None:
    with pytest.raises(ParamError) as info:
        trigger()

    error = info.value
    assert isinstance(error, SimplibsValidateError)
    assert isinstance(error, builtin)
    assert re.fullmatch(r"[A-Z][A-Z0-9_]*_ERROR", error.error_name)


def test_a_failed_validation_does_not_carry_the_validate_marker() -> None:
    @validate_call(overrides={"age": greater_than(0)})
    def person(age: int) -> int:
        return age

    with pytest.raises(Exception) as info:
        person(-1)

    assert not isinstance(info.value, SimplibsValidateError)
