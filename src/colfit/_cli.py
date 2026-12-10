"""Command line tool: lay out items given as arguments or read one per line from stdin."""

from __future__ import annotations

import argparse
import errno
import io
import os
import shutil
import sys
from collections.abc import Callable, Sequence
from typing import TYPE_CHECKING, NoReturn, TextIO, cast

from ._columns import Order, columnize

if TYPE_CHECKING:
    from _typeshed import SupportsWrite

_WINDOWS = sys.platform == "win32"


def _number(minimum: int) -> Callable[[str], int]:
    def parse(text: str) -> int:
        try:
            value = int(text)
        except ValueError:
            raise argparse.ArgumentTypeError("expected a whole number") from None
        if value < minimum:
            raise argparse.ArgumentTypeError(f"must be at least {minimum}")
        return value

    return parse


class _Parser(argparse.ArgumentParser):
    def _print_message(self, message: str | None, file: SupportsWrite[str] | None = None) -> None:
        if not message:
            return
        if file is sys.stdout:
            _write(cast(TextIO, sys.stdout), message)
        elif file is None or file is sys.stderr:
            _write(sys.stderr, message)
        else:
            file.write(message)

    def report(self, message: str) -> NoReturn:
        self.print_usage(sys.stderr)
        self._print_message(f"{self.prog}: error: {message}\n", sys.stderr)
        raise SystemExit(2)

    def error(self, message: str) -> NoReturn:
        for option in ("-w/--width", "-g/--gap"):
            for detail in ("must be at least 0", "must be at least 1", "expected a whole number"):
                if message == f"argument {option}: {detail}":
                    self.report(detail)
        self.report("invalid arguments; use --help")


def _parser() -> _Parser:
    from . import __version__

    parser = _Parser(
        prog="colfit",
        description="Lay items out in the most columns that fit the terminal. Without ITEM "
        "arguments, items are read one per line from standard input; empty lines are skipped.",
        epilog="examples:\n  colfit -w 40 apple fig cherry date elderberry\n  ls | colfit --down",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("items", nargs="*", metavar="ITEM", help="items to lay out")
    parser.add_argument(
        "-w", "--width", type=_number(1), metavar="COLS", help="total width (default: terminal)"
    )
    parser.add_argument(
        "-g", "--gap", type=_number(0), default=2, metavar="N", help="spaces between columns"
    )
    parser.add_argument(
        "-d", "--down", action="store_true", help="fill columns top to bottom, like ls"
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def _read_stdin() -> list[str]:
    if isinstance(sys.stdin, io.TextIOWrapper):
        # utf-8-sig drops the byte order mark some Windows editors write first.
        sys.stdin.reconfigure(encoding="utf-8-sig", errors="replace")
    text = sys.stdin.read().replace("\r\n", "\n").replace("\r", "\n")
    # Only line feeds separate items; any other control character is refused, as in ITEMs.
    return [line for line in text.split("\n") if line]


def _write(stream: TextIO, text: str) -> None:
    if isinstance(stream, io.TextIOWrapper):
        # A pipe on Windows defaults to a legacy code page.
        stream.reconfigure(encoding="utf-8", errors="replace")
    try:
        stream.write(text)
        stream.flush()
    except OSError as error:
        # Windows reports EINVAL rather than EPIPE when a reader goes away.
        if not isinstance(error, BrokenPipeError) and not (
            _WINDOWS and error.errno == errno.EINVAL
        ):
            raise
        destination = stream.fileno()
        devnull = os.open(os.devnull, os.O_WRONLY)
        try:
            os.dup2(devnull, destination)
        finally:
            os.close(devnull)


def main(argv: Sequence[str] | None = None) -> int:
    """Entry point for ``colfit`` and ``python -m colfit``; returns the exit code."""
    parser = _parser()
    args = parser.parse_args(sys.argv[1:] if argv is None else list(argv))
    width = args.width if args.width is not None else shutil.get_terminal_size().columns
    items = args.items or _read_stdin()
    order: Order = "columns" if args.down else "rows"
    try:
        text = columnize(items, max(width, 1), gap=args.gap, order=order)
    except ValueError as error:
        parser.report(str(error))
    except MemoryError:
        parser.report("not enough memory for this layout; try a smaller gap")
    _write(sys.stdout, text + "\n" if text else "")
    return 0
