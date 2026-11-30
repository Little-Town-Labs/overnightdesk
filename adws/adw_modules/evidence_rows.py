"""Turn SSSF attempts into rows of the existing `ringer.attempts` evidence table (R13). Stdlib only.

The central table is fixed (24 insert columns, no schema change is allowed), so what it has no column for,
such as cache and reasoning tokens, cost and stop reason, travels as JSON in `notes`. Prompts are never sent:
`spec` is NULL and only a SHA-256 is kept. `attempt_uid` follows Ringer's algorithm exactly so a re-push
conflicts instead of duplicating.
"""

from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import stat
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable, Mapping

WORKER_ENGINE = "sssf-pi"
PATTERN = "sssf-spec-kit"
ORCHESTRATOR = "sssf"
VERIFY_METHOD = "sssf-gates"
WORKER_VERIFY_METHOD = "executed-check"        # Ringer's name for a verdict that is a command's exit status
LOG_SINK = "sssf-db"

ATTEMPT_COLUMNS: tuple[str, ...] = (
    "attempt_uid", "source_host", "logged_at", "log_sink", "fallback_reason", "run_id",
    "task_key", "pattern", "task_type", "orchestrator", "worker_engine", "model",
    "expected_model", "reported_model", "reasoning_effort", "shepherd_model",
    "verify_method", "verdict", "retry", "duration_ms", "worker_tokens", "notes",
    "spec", "spec_sha256",
)
INSERT_SQL: str = (
    f"INSERT INTO ringer.attempts ({', '.join(ATTEMPT_COLUMNS)}) VALUES ("
    + ", ".join(f"%({column})s" for column in ATTEMPT_COLUMNS)
    + ") ON CONFLICT DO NOTHING"
)
WORKER_AGENT = "implementation_worker"
_TASK_TYPES = {"implementation_worker": "code-feature", "quality_reviewer": "code-review", "speckit_planner": "planning",
               "analyzer": "analysis", "classifier": "classification"}
_TEXT_FIELDS = ("pattern", "task_type", "orchestrator", "worker_engine", "model", "expected_model", "reported_model",
                "reasoning_effort", "shepherd_model", "verify_method", "notes", "log_sink", "fallback_reason", "spec")


class EvidenceError(ValueError):
    """The evidence cannot be read, mapped, or sent."""


def attempt_uid(source_host: str, row: Mapping[str, Any]) -> str:
    identity = "|".join((source_host, row["logged_at"], row["run_id"], row["task_key"], row.get("worker_engine") or ""))
    return hashlib.sha256(identity.encode("utf-8")).hexdigest()


def _public_reason(reason: str | None) -> str | None:
    """Pi's error text is unfiltered stderr, so nothing after the failure marker leaves the machine, and nothing long."""
    if not reason:
        return reason
    marker = reason.find("Pi call failed")
    if marker >= 0:
        reason = reason[:marker] + "Pi call failed"
    return reason[:300]


