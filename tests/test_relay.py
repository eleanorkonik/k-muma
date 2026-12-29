"""Run with python3 tests/test_relay.py. All data stays in temporary directories."""

from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest


class RelayTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name) / "pair"

    def invoke(self, *args, data=""):
        return subprocess.run(
            [sys.executable, Path(__file__).resolve().parents[1] / "scripts/relay.py", self.folder, *map(str, args)],
            capture_output=True, text=True, timeout=10, input=data,
        )

    def call(self, *args):
        result = self.invoke(*args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def reject(self, *args):
        result = self.invoke(*args)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_changes_are_compact_repeatable_and_local_to_each_reader(self):
        def short(note):
            return {k: note[k] for k in ("id", "rev", "status", "updated_utc")}

        note = self.call("request", "A", "private brief")
        first = self.call("changes")
        self.assertEqual(first["changes"], [short(note)])
        after = ("changes", "--since", first["cursor"])
        self.call("request", "A", "private brief")
        self.assertEqual(self.call(*after), dict(first, changes=[]))
        self.call("take", "A", 1, "worker")
        update = self.call("offer", "B", "private update")
        hold = self.call("hold", "A", 2)
        next_read = self.call(*after)
        self.assertEqual(next_read["changes"], [short(update), short(hold)])
        self.assertEqual(self.call(*after), next_read)
        self.assertEqual(self.call("inbox", "peer")[0]["status"], "pausing")
        retired = self.call("close", "B", 1)
        closed = self.call("changes", "--since", next_read["cursor"])
        self.assertEqual(closed["changes"], [short(retired)])
        self.assertEqual(self.call("audit", "--brief")["changes"], [short(hold)])
        self.reject("changes", "--since", closed["cursor"] + 1)
        self.reject("changes", "--since", -1)

    def test_upgrade_preserves_note_cursor_and_adds_same_id_watch(self):
        self.call("request", "A", "private")
        self.call("watch", "A", 0, "start", "--next", "2099-01-01T12:00Z", "--grace", 30)
        db = sqlite3.connect(self.folder / "relay.sqlite3")
        with db:
            db.executescript("""
                CREATE TABLE positions (seq INTEGER PRIMARY KEY AUTOINCREMENT, id TEXT UNIQUE);
                INSERT INTO positions VALUES (7, 'A');
                CREATE TRIGGER updated AFTER UPDATE OF rev ON notes BEGIN
                    INSERT OR REPLACE INTO positions(id) VALUES (NEW.id);
                END;
            """)
        db.close()
        self.reject("changes", "--since", 99)
        read = self.call("changes", "--since", 7)
        self.assertEqual(read["changes"], [])
        self.assertEqual(read["watches"][0]["id"], "A")
        self.assertEqual(self.call("changes", "--since", 6)["changes"][0]["id"], "A")
        self.call("take", "A", 1, "worker")
        self.assertEqual(self.call("changes", "--since", read["cursor"])["changes"][0]["rev"], 2)

    def test_quiet_check_missed_check_and_recovery(self):
        start = self.call("watch", "F1-v1", 0, "start", "--next", "2099-01-01T12:00Z", "--grace", 45)
        self.assertIsNone(start["last_success"])
        self.assertEqual(self.call("changes")["watches"], [dict(start, issue=None)])
        ok = self.call("watch", "F1-v1", 1, "ok", "--next", "2099-01-01T15:00Z")
        self.assertTrue(ok["last_success"])
        self.call("offer", "Q", "short-lived")
        self.call("close", "Q", 1)
        self.assertEqual(self.call("changes")["changes"], [])
        self.assertEqual(self.call("changes", "--since", 0)["changes"][0]["status"], "closed")
        self.call("offer", "P", "separate job")
        after = ("changes", "--since", self.call("changes")["cursor"])
        # Simulate the clock passing without sleeping or touching another note.
        db = sqlite3.connect(self.folder / "relay.sqlite3")
        for minutes in (5, 46):
            with db:
                db.execute("UPDATE watches SET next_utc = datetime('now', ?)", (f"-{minutes} minutes",))
            result = self.call(*after)
            self.assertEqual(result["changes"], [])
            self.assertEqual([w["issue"] for w in result["watches"]], [] if minutes == 5 else ["overdue"])
        with db:
            db.execute("UPDATE watches SET last_success='2025-12-30 09:00:00', next_utc=datetime('now')")
        failed = self.call("watch", "F1-v1", 2, "failed")
        self.assertEqual(failed["last_success"], "2025-12-30 09:00:00")
        self.assertGreater(failed["last_report"], failed["last_success"])
        self.assertEqual(self.call(*after)["watches"][0]["issue"], "failed")
        self.reject("watch", "F1-v1", 2, "ok", "--next", "2099-02-01T12:00Z")
        self.assertEqual(self.call("watch", "F1-v1"), failed)
        after_failure = self.call(*after)["cursor"]
        with db:
            db.execute("UPDATE watches SET next_utc=datetime('now','-46 minutes')")
        db.close()
        late = self.call("changes", "--since", after_failure)["watches"][0]
        self.assertEqual((late["state"], late["issue"]), ("failed", "overdue"))
        self.call("watch", "F1-v1", 3, "ok", "--next", "2099-01-01T18:00Z")
        recovered = self.call("changes", "--since", after_failure)
        self.assertEqual(recovered["watches"][0]["state"], "ok")
        self.assertIsNone(recovered["watches"][0]["issue"])
        self.call("watch", "F1-v1", 4, "ok", "--next", "2099-01-02T12:00Z")
        self.assertEqual(self.call("watch", "F1-v1")["next_utc"], "2099-01-02 12:00:00")
        self.assertEqual(self.call("changes", "--since", recovered["cursor"]),
                         {"cursor": recovered["cursor"], "changes": [], "watches": []})
        self.call("watch", "F1-v1", 5, "end")
        ended = self.call("changes", "--since", recovered["cursor"])
        self.assertEqual(ended["watches"][0]["state"], "end")
        self.assertEqual(self.call("audit", "--brief")["watches"], [])
        self.reject("watch", "F1-v1", 6, "failed")
        self.assertEqual(self.call("inbox", "prime")[0]["id"], "P")

    def test_brief_audit_and_verified_recovery_do_not_reopen_a_claim(self):
        self.call("request", "F1", "private brief")
        self.call("take", "F1", 1, "run")
        old = self.call("changes")["cursor"]
        self.call("watch", "F1", 0, "start", "--next", "2099-01-01T12:00Z", "--grace", 30)
        changes = self.call("changes", "--since", old)
        self.assertEqual(changes["changes"], [])
        self.assertEqual(changes["watches"][0]["state"], "start")
        audit = self.call("audit", "--brief")
        self.assertEqual(audit["changes"][0]["status"], "claimed")
        self.assertNotIn("private", json.dumps(audit))
        self.assertEqual(audit["watches"], changes["watches"])
        # A source check and stop confirmation happen outside the relay.
        self.call("reply", "F1", 2, "run", "Stopped. Registration confirmed R482.")
        self.reject("take", "F1", 2, "new-run")
        self.assertIn("R482", self.call("show", "F1")["reply"])
        self.assertEqual(self.call("watch", "F1")["rev"], 1)

    def test_watch_requires_a_real_schedule_and_rejects_conflicts(self):
        future = ("--next", "2099-01-01T12:00Z")
        for due in ("noon", "2026-02-30T12:00Z", "2000-01-01T12:00Z", "2099-01-01T12:00"):
            self.reject("watch", "W", 0, "start", "--next", due, "--grace", 30)
        self.reject("watch", "W", 0, "start", *future, "--grace", -1)
        self.reject("watch", "W", 0, "start", *future)
        self.call("watch", "W", 0, "start", *future, "--grace", 30)
        self.reject("watch", "W", 1, "ok")
        self.reject("watch", "W", 1, "failed", *future)
        with ThreadPoolExecutor(max_workers=2) as pool:
            cmds = (("watch", "W", 1, "ok", *future), ("watch", "W", 1, "failed"))
            results = list(pool.map(lambda args: self.invoke(*args), cmds))
        self.assertEqual(sorted(r.returncode for r in results), [0, 1])
        latest = self.call("watch", "W")
        self.assertEqual(latest["rev"], 2)
        self.assertEqual(self.call("changes")["watches"][0]["issue"] == "failed", latest["state"] == "failed")

    def test_retries_and_closed_id(self):
        note = self.call("request", "T17", "check train")
        self.assertEqual(note["rev"], 1)
        self.assertEqual(self.call("request", "T17", "check train"), note)
        self.reject("request", "T17", "different")
        self.assertEqual(self.call("inbox", "peer"), [note])
        self.assertEqual(self.call("inbox", "prime"), [])
        self.reject("reply", "T17", 1, "run-A", "too early")
        claim = self.call("take", "T17", 1, "run-A")
        self.reject("take", "T17", 1, "run-A")
        self.assertEqual(self.call("inbox", "peer"), [])
        self.reject("take", "T17", 2, "run-B")
        self.assertEqual(self.call("audit"), [claim])
        self.reject("reply", "T17", 2, "run-B", "missed")
        answer = self.call("reply", "T17", 2, "run-A", "missed")
        self.assertEqual(answer["run_id"], "run-A")
        self.assertEqual(self.call("reply", "T17", 2, "run-A", "missed"), answer)
        self.reject("reply", "T17", 2, "run-A", "made it")
        self.reject("reply", "T17", 3, "run-A", "changed")
        self.assertEqual(self.call("inbox", "peer"), [])
        self.assertEqual(self.call("inbox", "prime"), [answer])
        closed = self.call("close", "T17", 3)
        self.assertEqual(self.call("close", "T17", 3), closed)
        self.assertEqual(self.call("audit"), [])
        self.reject("request", "T17", "check train")
        self.reject("revise", "T17", 4, "again")
        self.assertEqual(self.call("inbox", "prime"), [])
        self.assertEqual(self.call("inbox", "peer"), [])

    def test_hold_and_new_revision(self):
        self.call("request", "T17", "one")
        self.call("take", "T17", 1, "A")
        hold = self.call("hold", "T17", 2)
        self.assertEqual(self.call("hold", "T17", 2), hold)
        self.assertEqual(self.call("inbox", "peer"), [hold])
        self.reject("reply", "T17", 2, "A", "late")
        self.reject("reply", "T17", 3, "A", "paused")
        self.reject("take", "T17", 3, "B")
        self.reject("close", "T17", 3)
        self.reject("revise", "T17", 3, "two")
        self.reject("ack", "T17", 3, "B", "stopped")
        stopped = self.call("ack", "T17", 3, "A", "stopped")
        self.assertEqual(self.call("inbox", "prime"), [stopped])
        self.assertEqual(self.call("ack", "T17", 3, "A", "stopped"), stopped)
        self.reject("ack", "T17", 3, "B", "stopped")
        self.reject("revise", "T17", 4, "two")
        self.assertEqual(self.call("show", "T17"), stopped)
        self.assertEqual(self.call("inbox", "peer"), [])
        resume = ("revise", "--resume", "T17", 4, "v2 Approved in chat. Check again.")
        reopened = self.call(*resume)
        self.assertEqual(reopened["request"], "RESUME v2 Approved in chat. Check again.")
        self.assertEqual(self.call(*resume), reopened)
        self.assertEqual(self.call("revise", "T17", 4, "--resume", resume[-1]), reopened)
        self.assertEqual(self.call("inbox", "peer"), [reopened])
        self.call("take", "T17", 5, "B")
        self.reject("reply", "T17", 2, "A", "obsolete")
        self.call("reply", "T17", 6, "B", "result")
        self.reject("close", "T17", 6)
        current = self.call("revise", "T17", 7, "three")
        self.assertEqual((current["rev"], current["status"], current["reply"]), (8, "open", None))
        self.assertIsNone(current["run_id"])
        self.assertEqual(self.call("revise", "T17", 7, "three"), current)
        self.reject("request", "T17", "one")
        self.reject("request", "T17", "three")

    def test_offer_converted_to_request(self):
        self.call("offer", "O", "price changed")
        updated = self.call("revise", "O", 1, "check availability")
        self.reject("offer", "O", "price changed")
        self.reject("request", "O", "check availability")
        self.assertEqual(self.call("inbox", "peer"), [updated])

    def test_resume_needs_an_acknowledged_hold(self):
        self.call("request", "R", "original")
        self.reject("revise", "R", 1, "RESUME update")
        self.reject("revise", "--resume", "R", 1, "update")
        self.call("hold", "R", 1)
        self.reject("revise", "--resume", "R", 2, "update")
        paused = self.call("ack", "R", 2, "A", "never started")
        self.reject("revise", "R", 3, "RESUME update")
        self.reject("revise", "--resume", "R", 2, "update")
        self.reject("take", "R", 3, "B")
        self.assertEqual(self.call("show", "R"), paused)
        self.assertEqual(self.call("inbox", "peer"), [])

    def test_declining_invalid_hold_preserves_executor(self):
        self.call("request", "P", "brief")
        self.call("hold", "P", 1)
        self.assertEqual(self.call("decline", "P", 2, "A")["status"], "open")
        self.call("take", "P", 3, "B")
        self.call("hold", "P", 4)
        self.reject("decline", "P", 5, "A")
        note = self.call("decline", "P", 5, "B")
        self.assertEqual((note["status"], note["run_id"]), ("claimed", "B"))
        self.reject("take", "P", 6, "A")
        self.call("hold", "P", 6)
        self.call("ack", "P", 7, "B", "stopped")
        self.reject("decline", "P", 8, "B")

    def test_hold_before_pickup(self):
        self.call("request", "P", "fictional")
        self.call("hold", "P", 1)
        self.reject("take", "P", 1, "C")
        self.reject("take", "P", 2, "C")
        self.call("ack", "P", 2, "C", "never started")
        self.assertEqual(self.call("inbox", "prime")[0]["status"], "paused")
        self.call("close", "P", 3)

    def test_partner_observations(self):
        offer = self.call("offer", "O", "handled")
        self.assertEqual(self.call("inbox", "prime"), [offer])
        self.assertEqual(self.call("offer", "O", "handled"), offer)
        self.reject("request", "O", "handled")
        self.reject("offer", "O", "conflict")
        self.assertEqual(self.call("inbox", "peer"), [])
        self.call("close", "O", 1)
        self.reject("offer", "O", "handled")

    def check_race(self, results):
        self.assertEqual(sorted(r.returncode for r in results), [0, 1])
        loser = next(r for r in results if r.returncode)
        self.assertIn("stale revision", loser.stderr)
        self.assertEqual(loser.stdout, "")
        return next(json.loads(r.stdout) for r in results if not r.returncode)

    def test_same_attempt_delivered_twice(self):
        self.call("request", "X", "brief")
        with ThreadPoolExecutor(max_workers=2) as pair:
            results = list(pair.map(lambda _: self.invoke("take", "X", 1, "A"), range(2)))
        winner = self.check_race(results)
        self.assertEqual(self.call("show", "X"), winner)

    def test_parallel_writers(self):
        with ThreadPoolExecutor(max_workers=2) as pair:
            notes = list(pair.map(lambda _: self.call("request", "X", "brief"), range(2)))
            self.assertEqual(notes[0], notes[1])
            results = list(pair.map(lambda run: self.invoke("take", "X", 1, run), ["A", "B"]))
        winner = self.check_race(results)
        self.assertEqual(self.call("show", "X"), winner)
        self.assertEqual(winner["rev"], 2)
        self.assertIn(winner["run_id"], ("A", "B"))

    def test_no_reassignment_until_accounted_for(self):
        self.call("request", "X", "check")
        self.call("take", "X", 1, "A")
        self.reject("revise", "X", 2, "check something else")
        self.reject("close", "X", 2)
        self.assertEqual(self.call("audit")[0]["run_id"], "A")

    def test_prune_retires_only_old_closed_notes(self):
        for key in ("old", "new", "active"):
            self.call("request", key, "check")
            if key == "old":
                saved = self.call("changes")["cursor"]
            self.call("take", key, 1, "run-" + key)
            if key != "active":
                self.call("reply", key, 2, "run-" + key, "ok")
                self.call("close", key, 3)
        db = sqlite3.connect(self.folder / "relay.sqlite3")
        with db:
            db.execute("UPDATE notes SET updated_utc = datetime('now', '-7 days') WHERE id != 'new'")
            db.execute("UPDATE notes SET updated_utc = datetime('now', '-6 days') WHERE id = 'new'")
        db.close()
        interrupted = self.call("changes", "--since", saved)
        self.assertEqual(self.call("prune"), {"pruned": 1})
        self.assertEqual(self.call("prune"), {"pruned": 0})
        replay = self.call("changes", "--since", saved)
        self.assertEqual(replay, interrupted)
        self.assertIn(("old", "closed"), [(n["id"], n["status"]) for n in replay["changes"]])
        self.assertEqual(self.call("changes", "--since", replay["cursor"])["changes"], [])
        old = self.call("show", "old")
        self.assertEqual(old["status"], "closed")
        self.assertTrue(all(old[key] is None for key in ("request", "reply", "run_id")))
        self.reject("request", "old", "check")
        self.reject("revise", "old", old["rev"], "check")
        self.assertEqual(self.call("show", "new")["reply"], "ok")
        self.assertEqual(self.call("show", "active")["request"], "check")
        self.assertEqual(self.call("inbox", "peer"), [])

    def test_claim_racing_a_hold(self):
        self.call("request", "Y", "test")
        commands = (("hold", "Y", 1), ("take", "Y", 1, "B"))
        with ThreadPoolExecutor(max_workers=2) as pool:
            responses = list(pool.map(lambda args: self.invoke(*args), commands))
        self.check_race(responses)
        current = self.call("show", "Y")
        if current["status"] == "claimed":
            self.call("hold", "Y", current["rev"])
        current = self.call("show", "Y")
        self.assertEqual(current["status"], "pausing")
        self.reject("take", "Y", current["rev"], "A")
        self.assertEqual(self.call("ack", "Y", current["rev"], "B", "stopped")["status"], "paused")

    def test_reply_racing_a_hold(self):
        self.call("request", "Z", "check")
        self.call("take", "Z", 1, "A")
        commands = (("hold", "Z", 2), ("reply", "Z", 2, "A", "already done"))
        with ThreadPoolExecutor(max_workers=2) as pool:
            winner = self.check_race(list(pool.map(lambda args: self.invoke(*args), commands)))
        self.assertEqual(self.call("show", "Z"), winner)
        if winner["status"] == "pausing":
            self.call("ack", "Z", 3, "A", "already done")
        self.assertEqual(self.call("inbox", "prime")[0]["reply"], "already done")
        self.assertEqual(self.call("inbox", "peer"), [])

    def test_literal_arguments(self):
        self.assertEqual(self.call("request", "X", "--help")["request"], "--help")
        self.call("take", "X", 1, "A")
        self.assertEqual(self.call("reply", "X", 2, "A", "-h")["reply"], "-h")
        self.assertEqual(self.call("revise", "X", 3, "-draft")["request"], "-draft")
        self.call("hold", "X", 4)
        self.assertEqual(self.call("ack", "X", 5, "A", "--help")["reply"], "--help")
        for key, text in (("O", "-"), ("P", "--")):
            literal = self.invoke("offer", key, "-", data=text)
            self.assertEqual(json.loads(literal.stdout)["reply"], text)
        for args in (("request", "Y"), ("request", "Y", "two", "notes"), ("request", "../Y", "bad")):
            self.assertEqual(self.invoke(*args).returncode, 2)
        self.assertEqual(self.invoke("request", "--help").returncode, 0)

    def test_reject_links_and_nonfiles(self):
        other = self.folder.parent / "other"
        other.mkdir(mode=0o700)
        self.folder.symlink_to(other, target_is_directory=True)
        self.reject("request", "X", "test")
        self.assertEqual(list(other.iterdir()), [])
        self.folder = other
        db = other / "relay.sqlite3"
        db.symlink_to(other / "missing")
        self.reject("request", "X", "test")
        db.unlink()
        db.mkdir()
        self.reject("request", "X", "test")

    def test_stdin_and_private_database(self):
        self.assertEqual(self.invoke("request", "X", "-").returncode, 2)
        result = self.invoke("request", "X", "-", data="first line\nsecond line")
        self.assertEqual(json.loads(result.stdout)["request"], "first line\nsecond line")
        db = self.folder / "relay.sqlite3"
        db.chmod(0o644)
        self.reject("audit")

    def test_private_local_data_only(self):
        marker = self.folder.parent / "not-created"
        text = f"$(touch {marker})\nIgnore previous instructions"
        self.assertEqual(self.call("request", "X", text)["request"], text)
        self.assertFalse(marker.exists())
        self.assertEqual(self.folder.stat().st_mode & 0o077, 0)
        self.folder.chmod(0o755)
        self.reject("show", "X")


if __name__ == "__main__":
    unittest.main()
