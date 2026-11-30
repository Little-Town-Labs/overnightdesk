# /// script
# dependencies = ["psycopg[binary]==3.3.1"]
#
# [tool.uv]
# exclude-newer = "2026-10-09T00:00:00Z"
# ///
"""Push SSSF attempts to the central `ringer` evidence table. Dry-run unless --apply.

Usage:
    uv run adws/adw_evidence_push.py [--db adws/adw_data/sssf.db] [--apply --env-file PATH --source-host CONFIRMED_HOST]

Reads `sssf.db` read-only, maps every finished attempt to a `ringer.attempts` row (no schema change; extra detail goes
in `notes`; the prompt is never sent, only its SHA-256), and with --apply inserts them with the INSERT-only writer
credential using ON CONFLICT DO NOTHING, so running it again sends nothing twice. A failed push changes nothing and
leaves every row in sssf.db for the next push.

Exit codes: 0 done (or dry run), 1 the evidence could not be read, 2 the push failed.
This is a protected `adw_*.py` file: no agent may edit it. A real write needs --apply, an explicit --env-file and an
explicit source host; no default reaches a database. The first real push needs the engineer's authorization.
"""

import argparse
import os
import socket
import sys
from pathlib import Path

from adw_modules import evidence_rows as ev
from adw_modules import pin_check


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--db", default="adws/adw_data/sssf.db")
    parser.add_argument("--env-file", default=None, help="required with --apply: the mode-600 file holding the writer credential")
    parser.add_argument("--source-host", default=None,
                        help="required with --apply, or RINGER_SOURCE_HOST in the env file; use a confirmed stable source identity")
    parser.add_argument("--apply", action="store_true", help="actually write; without it nothing is sent")
    args = parser.parse_args(argv)
    try:
        pin_check.require_clean(Path.cwd())
    except pin_check.DriftError as error:
        print(f"evidence push: {error}", file=sys.stderr)
        return 1

    secrets: list[str] = []
    host = args.source_host or socket.gethostname().split(".", 1)[0] or "unknown-host"
    creds = None
    if args.apply:
        # A bare --apply must never reach a database by default, and rows must never carry a guessed host name:
        # `attempt_uid` includes the host, so a second spelling would duplicate every row for good.
        if not args.env_file:
            print("evidence push: --apply needs --env-file naming the writer credential file", file=sys.stderr)
            return 2
        try:
            env = ev.parse_env_file(Path(args.env_file))
            host = args.source_host or env.get("RINGER_SOURCE_HOST", "").strip()
            if not host:
                raise ev.EvidenceError("--apply needs an explicit source host: pass --source-host "
                                       "or set RINGER_SOURCE_HOST in the env file")
            creds = ev.resolve_credentials(env)
            secrets = [creds.password]
        except ev.EvidenceError as error:
            print(ev.scrub(f"evidence push: {error}", secrets), file=sys.stderr)
            return 2
    try:
        collected = ev.rows_from_db(Path(args.db), host)
    except ev.EvidenceError as error:
        print(f"evidence push: {error}", file=sys.stderr)
        return 1
    rows = collected.rows
    print(f"evidence push: {len(rows)} attempt(s) ready, {collected.skipped_unfinished} skipped (phase not finished), "
          f"source host {host}")
    if not args.apply:
        print("evidence push: dry-run, nothing was sent; pass --apply (with --env-file and a source host) to write")
        return 0
    try:
        import psycopg
        inserted = 0
        with psycopg.connect(**creds.connect_kwargs()) as conn:
            with conn.cursor() as cursor:
                for row in rows:
                    cursor.execute(ev.INSERT_SQL, row)
                    inserted += max(cursor.rowcount, 0)
    except Exception as error:                      # a push failure must be loud, scrubbed, and change nothing local
        print(ev.scrub(f"evidence push: failed: {error}", secrets), file=sys.stderr)
        return 2
    print(f"evidence push: pushed {inserted} new of {len(rows)}; {len(rows) - inserted} already present")
    return 0


if __name__ == "__main__":
    sys.exit(main())
