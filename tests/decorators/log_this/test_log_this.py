import asyncio
from simplibs.validate import log_this, validate_call
import inspect
import logging
from typing import Any
from unittest.mock import MagicMock
import pytest

from simplibs.exception import ParamError
from simplibs.validate.decorators.log_this import log_this


class _CountingRepr:
    """Counts how many times its repr is actually built."""

    def __init__(self) -> None:
        self.calls = 0

    def __repr__(self) -> str:
        self.calls += 1
        return "counted"


def _silent_logger(enabled: set[int] | None = None) -> MagicMock:
    """A mock logger whose isEnabledFor() answers True only for the given levels."""
    mock_logger = MagicMock(spec=logging.Logger)
    mock_logger.isEnabledFor.side_effect = lambda lvl: lvl in (enabled or set())
    return mock_logger


# ============================================================================
# Synchronous Functions Testing
# ============================================================================

def test_log_this_bare_sync_success() -> None:
    mock_logger = MagicMock(spec=logging.Logger)

    @log_this(logger=mock_logger)
    def add(a: int, b: int) -> int:
        return a + b

    result = add(2, 3)
    assert result == 5

    # Should call log twice: start and success
    assert mock_logger.log.call_count == 2

    # Verify log_start
    start_call = mock_logger.log.call_args_list[0]
    assert start_call.args[0] == logging.DEBUG
    assert start_call.args[1] == "Calling %s(%s)"

    # Verify log_success (the result is logged as already-rendered text)
    success_call = mock_logger.log.call_args_list[1]
    assert success_call.args[0] == logging.DEBUG
    assert success_call.args[1] == "%s(%s) returned %s in %.4fs"
    assert success_call.args[4] == "5"


def test_log_this_custom_level_and_masking() -> None:
    mock_logger = MagicMock(spec=logging.Logger)

    @log_this(
        level=logging.INFO,
        exclude=("password",),
        logger=mock_logger,
    )
    def login(user: str, password: str) -> bool:
        return True

    assert login("alice", "secret123") is True

    start_call = mock_logger.log.call_args_list[0]
    assert start_call.args[0] == logging.INFO
    assert "password=***" in start_call.args[3]
    assert "secret123" not in start_call.args[3]


def test_log_this_log_result_disabled() -> None:
    mock_logger = MagicMock(spec=logging.Logger)

    @log_this(log_result=False, logger=mock_logger)
    def get_token() -> str:
        return "sensitive_token"

    assert get_token() == "sensitive_token"

    success_call = mock_logger.log.call_args_list[1]
    assert success_call.args[1] == "%s(%s) completed in %.4fs"
    assert "sensitive_token" not in success_call.args


def test_log_this_exception_handling() -> None:
    mock_logger = MagicMock(spec=logging.Logger)

    @log_this(logger=mock_logger)
    def fail() -> None:
        raise ValueError("Database connection failed")

    with pytest.raises(ValueError, match="Database connection failed"):
        fail()

    mock_logger.error.assert_called_once()
    _, kwargs = mock_logger.error.call_args
    assert kwargs.get("exc_info") is True


def test_log_this_disable_exception_logging() -> None:
    mock_logger = MagicMock(spec=logging.Logger)

    @log_this(log_exceptions=False, logger=mock_logger)
    def silent_fail() -> None:
        raise RuntimeError("Silent failure")

    with pytest.raises(RuntimeError):
        silent_fail()

    mock_logger.error.assert_not_called()


# ============================================================================
# Asynchronous Functions Testing
# ============================================================================

async def test_log_this_async_success() -> None:
    mock_logger = MagicMock(spec=logging.Logger)

    @log_this(logger=mock_logger)
    async def async_compute(x: int) -> int:
        return x * 2

    result = await async_compute(10)
    assert result == 20

    assert mock_logger.log.call_count == 2
    success_call = mock_logger.log.call_args_list[1]
    assert success_call.args[4] == "20"


async def test_log_this_async_exception_handling() -> None:
    mock_logger = MagicMock(spec=logging.Logger)

    @log_this(logger=mock_logger)
    async def async_fail() -> None:
        raise KeyError("Missing key")

    with pytest.raises(KeyError):
        await async_fail()

    mock_logger.error.assert_called_once()
    _, kwargs = mock_logger.error.call_args
    assert kwargs.get("exc_info") is True


