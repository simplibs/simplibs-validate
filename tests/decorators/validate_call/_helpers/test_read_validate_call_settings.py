import functools

from simplibs.validate import validate_call
# The helper is private to the decorator, so the test imports it from its own module
from simplibs.validate.decorators.validate_call._helpers.read_validate_call_settings import read_validate_call_settings


def plain(data: int) -> int:
    return data


def test_no_layer() -> None:
    assert read_validate_call_settings(plain) is None


def test_returns_a_new_dict_each_time() -> None:
    func = validate_call(plain)
    first = read_validate_call_settings(func)
    assert first == read_validate_call_settings(func)
    assert first is not read_validate_call_settings(func)


def test_copied_settings_are_not_read() -> None:
    def wrapper(data: int) -> int:
        return data

    functools.update_wrapper(wrapper, validate_call(plain))
    assert read_validate_call_settings(wrapper) is None


def test_a_hand_set_marker_without_settings() -> None:
    def marked(data: int) -> int:
        return data

    marked._is_validate_call_wrapper = True
    assert read_validate_call_settings(marked) is None
