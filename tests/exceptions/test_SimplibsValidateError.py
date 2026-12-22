from typing import Any
import ast
import re
from dataclasses import dataclass
from pathlib import Path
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

MARKER = "SimplibsValidateError"
PACKAGE_DIR = Path(simplibs.validate.__file__).parent


# ============================================================================
# The scan — one function per rule, each takes the folder to scan, so the same
# code can be pointed at a deliberately broken package (see the end of the file)
# ============================================================================

def _source_files(package_dir: Path) -> list[Path]:
    return sorted(
        path for path in package_dir.rglob("*.py")
        if "__pycache__" not in path.parts and "exceptions" not in path.relative_to(package_dir).parts[:1]
    )


def _cards(package_dir: Path) -> list[tuple[Path, ast.Call, dict[str, ast.expr]]]:
    # Every call that carries `error_name=` is an error card.
    found = []
    for path in _source_files(package_dir):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                keywords = {keyword.arg: keyword.value for keyword in node.keywords}
                if "error_name" in keywords:
                    found.append((path, node, keywords))
    return found


def _where(package_dir: Path, path: Path, node: ast.AST) -> str:
    return f"{path.relative_to(package_dir).as_posix()}:{node.lineno}"


def _marker_problems(package_dir: Path, marker: str) -> list[str]:
    marker_file = package_dir / "exceptions" / f"{marker}.py"
    if not marker_file.is_file():
        return [f"missing exceptions/{marker}.py"]

    tree = ast.parse(marker_file.read_text(encoding="utf-8"))
    classes = [node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == marker]
    if not classes:
        return [f"exceptions/{marker}.py does not define {marker}"]

    problems = []
    if [ast.unparse(base) for base in classes[0].bases] != ["Exception"]:
        problems.append(f"{marker} must inherit only from Exception")
    body = [
        node for node in classes[0].body
        if not (isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str))
    ]
    if body:
        problems.append(f"{marker} must be empty (only a docstring is allowed)")
    return problems


def _exception_problems(package_dir: Path, marker: str) -> list[str]:
    problems = []
    for path, node, keywords in _cards(package_dir):
        exception = keywords.get("exception")
        where = _where(package_dir, path, node)
        if exception is None:
            problems.append(f"{where} has no exception= (expected ({marker}, <builtin>))")
        elif not (
            isinstance(exception, ast.Tuple)
            and exception.elts
            and isinstance(exception.elts[0], ast.Name)
            and exception.elts[0].id == marker
        ):
            problems.append(f"{where} exception= must be a tuple starting with {marker}, found {ast.unparse(exception)}")
    return problems


def _import_problems(package_dir: Path, marker: str) -> list[str]:
    problems = []
    for path in sorted({path for path, _, _ in _cards(package_dir)}):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        imported = any(
            isinstance(node, ast.ImportFrom) and any(alias.name == marker for alias in node.names)
            for node in ast.walk(tree)
        )
        if not imported:
            problems.append(f"{path.relative_to(package_dir).as_posix()} raises cards but does not import {marker}")
    return problems


def _name_problems(package_dir: Path) -> list[str]:
    # The name says what went wrong. It carries no library prefix: the marker class
    # already says where the error came from.
    problems = []
    for path, node, keywords in _cards(package_dir):
        where = _where(package_dir, path, node)
        name_node = keywords["error_name"]
        if not (isinstance(name_node, ast.Constant) and isinstance(name_node.value, str)):
            problems.append(f"{where} error_name is not a string literal")
            continue
        name = name_node.value
        if not re.fullmatch(r"[A-Z][A-Z0-9_]*", name):
            problems.append(f"{where} error_name is not UPPER_SNAKE: {name!r}")
        if not name.endswith("_ERROR"):
            problems.append(f"{where} error_name must end with '_ERROR': {name!r}")
    return problems


def _all_problems(package_dir: Path, marker: str) -> list[str]:
    return (
        _marker_problems(package_dir, marker)
        + _exception_problems(package_dir, marker)
        + _import_problems(package_dir, marker)
        + _name_problems(package_dir)
    )


# ============================================================================
# The marker and the library — the pre-upload rules
# ============================================================================

