"""Compare a project's `adws/` tree with the pin recorded when it was stamped. Stdlib only.

Every workflow calls `require_clean` before it does anything, so a tree that was edited after stamping refuses to run.
This is a weaker check than the one run from outside the project (`stamp.py verify` in the installed overlay), because
a modified copy of this file could pass itself; it catches accidents and casual edits, not a determined one. It does
not look at bytecode (`__pycache__`), so a planted `.pyc` is not detected by it or by the outside check.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

PIN = "adws/.sssf-stamp.json"


class DriftError(RuntimeError):
    """The stamped tree no longer matches its pin."""


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def verify(dest: Path) -> list[str]:
    """Differences between `dest/adws` and its recorded pin; empty means no drift."""
    dest = Path(dest)
    pin_path = dest / PIN
    try:
        recorded = json.loads(pin_path.read_text())["files"]
    except (OSError, ValueError, KeyError, TypeError) as error:
        return [f"no usable pin at {pin_path}: {error}"]
    problems = []
    for rel, digest in sorted(recorded.items()):
        path = dest / rel
        if path.is_symlink():
            problems.append(f"symlink: {rel}")
        elif not path.is_file():
            problems.append(f"missing: {rel}")
        elif _sha(path.read_bytes()) != digest:
            problems.append(f"modified: {rel}")
    adws = dest / "adws"
    for path in sorted(adws.rglob("*")):
        if path.is_dir() or "__pycache__" in path.parts:
            continue
        rel = path.relative_to(dest).as_posix()
        inner = path.relative_to(adws).as_posix()
        runtime = inner.startswith("adw_data/") and not inner.startswith("adw_data/prompt_engineering/")
        if rel not in recorded and rel != PIN and not runtime:
            problems.append(f"unrecorded: {rel}")
    return problems


def require_clean(dest: Path) -> None:
    problems = verify(dest)
    if problems:
        shown = "\n- ".join(problems[:10]) + (f"\n- ... and {len(problems) - 10} more" if len(problems) > 10 else "")
        raise DriftError(f"the adws tree has drifted from its stamp, so nothing will run:\n- {shown}\n"
                         "Restore it from git, or update it with `stamp.py update` from the installed overlay.")
