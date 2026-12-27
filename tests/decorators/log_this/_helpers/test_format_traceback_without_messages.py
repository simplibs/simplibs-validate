from simplibs.validate.decorators.log_this._helpers import format_traceback_without_messages


def _caught(func) -> BaseException:
    try:
        func()
    except BaseException as error:
        return error
    raise AssertionError("nothing was raised")


def _chained() -> None:
    try:
        raise KeyError("SECRET-1")
    except KeyError as error:
        raise ValueError("SECRET-2") from error


def _context() -> None:
    try:
        raise KeyError("SECRET-1")
    except KeyError:
        raise ValueError("SECRET-2")


def _suppressed() -> None:
    try:
        raise KeyError("SECRET-1")
    except KeyError:
        raise ValueError("SECRET-2") from None


def _group() -> None:
    raise ExceptionGroup("SECRET-1", [ValueError("SECRET-2")])


def _loop() -> None:
    first, second = ValueError("SECRET-1"), KeyError("SECRET-2")
    first.__cause__, second.__cause__ = second, first
    raise first


def test_names_without_messages() -> None:
    for func, names in (
        (_chained, ("KeyError", "ValueError")),
        (_context, ("KeyError", "ValueError")),
        (_suppressed, ("ValueError",)),
        (_group, ("ExceptionGroup", "ValueError")),
        (_loop, ("KeyError", "ValueError")),
    ):
        text = format_traceback_without_messages(_caught(func))
        lines = text.splitlines()
        assert all(name in lines for name in names), text
        # the message of an exception is never its own line (frames show source code)
        assert not any(line.startswith(("ValueError:", "KeyError:", "ExceptionGroup:")) for line in lines)
    assert "KeyError" not in format_traceback_without_messages(_caught(_suppressed)).splitlines()
