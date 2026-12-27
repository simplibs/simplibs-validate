from typing import Any
import pytest
from simplibs.exception import ParamError
from simplibs.validate.decorators.validate_call._helpers import verify_exception_option


class Marker(Exception):
    pass


@pytest.mark.parametrize("value", [None, Marker, ValueError, (Marker,), (Marker, LookupError)])
def test_verify_exception_option_accepts_classes(value: Any) -> None:
    assert verify_exception_option("validate_call", value) is None


@pytest.mark.parametrize(
    "value", ["Marker", 1, False, (), [Marker], Marker(), int, KeyboardInterrupt, (Marker, None), OSError, TimeoutError,
              ExceptionGroup, (Marker, ExceptionGroup)]
)
def test_verify_exception_option_rejects_everything_else(value: Any) -> None:
    with pytest.raises(ParamError) as info:
        verify_exception_option("validate_call", value)

    assert info.value.error_name == "DECORATOR_INVALID_EXCEPTION_ERROR"


class GroupMarker(ExceptionGroup):
    pass


def test_verify_exception_option_rejects_a_marker_derived_from_a_group() -> None:
    with pytest.raises(ParamError) as info:
        verify_exception_option("validate_call", GroupMarker)

    assert info.value.error_name == "DECORATOR_INVALID_EXCEPTION_ERROR"
