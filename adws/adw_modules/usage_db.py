"""The `attempt_usage` table in sssf.db: one row per Pi call (R14). Stdlib only."""

from __future__ import annotations

import sqlite3

COLUMNS = (
    "adw_id", "phase_id", "phase_name", "agent", "attempt", "pi_session_id",
    "requested_model", "requested_thinking", "reported_provider", "reported_model", "reported_thinking", "model_matches",
    "assistant_messages", "input_tokens", "output_tokens", "cache_read_tokens", "cache_write_tokens", "reasoning_tokens",
    "total_tokens", "input_cost", "output_cost", "cache_read_cost", "cache_write_cost", "total_cost",
    "duration_ms", "wall_ms", "stop_reason", "tokens_missing", "missing_reason", "started_at", "ended_at",
)

_DDL = """
CREATE TABLE IF NOT EXISTS attempt_usage (
  adw_id TEXT NOT NULL, phase_id TEXT NOT NULL, phase_name TEXT, agent TEXT NOT NULL, attempt INTEGER NOT NULL,
  pi_session_id TEXT,
  requested_model TEXT, requested_thinking TEXT,
  reported_provider TEXT, reported_model TEXT, reported_thinking TEXT, model_matches INTEGER,
  assistant_messages INTEGER,
  input_tokens INTEGER, output_tokens INTEGER, cache_read_tokens INTEGER, cache_write_tokens INTEGER,
  reasoning_tokens INTEGER, total_tokens INTEGER,
  input_cost REAL, output_cost REAL, cache_read_cost REAL, cache_write_cost REAL, total_cost REAL,
  duration_ms INTEGER, wall_ms INTEGER, stop_reason TEXT,
  tokens_missing INTEGER NOT NULL DEFAULT 0, missing_reason TEXT,
  started_at TEXT, ended_at TEXT,
  PRIMARY KEY (adw_id, phase_id, agent, attempt)
);
CREATE TABLE IF NOT EXISTS check_results (
  adw_id TEXT NOT NULL, phase_id TEXT NOT NULL, phase_name TEXT, task_id TEXT NOT NULL, command TEXT NOT NULL,
  returncode INTEGER, passed INTEGER NOT NULL, timed_out INTEGER NOT NULL DEFAULT 0, output_tail TEXT, created_at TEXT,
  PRIMARY KEY (phase_id, task_id, command)
);
"""


def ensure_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(_DDL)
    conn.commit()


def insert_attempt(conn: sqlite3.Connection, row: dict) -> None:
    values = [row.get(column) for column in COLUMNS]
    conn.execute(f"INSERT INTO attempt_usage ({', '.join(COLUMNS)}) VALUES ({', '.join('?' * len(COLUMNS))})", values)
    conn.commit()


def insert_check_result(conn: sqlite3.Connection, row: dict) -> None:
    columns = ("adw_id", "phase_id", "phase_name", "task_id", "command", "returncode", "passed", "timed_out",
               "output_tail", "created_at")
    conn.execute(f"INSERT OR REPLACE INTO check_results ({', '.join(columns)}) VALUES ({', '.join('?' * len(columns))})",
                 [row.get(c) for c in columns])
    conn.commit()


def tokens_missing_attempts(conn: sqlite3.Connection, adw_id: str) -> list[dict]:
    cursor = conn.execute("SELECT phase_name, agent, attempt, missing_reason FROM attempt_usage "
                          "WHERE adw_id = ? AND tokens_missing = 1 ORDER BY phase_id, attempt", (adw_id,))
    return [dict(zip(("phase_name", "agent", "attempt", "missing_reason"), r)) for r in cursor.fetchall()]
