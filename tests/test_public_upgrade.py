from __future__ import annotations

import json
import os
import subprocess
import sys
import venv
from pathlib import Path

import pytest

_BASE_HASH = "f0fe810ff01bb7f71ff84141c27eca4b0733b1b0d9b9b965b82c7e368438d3c5"
_PROGRAM = r"""
import inspect
import json
import typing
from importlib.metadata import version
from pathlib import Path
import sys

import colfit as c

assert Path(c.__file__).resolve().is_relative_to(Path(sys.prefix).resolve()), c.__file__
public = {}
for name in c.__all__:
    obj = getattr(c, name)
    public[name] = str(inspect.signature(obj)) if inspect.isfunction(obj) else typing.get_args(obj)
results = [
    c.display_width("e\u0301\u65e5\x1b[31mred\x1b[0m"),
    c.graphemes("e\u0301\U0001f1ea\U0001f1f8"),
    c.truncate("abcdefgh", 6, side="middle"),
    c.pad("ab", 4, align="right"),
    c.fit("abcde", 4, ellipsis="."),
    c.wrap("a dog and cat", 6),
    c.columnize(["ok", "a", "cat"], 8),
]
assert c.__version__ == version("colfit")
print(json.dumps([c.__version__, public, results], sort_keys=True))
"""


def _run(*command: str, folder: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        list(command), cwd=folder, capture_output=True, text=True, timeout=180, check=True
    )


def test_upgrade_from_pypi_preserves_stable_consumers(tmp_path: Path) -> None:
    if os.environ.get("COLFIT_PYPI") != "1":
        pytest.skip("set COLFIT_PYPI=1 to test the published upgrade")
    path = os.environ.get("COLFIT_WHEEL")
    assert path is not None, "COLFIT_WHEEL is required to test the release upgrade"
    wheel = Path(path).resolve(strict=True)
    env = tmp_path / "consumer"
    venv.create(env, with_pip=True)
    win = sys.platform == "win32"
    bin_dir = env / ("Scripts" if win else "bin")
    python = str(bin_dir / ("python.exe" if win else "python"))
    cli = str(bin_dir / ("colfit.exe" if win else "colfit"))
    requirements = tmp_path / "baseline.txt"
    requirements.write_text(f"colfit==0.2.0 --hash=sha256:{_BASE_HASH}\n", encoding="ascii")
    _run(
        python,
        "-m",
        "pip",
        "install",
        "--no-cache-dir",
        "--no-deps",
        "--require-hashes",
        "-r",
        str(requirements),
        folder=tmp_path,
    )
    old = json.loads(_run(python, "-I", "-c", _PROGRAM, folder=tmp_path).stdout)
    assert old[0] == "0.2.0" and len(old[1]) == 10
    arguments = ("-w", "10", "--down", "a", "b", "c", "d", "e")
    baseline = _run(cli, *arguments, folder=tmp_path).stdout
    _run(
        python,
        "-m",
        "pip",
        "install",
        "--no-index",
        "--no-deps",
        "--upgrade",
        str(wheel),
        folder=tmp_path,
    )
    _run(python, "-m", "pip", "check", folder=tmp_path)
    new = json.loads(_run(python, "-I", "-c", _PROGRAM, folder=tmp_path).stdout)
    assert new[0] == "1.0.0" and old[1:] == new[1:]
    assert baseline == _run(cli, *arguments, folder=tmp_path).stdout
    assert baseline == _run(python, "-I", "-m", "colfit", *arguments, folder=tmp_path).stdout

    for command in ((cli,), (python, "-I", "-m", "colfit")):
        for sample in (("--help",), ("--version",), ("-w", "8", "a", "b")):
            reader, writer = os.pipe()
            os.close(reader)
            try:
                result = subprocess.run(
                    (*command, *sample),
                    cwd=tmp_path,
                    stdout=writer,
                    stderr=subprocess.PIPE,
                    timeout=30,
                    check=False,
                )
            finally:
                os.close(writer)
            assert result.returncode == 0 and result.stderr == b""