def test_log_this_prevents_double_wrapping() -> None:
    mock_logger = MagicMock(spec=logging.Logger)

    @log_this(logger=mock_logger)
    @log_this(logger=mock_logger)
    def multiply(a: int, b: int) -> int:
        return a * b

    assert multiply(3, 4) == 12

    # Pouze 2 zprávy (1x start, 1x success) namísto 4 zdvojených zpráv
    assert mock_logger.log.call_count == 2
    assert getattr(multiply, "_is_log_this_wrapper", False) is multiply


def test_log_this_includes_applied_default_arguments() -> None:
    mock_logger = MagicMock(spec=logging.Logger)

    @log_this(logger=mock_logger)
    def fetch_page(url: str, timeout: int = 30) -> str:
        return "data"

    fetch_page("https://example.com")

    # Ověříme, že v logovaném signature je obsažen i defaultní argument timeout=30
    start_call = mock_logger.log.call_args_list[0]
    call_repr = start_call.args[3]
    assert "timeout=30" in call_repr


# ============================================================================
# Shortening of large values (max_items)
# ============================================================================

def test_log_this_shortens_large_result_by_default() -> None:
    mock_logger = MagicMock(spec=logging.Logger)

    @log_this(logger=mock_logger)
    def collect() -> list[int]:
        return list(range(1000))

    assert collect() == list(range(1000))  # the real return value is never touched

    success_call = mock_logger.log.call_args_list[1]
    assert success_call.args[4] == "[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, ...] (1000 items)"


def test_log_this_shortens_large_argument_by_default() -> None:
    mock_logger = MagicMock(spec=logging.Logger)

    @log_this(logger=mock_logger)
    def count(paths: list[int]) -> int:
        return len(paths)

    assert count(list(range(1000))) == 1000

    start_call = mock_logger.log.call_args_list[0]
    assert "(1000 items)" in start_call.args[3]
    assert len(start_call.args[3]) < 200


def test_log_this_custom_max_items() -> None:
    mock_logger = MagicMock(spec=logging.Logger)

    @log_this(max_items=2, logger=mock_logger)
    def collect() -> list[int]:
        return [1, 2, 3, 4]

    collect()

    assert mock_logger.log.call_args_list[1].args[4] == "[1, 2, ...] (4 items)"


def test_log_this_max_items_none_logs_everything() -> None:
    mock_logger = MagicMock(spec=logging.Logger)
    data = list(range(50))

    @log_this(max_items=None, logger=mock_logger)
    def collect() -> list[int]:
        return data

    collect()

    assert mock_logger.log.call_args_list[1].args[4] == repr(data)


@pytest.mark.parametrize("invalid", [0, -5, True, "10"])
def test_log_this_invalid_max_items_raises_at_decoration_time(invalid: object) -> None:
    with pytest.raises(ParamError):
        @log_this(max_items=invalid)  # type: ignore[arg-type]
        def func() -> None: ...


def test_log_this_broken_repr_does_not_break_the_call() -> None:
    mock_logger = MagicMock(spec=logging.Logger)

    class Broken:
        def __repr__(self) -> str:
            raise RuntimeError("broken repr")

    @log_this(logger=mock_logger)
    def passthrough(value: Broken) -> Broken:
        return value

    obj = Broken()
    assert passthrough(obj) is obj
    assert mock_logger.log.call_count == 2


# ============================================================================
# Nothing is formatted when nothing would be logged
# ============================================================================

def test_log_this_fast_path_when_nothing_enabled() -> None:
    mock_logger = _silent_logger(enabled=set())
    spy = _CountingRepr()

    @log_this(logger=mock_logger)
    def echo(value: object) -> object:
        return value

    assert echo(spy) is spy

    assert spy.calls == 0
    mock_logger.log.assert_not_called()
    mock_logger.error.assert_not_called()


def test_log_this_success_formats_nothing_when_only_error_enabled() -> None:
    mock_logger = _silent_logger(enabled={logging.ERROR})
    spy = _CountingRepr()

    @log_this(logger=mock_logger)
    def echo(value: object) -> object:
        return value

    assert echo(spy) is spy

    assert spy.calls == 0
    mock_logger.log.assert_not_called()
    mock_logger.error.assert_not_called()


