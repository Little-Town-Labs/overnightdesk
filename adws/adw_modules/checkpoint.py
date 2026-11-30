"""Run a task's lead-confirmed checks for real (R5).

Commands come from the `## Task checks` section of `delivery.md`, one bullet per command:
    - T4: `python3 -m unittest discover -s tests`
They run without a shell, with stdin closed, in the builder's worktree. A task with no checks is an
error: the test phase must never pass because nothing ran.
"""

from __future__ import annotations

import os
import re
import shlex
import signal
import subprocess
from dataclasses import dataclass
from pathlib import Path

from .guards import require_real_quality

TAIL_CHARS = 4000
_TASK_ID = re.compile(r"^T\d+$")
_OPERATORS = frozenset({";", "&&", "||", "|", ">", "<", "&", ">>", "2>&1"})


class CheckError(ValueError):
    """The task's checks are missing, ambiguous, or cannot be run as written."""


@dataclass(frozen=True)
class CheckResult:
    argv: tuple[str, ...]
    returncode: int
    passed: bool
    output_tail: str
    timed_out: bool = False


def parse_task_checks(delivery_text: str | None, task_id: str) -> list[list[str]]:
    if not delivery_text or not _TASK_ID.match(task_id or ""):
        raise CheckError("no delivery text or an invalid task id")
    lines = delivery_text.splitlines()
    starts = [i for i, line in enumerate(lines) if line.strip() == "## Task checks"]
    if len(starts) != 1:
        raise CheckError("`delivery.md` needs exactly one `## Task checks` section")
    commands: list[list[str]] = []
    for line in lines[starts[0] + 1:]:
        if line.startswith("#"):
            break
        match = re.match(r"^- (T\d+): `([^`]*)`\s*$", line.strip())
        if not match or match.group(1) != task_id:
            continue
        try:
            argv = shlex.split(match.group(2))
        except ValueError as error:
            raise CheckError(f"{task_id}: cannot parse `{match.group(2)}`: {error}") from error
        if not argv:
            raise CheckError(f"{task_id}: an empty command")
        bad = [token for token in argv if token in _OPERATORS]
        if bad:
            raise CheckError(f"{task_id}: `{bad[0]}` needs a shell, and checks run without one")
        commands.append(argv)
    if not commands:
        raise CheckError(f"{task_id}: no checks in `## Task checks`")
    return commands


def operator_env() -> dict[str, str]:
    """The engineer's environment, without the ADW's own virtualenv.

    Workflows run under `uv run`, which puts an ephemeral venv first on PATH and sets VIRTUAL_ENV. That venv
    holds the ADW's dependencies, not the project's, so a check that resolves `python3` through it would test
    the wrong interpreter. This mirrors upstream's `operator_env` in stdlib code.
    """
    env = os.environ.copy()
    venv = env.pop("VIRTUAL_ENV", "")
    if venv:
        venv_bin = str(Path(venv) / "bin")
        env["PATH"] = os.pathsep.join(p for p in env.get("PATH", "").split(os.pathsep) if p and p != venv_bin)
    return env


def run_check(argv: list[str], cwd: Path, timeout_s: float = 600) -> CheckResult:
    try:
        process = subprocess.Popen(argv, cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT, text=True, start_new_session=True, env=operator_env())
    except OSError as error:
        return CheckResult(tuple(argv), 127, False, str(error))
    try:
        output, _ = process.communicate(timeout=timeout_s)
        timed_out = False
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)
        output, _ = process.communicate()
        timed_out = True
    code = process.returncode
    return CheckResult(tuple(argv), code, code == 0 and not timed_out, (output or "")[-TAIL_CHARS:], timed_out)


def run_task_checks(delivery_text: str | None, task_id: str, cwd: Path, timeout_s: float = 600) -> list[CheckResult]:
    """Parse, refuse placeholders, then run every check even after a failure."""
    commands = parse_task_checks(delivery_text, task_id)
    require_real_quality({f"{task_id}#{i}": argv for i, argv in enumerate(commands, 1)})
    return [run_check(argv, cwd, timeout_s) for argv in commands]
