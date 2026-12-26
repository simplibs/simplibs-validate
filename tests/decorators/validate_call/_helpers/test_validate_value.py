import pickle

import pytest
from simplibs.exception import SimpleException
from simplibs.validate import integer_rule
from simplibs.validate.decorators.validate_call._helpers import validate_value


class Marker(Exception):
    pass


def run(value, exception, rule=None) -> None:
    validate_value(rule or integer_rule(), value, value_name="x", context="ctx", exception=exception)


def test_validate_value_passes_a_valid_value() -> None:
    assert run(1, Marker) is None


def test_validate_value_leaves_the_error_alone_without_exception() -> None:
    with pytest.raises(TypeError) as info:
        run("1", None)

    assert not isinstance(info.value, Marker)


def test_validate_value_marks_the_error_and_keeps_its_report() -> None:
    with pytest.raises(SimpleException) as plain:
        run("1", None)
    with pytest.raises(Marker) as marked:
        run("1", Marker)

    error = marked.value
    assert isinstance(error, type(plain.value))
    assert isinstance(error, TypeError)
    assert (error.error_name, error.label, error.value) == (
        plain.value.error_name, plain.value.label, plain.value.value
    )
    # the unmarked original is not chained to the copy
    assert error.__context__ is None and error.__cause__ is None


def test_validate_value_marked_error_survives_pickle() -> None:
    with pytest.raises(Marker) as info:
        run("1", Marker)

    assert isinstance(pickle.loads(pickle.dumps(info.value)), Marker)


def test_validate_value_passes_a_foreign_exception_through() -> None:
    class Broken:
        def validate(self, value, **kwargs):
            raise ValueError("own error")

    with pytest.raises(ValueError) as info:
        run("1", Marker, rule=Broken())

    assert not isinstance(info.value, Marker)
