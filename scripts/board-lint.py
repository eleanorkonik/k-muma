#!/usr/bin/env python3
"""Check Markdown task cards with Python. Optional --changes uses a synced Git checkout."""
import argparse
from datetime import date, timedelta
import json
import os
from pathlib import Path
import re
import subprocess
import sys

STATUSES = {"Inbox", "Ready", "In progress", "Waiting", "Blocked on Human", "Human to do", "Done"}
SKIP = {"Agent Task Board — index.md", "card-template.md"}
DATES = ("Verified", "Deferred until", "Do by", "Last update")


def scalar(key, value):
    # Keep a literal # inside a quoted value, even if the comment contains quotes.
    quoted = re.fullmatch(r"""("(?:\\.|[^"\\])*"|'(?:''|[^'])*')(?:\s+#.*)?""", value)
    if quoted:
        return quoted[1][1:-1].strip()
    value = re.split(r"(?:^|\s)#", value, maxsplit=1)[0].strip()
    if value.lower() in ("~", "null"):
        return ""
    if key in ("Owner", "Watch issue") and re.fullmatch(r"""\[\s*(?:''|"")?\s*\]""", value):
        return ""
    if key == "Verified against" and (value.lower() in ("true", "false") or
            value.startswith(("[", "{")) or re.fullmatch(r"[+-]?\d+(\.\d+)?", value)):
        return ""
    return value


def parse_frontmatter(text):
    """Read the template's flat fields, owner lists and watch lists only."""
    if not text.startswith("---\n") or "\n---" not in text[4:]:
        return None
    fields, current, indent = {}, None, None
    for line in text[4:].split("\n---", 1)[0].splitlines():
        item = line.lstrip()
        if not item or item.startswith("#"):
            continue
        if current in ("Owner", "Watch issue") and item.startswith("- "):
            depth = len(line) - len(item)
            if indent in (None, depth):
                indent = depth
                fields[current] = (fields[current] + " " + scalar(current, item[2:].strip())).strip()
                continue
        if current in DATES and (item != line or item.startswith("- ")):
            fields[current] = (fields[current] + " " + scalar(current, item)).strip()
            continue
        # Every other line closes a list, even an unfamiliar key or nested mapping.
        current, indent = None, None
        m = re.fullmatch(r"""(["']?)([A-Za-z ]+)\1:\s*(.*)""", line)
        if m:
            key = m[2].strip()
            fields[key] = scalar(key, m[3].strip())
            if not m[3] or m[3].startswith("#"):
                current = key
    return fields


def day(value):
    try:
        parsed = date.fromisoformat(value)
        if parsed.isoformat() == value:
            return parsed
    except (ValueError, TypeError):
        return None


def lint(path, warnings=None):
    fields = parse_frontmatter(path.read_text(encoding="utf-8"))
    if fields is None:
        return ["no parseable frontmatter"]
    problems = []
    warnings = [] if warnings is None else warnings
    status = fields.get("Status", "")
    if status not in STATUSES:
        problems.append(f"Status {status!r} is not a lifecycle value")
    for key in ("Owner", "Summary"):
        if not fields.get(key):
            problems.append(f"{key} is missing or empty")
    for key, options in (("Effort", "S/M/L/XL"), ("Intelligence", "High/Medium/Low")):
        if fields.get(key) and fields[key] not in options.split("/"):
            problems.append(f"{key} {fields[key]!r} is not {options}")
    if status in ("Blocked on Human", "Waiting") and not fields.get("Blocked reason"):
        problems.append(f"{status} card has no Blocked reason")
    if status in ("Blocked on Human", "Human to do"):
        missing = [key for key in ("Verified", "Verified against") if not fields.get(key)]
        if missing:
            warnings.append(f"Needs verification. Missing {' and '.join(missing)}.")
        dates = {key: day(fields.get(key)) for key in DATES}
        verified, deferred, due = dates["Verified"], dates["Deferred until"], dates["Do by"]
        for key, parsed in dates.items():
            if fields.get(key) and not parsed:
                problems.append(f"{key} needs a date in YYYY-MM-DD format")
        if verified and verified > date.today():
            problems.append("Verified cannot be in the future")
        if deferred and due and deferred > due:
            warnings.append("Deferred past the due date. Check the deadline.")
        if verified and deferred and verified < deferred <= date.today():
            warnings.append("Recheck source now that the deferral has ended.")
    return problems


