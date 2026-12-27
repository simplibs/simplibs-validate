import functools

from simplibs.validate import log_this
# The helper is private to the decorator, so the test imports it from its own module
from simplibs.validate.decorators.log_this._helpers.read_log_this_settings import read_log_this_settings


def plain(data: int) -> int:
    return data


def test_no_layer() -> None:
    assert read_log_this_settings(plain) is None


def test_returns_a_new_dict_each_time() -> None:
    func = log_this(plain)
    first = read_log_this_settings(func)
    assert first == read_log_this_settings(func)
    assert first is not read_log_this_settings(func)


def test_copied_settings_are_not_read() -> None:
    def wrapper(data: int) -> int:
        return data

    functools.update_wrapper(wrapper, log_this(plain))
    assert read_log_this_settings(wrapper) is None


def test_a_hand_set_marker_without_settings() -> None:
    def marked(data: int) -> int:
        return data

    marked._is_log_this_wrapper = True
    assert read_log_this_settings(marked) is None
