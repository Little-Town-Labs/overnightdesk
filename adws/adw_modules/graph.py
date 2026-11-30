"""Graph evidence gate, enforced by code (R2, R3).

The planner proposes evidence; this module checks it against `codebase-memory-mcp` and the
worktree. It runs as a code step, not as an agent gate: an index that is not ready cannot be fixed
by re-prompting an agent.
"""

from __future__ import annotations

import json
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Callable

Runner = Callable[[str, dict], dict]
_KINDS = ("path", "symbol")
PAGE_SIZE = 200               # search_graph truncates at its limit and sets has_more
MAX_PAGES = 25


class GraphError(RuntimeError):
    """The graph could not be read, or the project could not be identified."""


@dataclass(frozen=True)
class GraphStatus:
    project: str
    status: str
    nodes: int
    edges: int


def graph_required(classification: tuple[str, str, str] | None) -> bool:
    """Brownfield feature and system work needs the graph; unknown classifications fail closed."""
    if classification is None:
        return True
    context, scale, _risk = classification
    return context == "brownfield" and scale in ("feature", "system")


def real_runner(tool: str, args: dict, binary: str = "codebase-memory-mcp", timeout: float = 120) -> dict:
    """Call the CLI. Arguments go in as JSON on stdin; only stdout is parsed (logs are on stderr)."""
    try:
        result = subprocess.run([binary, "cli", tool], input=json.dumps(args), capture_output=True,
                                text=True, timeout=timeout, check=False)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise GraphError(f"codebase-memory-mcp {tool} could not run: {error}") from error
    if result.returncode != 0:
        raise GraphError(f"codebase-memory-mcp {tool} exited {result.returncode}: {result.stderr.strip()[-300:]}")
    try:
        parsed = json.loads(result.stdout)
    except json.JSONDecodeError as error:
        raise GraphError(f"codebase-memory-mcp {tool} printed no JSON: {error}") from error
    if not isinstance(parsed, dict):
        raise GraphError(f"codebase-memory-mcp {tool} printed {type(parsed).__name__}, not an object")
    return parsed


def resolve_project(repo_root: Path, projects: list[dict], explicit: str | None) -> str:
    """A worktree is its own project, and one root can have several. Never guess between them."""
    names = [p.get("name") for p in projects]
    if explicit:
        if explicit not in names:
            raise GraphError(f"graph project `{explicit}` is not indexed")
        return explicit
    root = repo_root.resolve()
    matches = [p["name"] for p in projects if p.get("root_path") and Path(p["root_path"]).resolve() == root]
    if len(matches) > 1:
        raise GraphError(f"ambiguous graph project for {root}: {matches}; pass an explicit project")
    if not matches:
        raise GraphError(f"{root} is not indexed; run index_repository on it or pass an explicit project")
    return matches[0]


def read_status(runner: Runner, project: str) -> GraphStatus:
    raw = runner("index_status", {"project": project})
    try:
        return GraphStatus(project=str(raw["project"]), status=str(raw["status"]),
                           nodes=int(raw.get("nodes", 0)), edges=int(raw.get("edges", 0)))
    except (KeyError, TypeError, ValueError) as error:
        raise GraphError(f"index_status returned an unexpected shape: {raw!r}") from error


def _verify(item: object, runner: Runner, project: str, repo_root: Path) -> str | None:
    """None when the item checks out, else why not."""
    if not isinstance(item, dict) or item.get("kind") not in _KINDS or not item.get("value"):
        return f"evidence item {item!r} needs a kind of path or symbol and a value"
    kind, value = item["kind"], str(item["value"])
    if kind == "path":
        path = PurePosixPath(value)
        if path.is_absolute() or ".." in path.parts:
            return f"path evidence `{value}` is not repo-relative"
        return None if (repo_root / value).exists() else f"path evidence `{value}` does not exist"
    name = value.split(".")[-1]
    for page in range(MAX_PAGES):
        found = runner("search_graph", {"project": project, "name_pattern": f"^{re.escape(name)}$",
                                        "limit": PAGE_SIZE, "offset": page * PAGE_SIZE})
        hits = [r.get("qualified_name", "") for r in found.get("results", [])]
        if any(q == value or q.endswith("." + value) for q in hits):
            return None
        if not found.get("has_more"):
            return f"symbol evidence `{value}` is not in the graph"
    return f"symbol evidence `{value}` could not be found within {MAX_PAGES * PAGE_SIZE} matches; cite a longer qualified name"


def graph_violations(classification: tuple[str, str, str] | None, runner: Runner, project: str,
                     repo_root: Path, evidence: list[dict]) -> list[str]:
    if not graph_required(classification):
        return []
    try:
        status = read_status(runner, project)
        if status.status != "ready":
            return [f"graph status for `{project}` is `{status.status}`, not ready"]
        if not evidence:
            return ["graph evidence is empty; cite at least one path or symbol"]
        problems = [_verify(item, runner, project, repo_root) for item in evidence]
    except GraphError as error:
        return [f"graph gate could not complete: {error}"]
    return [p for p in problems if p]