def to_attempt_row(usage: Mapping[str, Any], *, phase_status: str | None, last_in_phase: bool, source_host: str,
                   spec_sha256: str | None, checks_passed: bool | None = None) -> dict[str, Any]:
    """Map one attempt. A worker's verdict is the executed checks' verdict, as in Ringer's `code-feature` rows, because
    the scoreboard counts it: a worker that wrote wrong code and finished cleanly must not look like a pass."""
    failed_call = "Pi call failed" in (usage.get("missing_reason") or "")
    passed = (phase_status == "success" and last_in_phase and not failed_call
              and usage.get("stop_reason") not in ("error", "aborted"))
    is_worker = usage["agent"] == WORKER_AGENT
    if is_worker:
        passed = passed and checks_passed is True
    notes = {key: usage.get(key) for key in (
        "input_tokens", "output_tokens", "cache_read_tokens", "cache_write_tokens", "reasoning_tokens", "stop_reason",
        "model_matches", "tokens_missing", "reported_thinking", "pi_session_id")}
    notes["missing_reason"] = _public_reason(usage.get("missing_reason"))
    notes.update(cost_usd=usage.get("total_cost"), phase=usage.get("phase_name"), attempt=usage.get("attempt"),
                 pi_duration_ms=usage.get("duration_ms"))
    row: dict[str, Any] = {
        "source_host": source_host, "logged_at": usage["ended_at"], "log_sink": LOG_SINK, "fallback_reason": None,
        "run_id": usage["adw_id"], "task_key": f"{usage['phase_name']}/{usage['agent']}", "pattern": PATTERN,
        "task_type": _TASK_TYPES.get(usage["agent"], "other"), "orchestrator": ORCHESTRATOR, "worker_engine": WORKER_ENGINE,
        "model": (usage.get("requested_model") or "").rpartition("/")[2] or None, "expected_model": None,
        "reported_model": usage.get("reported_model"), "reasoning_effort": usage.get("requested_thinking"),
        "shepherd_model": None, "verify_method": WORKER_VERIFY_METHOD if is_worker else VERIFY_METHOD, "verdict": "PASS" if passed else "FAIL",
        "retry": int(usage.get("attempt") or 1) > 1, "duration_ms": usage.get("wall_ms"),
        "worker_tokens": usage.get("total_tokens"),
        "notes": json.dumps(notes, sort_keys=True, separators=(",", ":")), "spec": None, "spec_sha256": spec_sha256,
    }
    row["attempt_uid"] = attempt_uid(source_host, row)
    validate_row(row)
    return {column: row.get(column) for column in ATTEMPT_COLUMNS}


def validate_row(row: Mapping[str, Any]) -> None:
    """The checks the central table's own client makes, so a bad row fails here and not mid-transaction."""
    for field_name in ("logged_at", "run_id", "task_key", "verdict", "source_host"):
        if not isinstance(row.get(field_name), str) or not row[field_name]:
            raise ValueError(f"missing/invalid {field_name}")
    try:
        datetime.fromisoformat(row["logged_at"])
    except ValueError as exc:
        raise ValueError(f"invalid logged_at: {exc}") from exc
    for field_name in ("duration_ms", "worker_tokens"):
        value = row.get(field_name)
        if value is not None and (isinstance(value, bool) or not isinstance(value, int) or not -(2**63) <= value <= 2**63 - 1):
            raise ValueError(f"{field_name} out of range: {value!r}")
    for field_name in _TEXT_FIELDS:
        if row.get(field_name) is not None and not isinstance(row[field_name], str):
            raise ValueError(f"{field_name} must be text")
    if row.get("retry") is not None and not isinstance(row["retry"], bool):
        raise ValueError(f"retry not boolean: {row['retry']!r}")
    if row.get("attempt_uid") and row["attempt_uid"] != attempt_uid(row["source_host"], row):
        raise ValueError("attempt_uid does not match the row's identity fields")


@dataclass
class Collected:
    rows: list[dict] = field(default_factory=list)
    skipped_unfinished: int = 0


def _prompt_hash(data_dir: Path, adw_id: str, agent: str) -> str | None:
    path = data_dir / "sessions" / adw_id / agent / "prompts" / "user.md"
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return None


def _checks_after(record: Mapping[str, Any], checks: Mapping[str, list[bool]]) -> bool | None:
    """True when every check of the checks phase that follows this worker phase passed; False when any failed or none ran."""
    if record["agent"] != WORKER_AGENT:
        return None
    adw = record["adw_id"]                      # a run id may contain underscores, so never split the phase id blindly
    head = f"{adw}_"
    if not record["phase_id"].startswith(head):
        return False
    seq = record["phase_id"][len(head):].split("_", 1)[0]
    if not seq.isdigit():
        return False
    prefix = f"{head}{int(seq) + 1:02d}_checks"
    outcomes = [passed for phase_id, flags in checks.items() if phase_id.startswith(prefix) for passed in flags]
    return bool(outcomes) and all(outcomes)


