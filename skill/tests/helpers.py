"""What several test files need: the places of the skill, and a way to run a script."""

import contextlib
import io
import sys
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / "skill" / "primer-package"
EXAMPLE = ROOT / "fixtures" / "valid" / "arithmetic-mean"
sys.path.insert(0, str(SKILL / "scripts"))


def run(script, *arguments: object) -> tuple[int, str]:
    """Runs a script with arguments and returns its exit code and output."""
    output = io.StringIO()
    with (
        mock.patch.object(sys, "argv", [script.__name__, *map(str, arguments)]),
        contextlib.redirect_stdout(output),
    ):
        code = script.main()
    return code, output.getvalue()
