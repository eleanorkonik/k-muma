"""Exercise the optional read against a real Git board in a temporary vault."""

from datetime import date, timedelta
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class BoardChangesTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.board = Path(temp.name) / "vault" / "meta" / "tasks"
        self.board.mkdir(parents=True)
        self.git("init", "-q")

    def git(self, *args):
        return subprocess.check_output(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.org",
             "-c", "commit.gpgsign=false", *args], cwd=self.board.parents[1], text=True,
        ).strip()

    def commit(self):
        self.git("add", ".")
        self.git("commit", "-qm", "Update board")
        return self.git("rev-parse", "HEAD")

    def read(self, *args, fails=False):
        script = Path(__file__).resolve().parents[1] / "scripts/board-lint.py"
        result = subprocess.run([sys.executable, script, self.board, "--changes", *args],
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, int(fails), result.stderr)
        if fails:
            self.assertFalse(result.stdout)
            self.assertIn("Keep the old cursor", result.stderr)
            return
        self.assertNotIn("private", result.stdout)
        return json.loads(result.stdout)

    def card(self, name, status="Ready", extra="", owner="Planner"):
        path = self.board / (name + ".md")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"---\nOwner:\n- {owner}\nStatus: {status}\nSummary: private\n{extra}\n---\n"
                        "private decision\nDo by: 2001-01-01\n", encoding="utf-8")
        return path

    def test_independent_readers_and_recovery(self):
        for n in range(500):
            self.card(f"area/{n}")
        old = self.commit()
        self.assertEqual(self.read(old), {"cursor": old, "items": []})
        self.card("area/13", owner="Researcher")
        with (self.board / "area/15.md").open("a", encoding="utf-8") as card:
            card.write("private decision changed in the log\n")
        (self.board / "area/14.md").rename(self.board / "New job.md")
        self.read(old, fails=True)
        new = self.commit()
        feed = self.read(old)
        self.assertEqual(feed["cursor"], new)
        self.assertEqual(feed["items"], [
            ["New job.md", "Planner", "Ready", "New"],
            ["area/13.md", "Researcher", "Ready", "Changed"],
            ["area/14.md", "Removed"],
            ["area/15.md", "Planner", "Ready", "Changed"],
        ])
        self.assertEqual(self.read(new)["items"], [])
        self.assertEqual(self.read(old), feed)
        self.read("bad", fails=True)
        self.read("0" * len(old), fails=True)
        other_history = self.git("commit-tree", "-m", "Independent history", "HEAD^{tree}")
        self.read(other_history, fails=True)
        self.assertEqual(self.read()["cursor"], new)

    def test_only_owners_and_active_flags_under_personal_git_settings(self):
        self.git("config", "grep.fullName", "true")
        self.git("config", "color.ui", "always")
        self.card("A", owner="Human # private\n- Writer\ninternal-notes:\n- private\nx_1:\n- private",
                  extra="Watch issue:\n- private")
        previous = self.commit()
        self.assertEqual(self.read(previous)["items"], [["A.md", "Human Writer", "Ready", "Watch issue"]])
        self.card("A", extra="Watch issue: []")
        self.card("B", "Human to-do", f"Deferred until: 2000-01-01\nVerified: {date.today()}\nVerified against: File")
        self.card("C", extra="Do by:\n  2000-01-01")
        head = self.commit()
        self.assertEqual(len(self.read(previous)["items"]), 3)
        self.assertEqual(self.read(head)["items"], [["C.md", "Planner", "Ready", "Due 2000-01-01"]])

    def test_time_and_watch_exceptions_without_new_commits(self):
        today = date.today()
        self.card("A", extra=f"Do by: {today + timedelta(days=1)}")
        self.card("B", "Done", "Do by: 2001-01-01")
        self.card("C", extra="Watch issue: private")
        self.card("D", "Human to-do", f"Deferred until: {today}")
        self.card("E", "Human to-do", "Deferred until: 2099-01-01\nDo by: 2001-01-01")
        self.card("F", extra="Do by: 2026-02-29")
        self.card("G", "In progress", 'Claimed at: "2020-01-01 09:00 ET"')
        self.card("H", "In progress", f"Last update: {today}")
        self.card("I", "Human to-do", "Deferred until: 2099-01-01\nDo by: bad")
        self.card("J", extra="Watch issue:\n- private")
        head = self.commit()
        self.assertEqual(self.read()["cursor"], head)
        rows = self.read(head)["items"]
        self.assertEqual([(r[0], r[-1]) for r in rows], [
            ("A.md", "Due " + str(today + timedelta(days=1))), ("C.md", "Watch issue"),
            ("D.md", "Deferral ended"), ("E.md", "Deferred past due date 2001-01-01"),
            ("F.md", "Check Do by"), ("G.md", "Check progress"), ("I.md", "Check Do by"),
            ("J.md", "Watch issue"),
        ])
