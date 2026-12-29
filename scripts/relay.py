#!/usr/bin/env python3
"""Advisory notes between two trusted agents on one local machine.

Use a private folder per pair, never a live synced or network folder. Roles
and run IDs help coordinate concurrent runs. They do not authenticate agents.
No message grants authority or runs an action.
"""

import argparse
from contextlib import closing
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import sqlite3
import sys


TRANSITIONS = {
    "take": ("claimed", {"open"}),
    "reply": ("replied", {"claimed"}),
    "hold": ("pausing", {"open", "claimed"}),
    "ack": ("paused", {"pausing"}),
    "decline": ("open", {"pausing"}),
    "revise": ("open", {"open", "paused", "replied"}),
    "close": ("closed", {"open", "paused", "replied"}),
}


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="private folder for one pair")
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("inbox", help="list pending notes without consuming them").add_argument(
        "role", choices=("prime", "peer")
    )
    actions.add_parser("changes", help="show the latest state of changed IDs, without note text").add_argument(
        "--since", type=int, help="last cursor handled for this pair (default: open work)"
    )
    watch = actions.add_parser("watch", help="read one watch, or record a source check at its current revision")
    watch.add_argument("id")
    watch.add_argument("rev", type=int, nargs="?", help="use 0 to start a new watch")
    watch.add_argument("state", nargs="?", choices=("start", "ok", "failed", "end"))
    watch.add_argument("--next", dest="due", help="next expected check in UTC (YYYY-MM-DDTHH:MMZ)")
    watch.add_argument("--grace", type=int, help="acceptable lateness in minutes")
    actions.add_parser("audit", help="list all unfinished notes").add_argument(
        "--brief", action="store_true", help="list open note timestamps and active watches without message bodies"
    )
    actions.add_parser("prune", help="clear note bodies 7 days after closure, keeping retired IDs")
    for action, help_text in (
        ("show", "read the current note, even when held or closed"),
        ("request", "prime opens a new ID at revision 1"),
        ("offer", "peer sends an observation directly to the prime's inbox"),
        ("take", "peer claims work with a unique run ID before starting"),
        ("reply", "peer returns a result or blocker for a claimed request"),
        ("hold", "prime requests a pause and waits for acknowledgment"),
        ("ack", "peer confirms a stop and records any prior action"),
        ("decline", "peer rejects an invalid hold, preserving any existing claim"),
        ("revise", "prime replaces the brief and opens it again, clearing any reply"),
        ("close", "prime retires the ID permanently"),
    ):
        cmd = actions.add_parser(action, help=help_text)
        cmd.add_argument("id")
        if action in TRANSITIONS:
            cmd.add_argument("rev", type=int, help="current revision from inbox or show")
        if action in ("take", "reply", "ack", "decline"):
            cmd.add_argument("run_id", metavar="RUN-ID")
        if action == "revise":
            cmd.add_argument("--resume", action="store_true", help="reopen a paused job after the person agrees")
        if action in ("request", "offer", "reply", "ack", "revise"):
            cmd.add_argument("text", nargs=argparse.REMAINDER, help="one note, or - to read stdin")
    args = parser.parse_args()
    for key in ("id", "run_id"):
        if hasattr(args, key) and not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}", getattr(args, key)):
            parser.error("use a short ID like T17 or travel-2026-12-25")
    if hasattr(args, "text"):
        # REMAINDER keeps literal notes like --help. Also accept the flag after REV.
        if args.action == "revise" and not args.resume and len(args.text) == 2 and args.text[0] == "--resume":
            args.resume, args.text = True, args.text[1:]
        if len(args.text) != 1:
            parser.error("supply one quoted note or use - for stdin")
        args.text = sys.stdin.read() if args.text[0] == "-" else args.text[0]
        if not args.text.strip():
            parser.error("provide a nonempty note")
    args.creates = args.action in ("request", "offer") or (args.action == "watch" and args.state == "start")
    return args


def ensure_watches(db):
    db.execute("""CREATE TABLE IF NOT EXISTS watches (
        id TEXT PRIMARY KEY, rev INTEGER, state TEXT, next_utc TEXT, grace_minutes INTEGER,
        last_success TEXT, last_report TEXT)""")