def test_log_this_failure_formats_arguments_lazily_when_only_error_enabled() -> None:
    mock_logger = _silent_logger(enabled={logging.ERROR})
    spy = _CountingRepr()

    @log_this(logger=mock_logger)
    def fail(value: object) -> None:
        raise ValueError("boom")

    with pytest.raises(ValueError, match="boom"):
        fail(spy)

    mock_logger.log.assert_not_called()
    mock_logger.error.assert_called_once()
    assert "value=counted" in mock_logger.error.call_args.args[2]
    assert spy.calls == 1


def test_log_this_failure_with_unrenderable_arguments_keeps_original_exception() -> None:
    mock_logger = _silent_logger(enabled={logging.ERROR})

    @log_this(logger=mock_logger)
    def one_arg(a: int) -> int:
        return a

    with pytest.raises(TypeError) as excinfo:
        one_arg(1, 2, 3)  # type: ignore[call-arg]

    assert excinfo.value.__context__ is None
    assert mock_logger.error.call_args.args[2] == "<arguments unavailable>"


def test_log_this_failure_describes_arguments_as_at_entry_when_entry_level_enabled() -> None:
    mock_logger = _silent_logger(enabled={logging.DEBUG, logging.ERROR})

    @log_this(logger=mock_logger)
    def fail(items: list[int]) -> None:
        items.append(99)
        raise ValueError("boom")

    with pytest.raises(ValueError):
        fail([1])

    assert mock_logger.error.call_args.args[2] == "items=[1]"


def test_log_this_lazy_failure_describes_arguments_as_at_failure() -> None:
    mock_logger = _silent_logger(enabled={logging.ERROR})

    @log_this(logger=mock_logger)
    def fail(items: list[int]) -> None:
        items.append(99)
        raise ValueError("boom")

    with pytest.raises(ValueError):
        fail([1])

    assert mock_logger.error.call_args.args[2] == "items=[1, 99]"


def test_log_this_masked_argument_is_never_rendered() -> None:
    mock_logger = MagicMock(spec=logging.Logger)
    secret = _CountingRepr()

    @log_this(exclude=("token",), logger=mock_logger)
    def use(token: object) -> None: ...

    use(secret)

    assert secret.calls == 0


async def test_log_this_async_fast_path() -> None:
    mock_logger = _silent_logger(enabled=set())
    spy = _CountingRepr()

    @log_this(logger=mock_logger)
    async def echo(value: object) -> object:
        return value

    assert await echo(spy) is spy

    assert spy.calls == 0
    mock_logger.log.assert_not_called()


async def test_log_this_async_failure_formats_arguments_lazily() -> None:
    mock_logger = _silent_logger(enabled={logging.ERROR})
    spy = _CountingRepr()

    @log_this(logger=mock_logger)
    async def fail(value: object) -> None:
        raise KeyError("missing")

    with pytest.raises(KeyError):
        await fail(spy)

    mock_logger.log.assert_not_called()
    assert "value=counted" in mock_logger.error.call_args.args[2]


async def test_log_this_async_success_formats_nothing_when_only_error_enabled() -> None:
    mock_logger = _silent_logger(enabled={logging.ERROR})
    spy = _CountingRepr()

    @log_this(logger=mock_logger)
    async def echo(value: object) -> object:
        return value

    assert await echo(spy) is spy

    assert spy.calls == 0
    mock_logger.log.assert_not_called()
    mock_logger.error.assert_not_called()


# ============================================================================
# Integration with a real logger
# ============================================================================

def test_log_this_real_logger_debug_enabled(caplog: pytest.LogCaptureFixture) -> None:
    @log_this
    def collect(root: str) -> list[int]:
        return list(range(1000))

    with caplog.at_level(logging.DEBUG, logger=__name__):
        collect("/project")

    assert "Calling" in caplog.text
    assert "collect(root='/project')" in caplog.text
    assert "(1000 items)" in caplog.text


def test_log_this_real_logger_info_level_logs_nothing(caplog: pytest.LogCaptureFixture) -> None:
    spy = _CountingRepr()

    @log_this
    def echo(value: object) -> object:
        return value

    with caplog.at_level(logging.INFO, logger=__name__):
        echo(spy)

    assert caplog.records == []
    assert spy.calls == 0


# ============================================================================
# Parameters whose default is `inspect.Parameter.empty`
# ============================================================================