def test_the_marker_is_an_empty_class_inheriting_only_from_exception() -> None:
    assert _marker_problems(PACKAGE_DIR, MARKER) == []


def test_the_scan_finds_the_cards_of_the_library() -> None:
    assert len(_cards(PACKAGE_DIR)) > 0


def test_every_card_names_the_library_as_its_origin() -> None:
    assert _exception_problems(PACKAGE_DIR, MARKER) == []


def test_every_file_with_a_card_imports_the_marker() -> None:
    assert _import_problems(PACKAGE_DIR, MARKER) == []


def test_every_error_name_is_a_literal_upper_snake_name_ending_with_error() -> None:
    assert _name_problems(PACKAGE_DIR) == []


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


# ============================================================================
# The scan must be able to fail — it is pointed at deliberately broken packages
# ============================================================================

GOOD_CARD = (
    "from simplibs.exception import ParamError\n"
    "from ..exceptions import SimplibsDemoError\n\n"
    "def raise_x():\n"
    "    raise ParamError(error_name=\"X_PROBLEM_ERROR\", exception=(SimplibsDemoError, ValueError))\n"
)
GOOD_MARKER = "class SimplibsDemoError(Exception):\n    \"\"\"A tag.\"\"\"\n"


def _build_package(root: Path, *, card: str = GOOD_CARD, marker: str | None = GOOD_MARKER) -> Path:
    package = root / "demo"
    (package / "exceptions").mkdir(parents=True)
    (package / "_validations").mkdir()
    if marker is not None:
        (package / "exceptions" / "SimplibsDemoError.py").write_text(marker, encoding="utf-8")
    (package / "_validations" / "raise_x.py").write_text(card, encoding="utf-8")
    return package


def test_the_scan_accepts_a_correct_package(tmp_path) -> None:
    assert _all_problems(_build_package(tmp_path), "SimplibsDemoError") == []


def test_the_scan_of_a_package_without_cards_finds_none(tmp_path) -> None:
    package = _build_package(tmp_path, card="VALUE = 1\n")

    assert _cards(package) == []


@pytest.mark.parametrize(
    ("case", "expected"),
    [
        pytest.param({"marker": None}, "missing exceptions/SimplibsDemoError.py", id="missing-marker-file"),
        pytest.param({"marker": "class Other(Exception):\n    pass\n"}, "does not define SimplibsDemoError", id="marker-class-missing"),
        pytest.param({"marker": "class SimplibsDemoError(ValueError):\n    pass\n"}, "must inherit only from Exception", id="marker-inherits-builtin"),
        pytest.param({"marker": "class SimplibsDemoError(Exception):\n    code = 1\n"}, "must be empty", id="marker-not-empty"),
        pytest.param({"card": GOOD_CARD.replace(", exception=(SimplibsDemoError, ValueError)", "")}, "has no exception=", id="card-without-exception"),
        pytest.param({"card": GOOD_CARD.replace("(SimplibsDemoError, ValueError)", "(ValueError, SimplibsDemoError)")}, "must be a tuple starting with SimplibsDemoError", id="marker-not-first"),
        pytest.param({"card": GOOD_CARD.replace("from ..exceptions import SimplibsDemoError\n", "")}, "does not import SimplibsDemoError", id="marker-not-imported"),
        pytest.param({"card": GOOD_CARD.replace("X_PROBLEM_ERROR", "x_problem_error")}, "is not UPPER_SNAKE", id="not-upper-snake"),
        pytest.param({"card": GOOD_CARD.replace("X_PROBLEM_ERROR", "X_PROBLEM")}, "must end with '_ERROR'", id="wrong-suffix"),
        pytest.param({"card": GOOD_CARD.replace('"X_PROBLEM_ERROR"', 'f"{1}_ERROR"')}, "is not a string literal", id="name-not-literal"),
    ],
)
def test_the_scan_reports_a_package_that_breaks_a_rule(tmp_path, case: Any, expected: Any) -> None:
    problems = _all_problems(_build_package(tmp_path, **case), "SimplibsDemoError")

    assert any(expected in problem for problem in problems), problems