def attention(fields, today):
    if fields.get("Status") == "Done":
        return []
    flags = ["Watch issue"] if fields.get("Watch issue") else []
    if fields.get("Status") == "In progress":
        last = fields.get("Last update") or fields.get("Claimed at", "")[:10]
        if last != today.isoformat():
            flags.append("Check progress")
    verified, deferred, due = (day(fields.get(key)) for key in ("Verified", "Deferred until", "Do by"))
    for key, parsed in (("Deferred until", deferred), ("Do by", due)):
        if fields.get(key) and not parsed:
            flags.append("Check " + key)
    if deferred and deferred <= today:
        if not (verified and deferred <= verified <= today and fields.get("Verified against")):
            flags.append("Deferral ended")
    if deferred and due and deferred > today and deferred > due:
        flags.append(f"Deferred past due date {due}")
    elif due and due <= today + timedelta(days=1):
        flags.append(f"Due {due}")
    return flags


def changes(folder, since):
    def git(*args, allow_empty=False):
        result = subprocess.run(["git", *args], cwd=folder, stdout=subprocess.PIPE)
        if not (allow_empty and result.returncode == 1):
            result.check_returncode()
        return result.stdout

    def snapshot():
        head = git("rev-parse", "--verify", "HEAD").decode().strip()
        if git("--no-optional-locks", "status", "--porcelain", "--untracked-files=all", "--", "*.md"):
            raise ValueError("sync outstanding card edits before reading changes")
        return head

    head = snapshot()
    if since:
        if not re.fullmatch("[a-f0-9]{%d}" % len(head), since):
            raise ValueError("use the full saved commit or start again without a cursor")
        git("merge-base", "--is-ancestor", since, head)
        paths = git("diff", "--no-color", "--no-renames", "--relative", "--name-status", "-z", since, head, "--", "*.md")
        parts = os.fsdecode(paths).split("\0")
        edits = dict(zip(parts[1::2], parts[::2]))
    else:
        paths = git("ls-files", "-z", "--", "*.md")
        edits = dict.fromkeys(os.fsdecode(paths).split("\0")[:-1], "Initial")
    # Git selects candidates. No card bodies or private receipts enter the feed.
    pattern = r"""^["']?((Do by|Deferred until|Watch issue)["']?:|Status["']?:.*In progress)"""
    timed = git("grep", "--no-color", "--no-full-name", "-IzlE", pattern, "--", "*.md", allow_empty=True)
    items = []
    today = date.today()
    for name in sorted(set(edits).union(os.fsdecode(timed).split("\0")[:-1])):
        path = folder / name
        if path.name in SKIP:
            continue
        if edits.get(name) == "D":
            items.append([name, "Removed"])
            continue
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"expected a regular card at {name!r}")
        fields = parse_frontmatter(path.read_text(encoding="utf-8")) or {}
        flags = attention(fields, today)
        if flags or name in edits:
            if since and name in edits:
                flags.insert(0, "New" if edits[name] == "A" else "Changed")
            items.append([name, fields.get("Owner", ""), fields.get("Status", ""), *flags])
    if snapshot() != head:
        raise ValueError("board changed during the read")
    return {"cursor": head, "items": items}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?", default=Path("meta/tasks"))
    parser.add_argument("--changes", metavar="COMMIT", nargs="?", const="",
                        help="read a synced Git board since the last processed commit")
    args = parser.parse_args()
    folder = args.folder
    if args.changes is not None:
        try:
            print(json.dumps(changes(folder, args.changes)))
        except (ValueError, OSError, subprocess.CalledProcessError) as exc:
            sys.exit(f"Cannot read changes ({exc}). Keep the old cursor and reconcile the board.")
        return 0
    if not folder.is_dir():
        sys.exit(f"No tasks folder at {folder}")
    failed = checked = 0
    for card in sorted(folder.rglob("*.md")):
        if card.name in SKIP:
            continue
        checked += 1
        warnings = []
        problems = lint(card, warnings)
        if problems or warnings:
            print(f"{card.relative_to(folder)}:")
            for p in problems:
                print(f"  - {p}")
            for warning in warnings:
                print(f"  - Warning: {warning}")
        if problems:
            failed += 1
    noun = "card" if checked == 1 else "cards"
    print(f"\n{checked} {noun} checked, {failed} failing")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
