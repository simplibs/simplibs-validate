import importlib
from pathlib import Path

import pytest

PACKAGE_NAME = "validate"  # the part after `simplibs.`, filled in by the generator

package = importlib.import_module(f"simplibs.{PACKAGE_NAME}")

# The public names, written out by hand and grouped by what they are. Adding or removing one is a decision.
EXPECTED: set[str] = {
    # validate — the one entry point and its unconditional counterpart
    "validate", "raise_invalid",
    # decorators — validation and logging of calls and dataclasses
    "log_this", "validate_call", "validate_dataclass", "unwrap_call_decorators",
    "get_call_decorator_settings", "CallDecoratorSettings",
    # tools — reusable validated types and per-parameter rule overrides
    "override_rules", "validated_type",
    # validators — rule factories
    "boolean_rule", "container_rule", "float_rule", "integer_rule",
    "mapping_rule", "number_rule", "string_rule", "type_rule",
    # validators — ready-made validation functions
    "validate_bool", "validate_container", "validate_float", "validate_int",
    "validate_mapping", "validate_number", "validate_str", "validate_type",
    # exceptions — origin of every error the library raises
    "SimplibsValidateError",
}

# The sub-packages of the root: besides the public names the package shows only these.
SUBPACKAGES: set[str] = {"decorators", "exceptions", "testing", "tools", "validators"}

# Fill in to check that the names are of the right kind (callable, class).
CALLABLES: tuple[str, ...] = tuple(sorted(EXPECTED - {"CallDecoratorSettings", "SimplibsValidateError"}))
CLASSES: tuple[str, ...] = ("CallDecoratorSettings", "SimplibsValidateError")

# The sub-packages that have an `__all__` of their own, written out by hand.
DOMAINS: dict[str, set[str]] = {
    "testing": {"assert_type_contract", "assert_type_validate_call_integration", "assert_validate_wrapper"},
}

# The names of the root that are the very objects of a sub-package: the name and the sub-package it comes from.
ORIGINS: dict[str, str] = {
    "log_this": "decorators", "validate_call": "decorators", "validate_dataclass": "decorators",
    "unwrap_call_decorators": "decorators",
    "get_call_decorator_settings": "decorators", "CallDecoratorSettings": "decorators",
    "override_rules": "tools", "validated_type": "tools",
    "boolean_rule": "validators", "container_rule": "validators", "float_rule": "validators",
    "integer_rule": "validators", "mapping_rule": "validators", "number_rule": "validators",
    "string_rule": "validators", "type_rule": "validators",
    "validate_bool": "validators", "validate_container": "validators", "validate_float": "validators",
    "validate_int": "validators", "validate_mapping": "validators", "validate_number": "validators",
    "validate_str": "validators", "validate_type": "validators",
    "SimplibsValidateError": "exceptions",
}


def test_the_public_names_are_exactly_the_agreed_ones() -> None:
    assert set(package.__all__) == EXPECTED


def test_no_name_is_listed_twice() -> None:
    assert len(package.__all__) == len(set(package.__all__))


@pytest.mark.parametrize("name", sorted(EXPECTED))
def test_every_public_name_exists(name: str) -> None:
    assert hasattr(package, name)


def test_a_star_import_brings_exactly_the_public_names() -> None:
    namespace: dict = {}
    exec(f"from simplibs.{PACKAGE_NAME} import *", namespace)
    namespace.pop("__builtins__")
    assert set(namespace) == EXPECTED


def test_nothing_else_is_public() -> None:
    # Besides the public names, the package shows only its own sub-packages.
    public = {name for name in dir(package) if not name.startswith("_")}
    assert public - set(package.__all__) <= SUBPACKAGES


@pytest.mark.parametrize("name", CALLABLES)
def test_the_functions_are_callable(name: str) -> None:
    assert callable(getattr(package, name))


@pytest.mark.parametrize("name", CLASSES)
def test_the_classes_are_classes(name: str) -> None:
    assert isinstance(getattr(package, name), type)


@pytest.mark.parametrize("domain", sorted(DOMAINS))
def test_a_sub_package_lists_exactly_its_agreed_names(domain: str) -> None:
    module = importlib.import_module(f"simplibs.{PACKAGE_NAME}.{domain}")
    assert set(module.__all__) == DOMAINS[domain]
    assert len(module.__all__) == len(set(module.__all__))
    assert all(hasattr(module, name) for name in module.__all__)


@pytest.mark.parametrize(("name", "origin"), sorted(ORIGINS.items()))
def test_a_root_name_is_the_very_object_of_its_sub_package(name: str, origin: str) -> None:
    module = importlib.import_module(f"simplibs.{PACKAGE_NAME}.{origin}")
    assert getattr(package, name) is getattr(module, name), name


def test_the_package_is_marked_as_typed() -> None:
    assert (Path(package.__file__).parent / "py.typed").is_file()


# Add here, only where the library has them:
#   - the documented values of the root's constants
#   - names that must NOT be in the root (kept in a sub-package), asserted absent
#   - `__main__.py` exists, if the package can be run as a module
