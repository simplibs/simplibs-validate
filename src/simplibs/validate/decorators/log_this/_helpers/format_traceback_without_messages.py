import traceback


def format_traceback_without_messages(
    error: BaseException
) -> str:
    """Render the traceback of an exception without any exception message.

    Args:
        error: The exception, with its causes, contexts and grouped exceptions.

    Returns:
        The places in the code and the class names of the exceptions. No
        message, note or attribute of an exception is included.
    """

    lines: list[str] = []
    seen: set[int] = set()

    def add(current: BaseException) -> None:
        # 1. A chain can loop back to an exception already rendered
        if id(current) in seen:
            return
        seen.add(id(current))

        # 2. The earlier exception first, as Python prints it
        earlier = current.__cause__
        if earlier is None and not current.__suppress_context__:
            earlier = current.__context__
        if earlier is not None:
            add(earlier)

        # 3. The places, then only the name of the class
        lines.extend(traceback.format_tb(current.__traceback__))
        lines.append(f"{type(current).__qualname__}\n")

        # 4. The members of an exception group
        if isinstance(current, BaseExceptionGroup):
            for member in current.exceptions:
                add(member)

    add(error)
    return "".join(lines).rstrip("\n")


_DESIGN_NOTES = """
# format_traceback_without_messages — A Traceback That Cannot Carry a Secret

## Purpose
`exclude=` promises that a masked value never reaches the log. An exception message can
contain that value (a validation error reports what it got), and it may be shortened,
converted or embedded in other text, so searching and replacing it is not reliable.
Therefore no message is rendered at all. The frames show source lines, not values.
"""