def rows_from_db(db_path: Path, source_host: str) -> Collected:
    """Every finished attempt in `sssf.db`, mapped. The database is opened read-only."""
    db_path = Path(db_path)
    try:
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    except sqlite3.OperationalError as exc:
        raise EvidenceError(f"cannot open {db_path} read-only: {exc}") from exc
    conn.row_factory = sqlite3.Row
    try:
        tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
        if "attempt_usage" not in tables:
            raise EvidenceError(f"{db_path} has no attempt_usage table; run a workflow first")
        checks: dict[str, list[bool]] = {}
        if "check_results" in tables:
            for r in conn.execute("SELECT phase_id, passed FROM check_results"):
                checks.setdefault(r["phase_id"], []).append(bool(r["passed"]))
        join = "LEFT JOIN phases p ON p.phase_id = u.phase_id" if "phases" in tables else ""
        status = "p.status" if join else "NULL"
        records = [dict(r) for r in conn.execute(
            f"SELECT u.*, {status} AS phase_status FROM attempt_usage u {join} ORDER BY u.adw_id, u.phase_id, u.agent, u.attempt")]
    except sqlite3.DatabaseError as exc:
        raise EvidenceError(f"cannot read {db_path}: {exc}") from exc
    finally:
        conn.close()
    last = {}
    for record in records:
        key = (record["adw_id"], record["phase_id"], record["agent"])
        last[key] = max(last.get(key, 0), record["attempt"])
    collected = Collected()
    for record in records:
        if record["phase_status"] in (None, "running"):
            collected.skipped_unfinished += 1
            continue
        key = (record["adw_id"], record["phase_id"], record["agent"])
        collected.rows.append(to_attempt_row(
            record, phase_status=record["phase_status"], last_in_phase=record["attempt"] == last[key],
            source_host=source_host, spec_sha256=_prompt_hash(db_path.parent, record["adw_id"], record["agent"]),
            checks_passed=_checks_after(record, checks)))
    return collected


# ── credentials ──────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class Credentials:
    host: str
    port: int
    user: str
    password: str
    dbname: str

    def connect_kwargs(self) -> dict[str, Any]:
        return {"host": self.host, "port": self.port, "user": self.user, "password": self.password,
                "dbname": self.dbname, "connect_timeout": 5}


def parse_env_file(path: Path) -> dict[str, str]:
    """KEY=VALUE lines, no shell. The file must not be readable by group or others."""
    path = Path(path)
    try:
        mode = stat.S_IMODE(path.stat().st_mode)
        text = path.read_text()
    except OSError as exc:
        raise EvidenceError(f"cannot read the env file {path}: {exc}") from exc
    if mode & 0o077:
        raise EvidenceError(f"the env file {path} must be mode 600, not {oct(mode)}")
    values = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.removeprefix("export ").partition("=")
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
            value = value[1:-1]
        values[key.strip()] = value
    return values


def resolve_credentials(env: Mapping[str, str]) -> Credentials:
    values = {s: env.get(f"RINGER_DB_{s}", "") or env.get(f"SUPABASE_DB_{s}", "") for s in ("HOST", "PORT", "USER", "PASSWORD", "NAME")}
    missing = [f"RINGER_DB_{s}" for s, v in values.items() if not v]
    if missing:
        raise EvidenceError(f"missing database settings: {', '.join(missing)}")
    try:
        port = int(values["PORT"])
    except ValueError as exc:
        raise EvidenceError("RINGER_DB_PORT is not an integer") from exc
    return Credentials(values["HOST"], port, values["USER"], values["PASSWORD"], values["NAME"])


def scrub(text: str, secrets: Iterable[str]) -> str:
    for secret in secrets:
        if secret:
            text = text.replace(secret, "***")
    return text
