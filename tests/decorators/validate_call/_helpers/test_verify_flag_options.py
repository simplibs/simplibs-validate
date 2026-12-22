from typing import Any
import pytest
from simplibs.exception import ParamError
from simplibs.validate.decorators.validate_call._helpers import verify_flag_options


def test_verify_flag_options_accepts_real_bools() -> None:
    assert verify_flag_options("validate_call", check_return=True, materialize_iterators=False) is None


@pytest.mark.parametrize("value", ["yes", "", 1, 0, None, [], 1.0])
def test_verify_flag_options_rejects_everything_that_is_not_a_bool(value: Any) -> None:
    with pytest.raises(ParamError) as info:
        verify_flag_options("validate_call", check_return=value)

    assert info.value.error_name == "VALIDATE_CALL_INVALID_FLAG_ERROR"
    assert info.value.label == "check_return"


def test_verify_flag_options_reports_the_offending_option() -> None:
    with pytest.raises(ParamError) as info:
        verify_flag_options("validate_call", check_return=True, materialize_iterators="no")

    assert info.value.label == "materialize_iterators"