def test_log_this_empty_default_parameter_can_be_omitted() -> None:
    mock_logger = MagicMock(spec=logging.Logger)

    @log_this(logger=mock_logger)
    def build(name: str, annotation: Any = inspect.Parameter.empty) -> tuple:
        return (name, annotation)

    assert build("x") == ("x", inspect.Parameter.empty)

    assert mock_logger.log.call_count == 2
    assert "name='x'" in mock_logger.log.call_args_list[0].args[3]


def test_log_this_empty_default_keyword_only_parameter_can_be_omitted() -> None:
    mock_logger = MagicMock(spec=logging.Logger)

    @log_this(logger=mock_logger)
    def build(name: str, *, annotation: Any = inspect.Parameter.empty) -> tuple:
        return (name, annotation)

    assert build("x") == ("x", inspect.Parameter.empty)
    assert mock_logger.log.call_count == 2


def test_log_this_empty_default_given_value_is_logged() -> None:
    mock_logger = MagicMock(spec=logging.Logger)

    @log_this(logger=mock_logger)
    def build(name: str, annotation: Any = inspect.Parameter.empty) -> tuple:
        return (name, annotation)

    assert build("x", annotation=int) == ("x", int)

    assert "annotation=" in mock_logger.log.call_args_list[0].args[3]


def test_log_this_lazy_failure_describes_arguments_when_empty_default_is_omitted() -> None:
    mock_logger = _silent_logger(enabled={logging.ERROR})

    @log_this(logger=mock_logger)
    def fail(name: str, annotation: Any = inspect.Parameter.empty) -> None:
        raise ValueError("boom")

    with pytest.raises(ValueError, match="boom"):
        fail("x")

    assert mock_logger.error.call_args.args[2] == "name='x'"


@pytest.mark.asyncio
async def test_log_this_async_empty_default_parameter_can_be_omitted() -> None:
    mock_logger = MagicMock(spec=logging.Logger)

    @log_this(logger=mock_logger)
    async def build(name: str, annotation: Any = inspect.Parameter.empty) -> tuple:
        return (name, annotation)

    assert await build("x") == ("x", inspect.Parameter.empty)
    assert mock_logger.log.call_count == 2


def test_log_this_missing_required_argument_still_raises_type_error() -> None:
    mock_logger = MagicMock(spec=logging.Logger)

    @log_this(logger=mock_logger)
    def add(a: int, b: int) -> int:
        return a + b

    with pytest.raises(TypeError, match="'b'"):
        add(1)

    mock_logger.error.assert_called_once()


def test_log_this_too_many_arguments_still_raises_type_error() -> None:
    mock_logger = MagicMock(spec=logging.Logger)

    @log_this(logger=mock_logger)
    def add(a: int, b: int) -> int:
        return a + b

    with pytest.raises(TypeError):
        add(1, 2, 3)  # type: ignore[call-arg]


# ============================================================================
# `exclude` — checked at decoration, reaches into **kwargs
# ============================================================================

def test_log_this_masks_secret_keys_inside_var_keyword(caplog) -> None:
    @log_this(exclude=("password",))
    def login(user: str, **credentials: str) -> int:
        return 1

    with caplog.at_level(logging.DEBUG):
        login("chris", password="TOP-SECRET", token="visible")

    assert "TOP-SECRET" not in caplog.text
    assert "'password': ***" in caplog.text
    assert "visible" in caplog.text


def test_log_this_masks_secret_keys_in_the_failure_record(caplog) -> None:
    @log_this(exclude=("password",), level=logging.DEBUG)
    def login(**credentials: str) -> None:
        raise RuntimeError("boom")

    with caplog.at_level(logging.ERROR):
        with pytest.raises(RuntimeError):
            login(password="TOP-SECRET")

    assert "TOP-SECRET" not in caplog.text
    assert "'password': ***" in caplog.text


@pytest.mark.parametrize(
    ("exclude", "error_name"),
    [
        ("password", "LOG_THIS_INVALID_EXCLUDE_ERROR"),
        (5, "LOG_THIS_INVALID_EXCLUDE_ERROR"),
        (("password", 1), "LOG_THIS_INVALID_EXCLUDE_ERROR"),
        (("pasword",), "LOG_THIS_UNKNOWN_EXCLUDE_NAME_ERROR"),
    ],
)
def test_log_this_rejects_wrong_exclude_at_decoration(exclude: Any, error_name: Any) -> None:
    def login(user: str, password: str) -> None:
        pass

    with pytest.raises(ParamError) as info:
        log_this(login, exclude=exclude)

    assert info.value.error_name == error_name


