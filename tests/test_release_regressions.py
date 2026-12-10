from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path
from typing import cast

import pytest

import colfit
from colfit import Align, Side, columnize, display_width, fit, pad, truncate
from colfit._cli import main

_PRIVATE = "synthetic-private-marker"


@pytest.mark.parametrize(
    "reference",
    ["\u00a9\u093e", "\u00a9\ufe0e\u093e", "\u00a9\u200d\u093e", "\u00a9\u093e\ufe0e"],
)
def test_a_spacing_mark_sets_a_floor_independently_of_emoji_style(reference: str) -> None:
    assert colfit.graphemes(reference) == [reference]
    assert display_width(reference) == 2


def test_a_fill_whose_result_cannot_fit_a_python_string_reports_memory_error() -> None:
    with pytest.raises(MemoryError):
        fit("", sys.maxsize, fill="e\u0301")


def test_unknown_values_and_types_are_not_in_messages() -> None:
    with pytest.raises(ValueError) as found:
        truncate("a", 0, side=cast(Side, _PRIVATE))
    assert _PRIVATE not in str(found.value)
    with pytest.raises(TypeError) as found_type:
        display_width(cast(str, type(_PRIVATE, (), {})()))
    assert _PRIVATE not in str(found_type.value)


def test_cli_parse_errors_do_not_quote_caller_values(capsys: pytest.CaptureFixture[str]) -> None:
    for args in (["-w", _PRIVATE, "x"], ["--" + _PRIVATE]):
        with pytest.raises(SystemExit) as status:
            main(args)
        assert status.value.code == 2
        out, err = capsys.readouterr()
        assert _PRIVATE not in err and not out


class TrickyText(str):
    def __len__(self) -> int:
        raise AssertionError("caller-specific text method")


class TrickyInt(int):
    def __lt__(self, _other: int) -> bool:
        raise AssertionError("caller-specific integer method")


def test_text_and_integer_arguments_are_read_as_immutable_values() -> None:
    assert display_width(TrickyText("az")) == 2
    assert pad("x", TrickyInt(2), align=cast(Align, TrickyText("left"))) == "x "
    assert columnize([TrickyText("x"), "y"], TrickyInt(6)) == "x  y"


@pytest.mark.parametrize("extra", [["--help"], ["--version"]])
def test_module_help_and_version_are_quiet_with_no_stdout_reader(extra: list[str]) -> None:
    parent = str(Path(colfit.__file__).resolve().parents[1])
    entry = (
        "import runpy,sys; sys.path.insert(0,sys.argv.pop(1)); "
        "runpy.run_module('colfit',run_name='__main__')"
    )
    reader, writer = os.pipe()
    os.close(reader)
    try:
        result = subprocess.run(
            [sys.executable, "-S", "-c", entry, parent, *extra],
            stdout=writer,
            stderr=subprocess.PIPE,
            timeout=30,
            check=False,
        )
    finally:
        os.close(writer)
    assert (result.returncode, result.stderr) == (0, b"")


def test_a_failed_pipe_redirect_releases_its_owned_descriptor(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from types import SimpleNamespace

    flags: list[int] = []

    class Output:
        def write(self, text: str) -> int:
            raise BrokenPipeError

        def fileno(self) -> int:
            return 9

    def redirect(source: int, destination: int) -> None:
        assert (source, destination) == (31, 9)
        raise OSError("synthetic redirect failure")

    fake = SimpleNamespace(
        devnull="<null>", O_WRONLY=1, open=lambda *_args: 31, dup2=redirect, close=flags.append
    )
    monkeypatch.setattr("colfit._cli.os", fake)
    monkeypatch.setattr("colfit._cli.sys", SimpleNamespace(stdout=Output(), stderr=Output()))
    with pytest.raises(OSError, match="synthetic redirect failure"):
        main(["abc"])
    assert flags == [31]


@pytest.mark.parametrize(
    "sequence",
    [
        "\u2764\u200d\u2764\ufe0e",
        "\u2764\ufe0e\u200d\u2764",
        "\u2764\U0001f3fd\ufe0e",
        "\u2764\ufe0e\U0001f3fd",
    ],
)
def test_text_presentation_selector_does_not_remove_emoji_structure(sequence: str) -> None:
    assert colfit.graphemes(sequence) == [sequence]
    assert display_width(sequence) == 2
    assert truncate(sequence, 1, ellipsis=".") == "."


def test_a_text_selector_still_narrows_a_single_emoji_base() -> None:
    text = "\u2764\ufe0e"
    assert display_width(text) == 1
    assert truncate(text, 1, ellipsis=".") == text


@pytest.mark.parametrize(
    "sequence",
    [
        "\u2764\u094d\u0915",
        "\u2764\u094d\u200d\u0915",
        "\u2764\u094d\u200d\u0915\ufe0e",
    ],
)
def test_a_nonemoji_base_joined_after_an_emoji_keeps_its_width(sequence: str) -> None:
    assert colfit.graphemes(sequence) == [sequence]
    assert display_width(sequence) == display_width("\u2764") + display_width("\u0915") == 2
    assert truncate(sequence, 1, ellipsis=".") == "."


@pytest.mark.parametrize(
    ("sequence", "width"),
    [
        ("1\ufe0f\u20e3\U0001f3fd", 4),
        ("\U0001f1ea\U0001f1f8\U0001f3fd", 4),
        ("\U0001f44d\U0001f3fd", 2),
    ],
)
def test_only_a_pictographic_base_absorbs_a_skin_tone(sequence: str, width: int) -> None:
    assert colfit.graphemes(sequence) == [sequence]
    assert display_width(sequence) == width
    assert truncate(sequence, width, ellipsis=".") == sequence
    assert truncate(sequence, width - 1, ellipsis=".") == "."
