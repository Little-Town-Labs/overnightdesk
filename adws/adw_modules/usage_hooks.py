"""Record one usage row per Pi call, from the Pi JSON stream, without editing upstream (R14).

`install()` wraps two upstream functions that are looked up by attribute at call time: `agents.execute`
(to know the phase) and `agent_pi.run` (to tee the event stream). Upstream's own accounting is untouched.
"""

from __future__ import annotations

import sqlite3
import threading
import time

from . import agent_pi, agents
from .data_types import EventRecord
from .usage_capture import StreamUsage
from .usage_db import ensure_schema, insert_attempt, insert_check_result, tokens_missing_attempts
from .utils import now_iso

_state = threading.local()


def _record(run, phase, request, acc: StreamUsage, attempt: int, started: str, wall_ms: int, error) -> None:
    row = acc.finish(request.model, request.thinking)
    if error is not None:
        row["tokens_missing"] = row["tokens_missing"] or int(row["input_tokens"] is None)
        row["missing_reason"] = "; ".join(filter(None, [row.get("missing_reason", ""), f"Pi call failed: {error}"]))
    row.update(adw_id=run.adw_id, phase_id=phase.phase_id, phase_name=phase.params.name, agent=phase.params.owner,
               attempt=attempt, pi_session_id=request.session_id, wall_ms=wall_ms, started_at=started, ended_at=now_iso())
    conn = sqlite3.connect(run.tracer.db_path)
    try:
        ensure_schema(conn)
        insert_attempt(conn, row)
    finally:
        conn.close()


def install() -> None:
    if getattr(agents, "_usage_hooks_installed", False):
        return
    original_execute, original_run = agents.execute, agent_pi.run
    original_window = agent_pi.context_window

    def context_window(provider: str, model_id: str) -> int:
        """Upstream reads ~/.pi/agent/models.json unconditionally, but only machines with custom models have one."""
        try:
            return original_window(provider, model_id)
        except FileNotFoundError:
            for listed_provider, listed_model, window in agent_pi._pi_catalog():
                if (listed_provider, listed_model) == (provider, model_id):
                    return window
            return 0

    def execute(run, phase, call):
        previous = getattr(_state, "current", None)
        _state.current = {"run": run, "phase": phase, "calls": 0}
        try:
            return original_execute(run, phase, call)
        finally:
            _state.current = previous

    def run_with_usage(request, on_event=None, on_spawn=None, on_exit=None):
        current = getattr(_state, "current", None)
        if current is None:                                   # outside an agent phase there is nothing to attribute
            return original_run(request, on_event=on_event, on_spawn=on_spawn, on_exit=on_exit)
        current["calls"] += 1
        attempt, acc, started, clock, error = current["calls"], StreamUsage(), now_iso(), time.monotonic(), None

        def tee(event: dict) -> None:
            acc.observe(event)
            if on_event:
                on_event(event)

        try:
            return original_run(request, on_event=tee, on_spawn=on_spawn, on_exit=on_exit)
        except BaseException as exc:
            error = exc
            raise
        finally:
            _record(current["run"], current["phase"], request, acc, attempt, started,
                    int((time.monotonic() - clock) * 1000), error)

    agents.execute, agent_pi.run, agent_pi.context_window = execute, run_with_usage, context_window
    agents._usage_hooks_installed = True


def record_checks(run, phase, results: dict) -> None:
    """Keep each executed check's outcome next to the usage rows, so a worker attempt's verdict can be the checks'."""
    conn = sqlite3.connect(run.tracer.db_path)
    try:
        ensure_schema(conn)
        for task_id, outcomes in results.items():
            for outcome in outcomes:
                insert_check_result(conn, {
                    "adw_id": run.adw_id, "phase_id": phase.phase_id, "phase_name": phase.params.name, "task_id": task_id,
                    "command": " ".join(outcome.argv), "returncode": outcome.returncode, "passed": int(outcome.passed),
                    "timed_out": int(outcome.timed_out), "output_tail": outcome.output_tail[-500:], "created_at": now_iso()})
    finally:
        conn.close()


def flag_missing(run) -> list[dict]:
    """Flag, in the console and the trace, every attempt whose token counts the stream did not provide."""
    conn = sqlite3.connect(run.tracer.db_path)
    try:
        ensure_schema(conn)
        missing = tokens_missing_attempts(conn, run.adw_id)
    finally:
        conn.close()
    if missing:
        names = ", ".join(f"{m['phase_name']}/{m['agent']}#{m['attempt']}" for m in missing)
        run.console.note(f"usage missing for {len(missing)} attempt(s): {names}")
        run.tracer.event(EventRecord(adw_id=run.adw_id, phase_id=run.phases[-1].phase_id if run.phases else "",
                                     type="log", name="usage_missing", payload={"attempts": missing}))
    return missing