def watch(db, a):
    ensure_watches(db)
    query = "SELECT * FROM watches WHERE id = ?"
    row = db.execute(query, (a.id,)).fetchone()
    if a.state is None:
        if a.rev is not None or a.due is not None or a.grace is not None or not row:
            raise ValueError("read an existing watch by ID alone")
        return dict(row)
    if a.rev != (row["rev"] if row else 0) or (row and row["state"] == "end"):
        raise ValueError("stale or retired watch, read the current watch before continuing")
    if (a.state == "start") != (row is None):
        raise ValueError("use start once per watch")
    if (a.state in ("start", "ok")) != (a.due is not None):
        raise ValueError("supply --next only for start and successful checks")
    if (a.state == "start") != (a.grace is not None) or (a.grace is not None and a.grace < 0):
        raise ValueError("give a nonnegative --grace in minutes when starting a watch")
    now = datetime.now(timezone.utc)
    if a.due is not None:
        due = datetime.strptime(a.due, "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc)
        if due <= now:
            raise ValueError("next check must be in the future")
        grace = a.grace if not row else row["grace_minutes"]
        if grace > (datetime.max.replace(tzinfo=timezone.utc) - due).total_seconds() // 60:
            raise ValueError("grace period exceeds the calendar")
        a.due = due.strftime("%Y-%m-%d %H:%M:%S")
    stamp = now.strftime("%Y-%m-%d %H:%M:%S")
    if not row:
        db.execute("INSERT INTO watches VALUES (?, 1, 'start', ?, ?, NULL, NULL)", (a.id, a.due, a.grace))
    else:
        db.execute("""UPDATE watches SET rev = rev + 1, state = ?, next_utc = COALESCE(?, next_utc),
            last_success = CASE WHEN ? = 'ok' THEN ? ELSE last_success END,
            last_report = CASE WHEN ? = 'end' THEN last_report ELSE ? END WHERE id = ?""",
            (a.state, a.due, a.state, stamp, a.state, stamp, a.id))
    return dict(db.execute(query, (a.id,)).fetchone())


def changes(db, since):
    # Backfill old databases once. Keep just one position per note or watch.
    # Wall times can tie. Pruning and on-time checks shouldn't wake a reader.
    db.execute("BEGIN IMMEDIATE")
    columns = {row[1] for row in db.execute("PRAGMA table_info(positions)")}
    if "kind" not in columns:
        if columns and columns != {"seq", "id"}:
            raise ValueError("unknown positions table, check the relay version")
        ensure_watches(db)
        if columns:  # Early readers indexed notes only. Keep their saved cursors valid.
            db.execute("DROP TRIGGER IF EXISTS added")
            db.execute("DROP TRIGGER IF EXISTS updated")
            db.execute("ALTER TABLE positions RENAME TO note_positions")
        db.execute("""CREATE TABLE positions (seq INTEGER PRIMARY KEY AUTOINCREMENT,
            kind TEXT, id TEXT, UNIQUE(kind, id))""")
        for table in ("notes", "watches"):
            if columns and table == "notes":
                db.execute("INSERT INTO positions SELECT seq, 'notes', id FROM note_positions")
                db.execute("DROP TABLE note_positions")
            else:
                db.execute(f"INSERT INTO positions(kind, id) SELECT '{table}', id FROM {table} ORDER BY id")
            for event in ("INSERT", "UPDATE OF rev"):
                condition = ""
                if table == "watches" and event != "INSERT":
                    condition = """WHEN NEW.state != OLD.state OR
                        CURRENT_TIMESTAMP > datetime(OLD.next_utc, OLD.grace_minutes || ' minutes')"""
                db.execute(f"""CREATE TRIGGER {table}_{event.split()[0]} AFTER {event} ON {table}
                    {condition} BEGIN
                    INSERT OR REPLACE INTO positions(kind, id) VALUES ('{table}', NEW.id);
                END""")
    cursor = db.execute("SELECT COALESCE(MAX(seq), 0) FROM positions").fetchone()[0]
    if since is not None and not 0 <= since <= cursor:
        raise ValueError("invalid cursor for this pair, read changes without --since")
    notes = db.execute("""SELECT notes.id, rev, status, updated_utc FROM positions JOIN notes USING (id)
        WHERE kind = 'notes' AND seq > ? AND (? OR status != 'closed') ORDER BY seq""",
        (since or 0, since is not None))
    watches = db.execute("""SELECT watches.*,
        CASE WHEN state != 'end' AND CURRENT_TIMESTAMP > datetime(next_utc, grace_minutes || ' minutes')
             THEN 'overdue' WHEN state = 'failed' THEN 'failed' END AS issue
        FROM watches JOIN positions USING (id)
        WHERE kind = 'watches' AND (issue IS NOT NULL OR (seq > ? AND (? OR state != 'end')))
        ORDER BY next_utc, id""", (since or 0, since is not None))
    return {"cursor": cursor, "changes": [dict(row) for row in notes], "watches": [dict(row) for row in watches]}


def exchange(db, a):
    if a.action == "changes":
        return changes(db, a.since)
    if a.action == "audit" and a.brief:
        return changes(db, None)
    if a.action == "audit":
        return [dict(row) for row in db.execute("SELECT * FROM notes WHERE status != 'closed' ORDER BY updated_utc, id")]
    if a.action == "inbox":
        statuses = ("pausing", "open") if a.role == "peer" else ("paused", "replied")
        rows = db.execute("""SELECT * FROM notes WHERE status IN (?, ?)
            ORDER BY status = 'pausing' DESC, updated_utc, id""", statuses)
        return [dict(row) for row in rows]

    # Serialize the fresh read and the state change, including the first insert.
    if a.action != "show":
        db.execute("BEGIN IMMEDIATE")
    if a.action == "prune":
        changed = db.execute("""UPDATE notes SET request = NULL, reply = NULL, run_id = NULL
            WHERE status = 'closed' AND (request IS NOT NULL OR reply IS NOT NULL)
            AND updated_utc <= datetime('now', '-7 days')""")
        return {"pruned": changed.rowcount}
    if a.creates:
        db.execute("""CREATE TABLE IF NOT EXISTS notes (
            id TEXT PRIMARY KEY, rev INTEGER, status TEXT, run_id TEXT, request TEXT, reply TEXT,
            updated_utc TEXT DEFAULT CURRENT_TIMESTAMP)""")
    if a.action == "watch":
        return watch(db, a)
    if a.action in ("request", "offer"):
        new = ("open", a.text, None) if a.action == "request" else ("replied", None, a.text)
        db.execute("INSERT OR IGNORE INTO notes (id, rev, status, request, reply) VALUES (?, 1, ?, ?, ?)",
                   (a.id, *new))
    query = "SELECT * FROM notes WHERE id = ?"
    row = db.execute(query, (a.id,)).fetchone()
    if not row:
        raise ValueError("unknown ID")
    note = dict(row)
    if a.action == "show":
        return note
    if a.action in ("request", "offer"):
        if note["status"] == "closed":
            raise ValueError("retired ID")
        if note["rev"] != 1 or (note["status"], note["request"], note["reply"]) != new:
            raise ValueError("ID already in use, read the current note with show")
        return note

    status, allowed = TRANSITIONS[a.action]
    run, brief, reply = note["run_id"], note["request"], note["reply"]
    if a.action == "take":
        run = a.run_id
    elif a.action == "revise":
        if not a.resume and a.text.startswith("RESUME "):
            raise ValueError("cannot use the RESUME prefix without --resume")
        run, brief, reply = None, ("RESUME " if a.resume else "") + a.text, None
    elif a.action in ("reply", "ack", "decline"):
        if run is not None and run != a.run_id:
            raise ValueError("run ID does not match the claim")
        if a.action == "decline":
            status = "claimed" if run else "open"
        else:
            run, reply = a.run_id, a.text
    previous = (note["status"], note["run_id"], note["request"], note["reply"])
    # A successful take must mean this invocation acquired the claim.
    if a.action not in ("take", "decline") and 0 < a.rev == note["rev"] - 1 and (status, run, brief, reply) == previous:
        return note  # Exact retry of the most recent change.
    if a.rev != note["rev"]:
        raise ValueError("stale revision, read the current note with show")
    if note["status"] not in allowed:
        raise ValueError(f"cannot {a.action} a {note['status']} note")
    if a.action == "revise" and a.resume != (note["status"] == "paused"):
        if a.resume:
            raise ValueError("--resume requires an acknowledged hold")
        raise ValueError("job is paused, use revise --resume only after the person approves")
    db.execute("""UPDATE notes SET rev = rev + 1, status = ?, run_id = ?, request = ?, reply = ?,
                  updated_utc = CURRENT_TIMESTAMP WHERE id = ?""", (status, run, brief, reply, a.id))
    return dict(db.execute(query, (a.id,)).fetchone())


def main():
    a = arguments()
    if os.name != "posix":
        raise ValueError("the relay requires a POSIX host")
    os.umask(0o077)
    if a.creates:
        a.folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    info = a.folder.lstat()
    if not a.folder.is_dir() or a.folder.is_symlink() or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise ValueError("choose a private folder owned by you (mode 700)")
    path = a.folder / "relay.sqlite3"
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError("expected a regular file")
    if path.exists():
        info = path.stat()
        if info.st_uid != os.getuid() or info.st_mode & 0o077:
            raise ValueError("expected a private relay database")
    elif not a.creates:
        raise ValueError("expected a local relay database, start with request, offer or a watch")
    with closing(sqlite3.connect(path)) as db, db:
        db.row_factory = sqlite3.Row
        result = exchange(db, a)
    print(json.dumps(result))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, sqlite3.Error) as error:
        sys.exit(f"relay: {error}")