def test_log_this_accepts_exclude_as_list_and_set() -> None:
    @log_this(exclude=["password"])
    def with_list(password: str) -> str:
        return "a"

    @log_this(exclude={"password"})
    def with_set(password: str) -> str:
        return "b"

    assert (with_list("x"), with_set("x")) == ("a", "b")


def test_log_this_unknown_exclude_name_is_allowed_with_var_keyword() -> None:
    @log_this(exclude=("api_key",))
    def call(**options: str) -> int:
        return 1

    assert call(api_key="x") == 1


# ============================================================================
# Foreign decorators survive re-decoration
# ============================================================================

def test_log_this_keeps_a_foreign_decorator_between_two_layers() -> None:
    import functools

    calls: list[int] = []

    def foreign(func):
        @functools.wraps(func)
        def inner(*args, **kwargs):
            calls.append(1)
            return func(*args, **kwargs)
        return inner

    @log_this
    def double(x: int) -> int:
        return x * 2

    again = log_this(foreign(double))

    assert again(2) == 4
    assert calls == [1]


def test_log_this_reapplied_layers_are_peeled() -> None:
    @log_this
    def work() -> int:
        return 1

    assert log_this(work).__wrapped__ is work.__wrapped__


def test_log_this_dict_argument_is_logged_in_insertion_order(caplog) -> None:
    @log_this
    def show(data: dict) -> int:
        return 0

    with caplog.at_level(logging.DEBUG):
        show({"z": 1, "a": 2, "m": 3})

    assert "{'z': 1, 'a': 2, 'm': 3}" in caplog.text


@pytest.mark.parametrize("is_async", [False, True])
def test_a_masked_value_is_not_in_the_failure_record(caplog, is_async: bool) -> None:
    def check(password: int) -> None:
        raise ValueError(f"bad password {password}")

    async def acheck(password: int) -> None:
        check(password)

    caplog.set_level(10)
    func = log_this(validate_call(acheck if is_async else check), exclude=("password",))
    for value in ("TOPSECRET", 123456789):
        with pytest.raises(Exception):
            asyncio.run(func(value)) if is_async else func(value)
    assert "TOPSECRET" not in caplog.text
    assert "123456789" not in caplog.text
    assert "exception messages hidden" in caplog.text
    assert "ValueError" in caplog.text


def test_not_callable() -> None:
    with pytest.raises(ParamError):
        log_this(42)


# ============================================================================
# The reserved "_validate_call" switch in records
# ============================================================================

@pytest.mark.parametrize("log_outside", [False, True])
def test_the_validation_switch_is_not_logged_while_on(caplog, log_outside: bool) -> None:
    def double(x: int, *, _validate_call: bool = True) -> int:
        return x * 2

    func = log_this(validate_call(double)) if log_outside else validate_call(log_this(double))

    with caplog.at_level(logging.DEBUG):
        func(1)
        func(2, _validate_call=True)

    assert "double(x=1)" in caplog.text
    assert "double(x=2)" in caplog.text
    assert "_validate_call" not in caplog.text


def test_a_switched_off_validation_is_logged(caplog) -> None:
    @log_this
    @validate_call
    def double(x: int, *, _validate_call: bool = True) -> int:
        return x * 2

    with caplog.at_level(logging.DEBUG):
        assert double("4", _validate_call=False) == "44"

    assert "x='4', _validate_call=False" in caplog.text


def test_the_validation_switch_is_not_in_the_failure_record(caplog) -> None:
    @log_this
    def fail(x: int, _validate_call=True) -> None:
        raise ValueError("boom")

    with caplog.at_level(logging.ERROR), pytest.raises(ValueError):
        fail(1)

    assert "fail(x=1) raised" in caplog.text


def test_the_validation_switch_is_not_logged_for_async(caplog) -> None:
    @log_this
    async def double(x: int, _validate_call: bool = True) -> int:
        return x * 2

    with caplog.at_level(logging.DEBUG):
        asyncio.run(double(1))

    assert "double(x=1)" in caplog.text
    assert "_validate_call" not in caplog.text


def test_a_parameter_of_that_name_with_another_type_is_logged(caplog) -> None:
    @log_this
    def show(_validate_call: str) -> None:
        pass

    with caplog.at_level(logging.DEBUG):
        show("data")

    assert "_validate_call='data'" in caplog.text
