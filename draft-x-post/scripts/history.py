#!/usr/bin/env python3
"""Keep the shared draft-x-post history: one JSON file per invocation.

    python3 history.py list [--limit 10] [--json]
    python3 history.py new < record.json          # prints the new record's id
    python3 history.py show <id>
    python3 history.py outcome <id> --status picked|edited|posted|dropped
                       [--option N] [--final TEXT] [--feedback TEXT]
    python3 history.py path

The history folder sits beside this script's skill folder (resolved through
symlinks), so Claude, Codex, Grok and OpenClaw all write to the same place.
It is gitignored; it holds drafts, never credentials.
"""
import argparse
import json
import os
import re
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.dont_write_bytecode = True  # keep the shared skill folder free of __pycache__
sys.path.insert(0, str(Path(__file__).resolve().parent))
from xcount import weighted_length  # noqa: E402

SCHEMA = "draft-x-post/v1"
# DRAFT_X_POST_HISTORY overrides the folder for tests only.
HISTORY = Path(os.environ.get("DRAFT_X_POST_HISTORY") or Path(__file__).resolve().parent.parent / "history")
JST = ZoneInfo("Asia/Tokyo")
STATUSES = ("pending", "picked", "edited", "posted", "dropped")


def now():
    return datetime.now(JST).isoformat(timespec="seconds")


def slug(text):
    words = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    if len(words) > 40:
        words = words[:41].rsplit("-", 1)[0]
    return words or "post"


def write_atomic(path, record):
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tmp-", suffix=".json")
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        json.dump(record, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    os.replace(tmp, path)


def records():
    if not HISTORY.is_dir():
        return []
    rows = []
    for path in sorted(HISTORY.glob("*.json"), reverse=True):
        try:
            rows.append(json.loads(path.read_text(encoding="utf-8")))
        except (OSError, json.JSONDecodeError) as error:
            print(f"skipping unreadable {path.name}: {error}", file=sys.stderr)
    return rows


def find(record_id):
    path = HISTORY / f"{record_id}.json"
    if not path.is_file():
        sys.exit(f"no history record {record_id!r} in {HISTORY}")
    return path


def validate(record):
    problems = []
    for field in ("agent", "subject", "draft"):
        if not isinstance(record.get(field), str):
            problems.append(f"{field} must be a string")
    if not record.get("subject", "").strip():
        problems.append("subject must not be empty")
    options = record.get("options")
    if not isinstance(options, list) or len(options) != 3:
        problems.append("options must be a list of exactly 3")
    elif not all(isinstance(o, dict) and isinstance(o.get("text"), str) and o["text"].strip() for o in options):
        problems.append("each option needs non-empty text")
    recommended = record.get("recommended")
    if recommended is not None and recommended not in (1, 2, 3):
        problems.append("recommended must be 1, 2 or 3")
    for field in ("sources", "corrections"):
        if not isinstance(record.get(field, []), list):
            problems.append(f"{field} must be a list")
    if problems:
        sys.exit("invalid record: " + "; ".join(problems))


def cmd_new(_args):
    record = json.load(sys.stdin)
    validate(record)
    HISTORY.mkdir(parents=True, exist_ok=True)
    created = datetime.now(JST)
    base = f"{created:%Y-%m-%d-%H%M%S}-{slug(record['subject'])}"
    record_id, counter = base, 2
    while (HISTORY / f"{record_id}.json").exists():
        record_id, counter = f"{base}-{counter}", counter + 1
    for option in record["options"]:
        option["length"] = weighted_length(option["text"])
    record.update(schema=SCHEMA, id=record_id, created_at=created.isoformat(timespec="seconds"))
    record.setdefault("sources", [])
    record.setdefault("corrections", [])
    record.setdefault("outcome", {"status": "pending"})
    write_atomic(HISTORY / f"{record_id}.json", record)
    print(record_id)


def cmd_list(args):
    rows = records()[: args.limit]
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return
    if not rows:
        print(f"no history yet in {HISTORY}")
    for row in rows:
        outcome = row.get("outcome", {})
        final = outcome.get("final_text")
        if not final and outcome.get("option"):
            final = row["options"][outcome["option"] - 1]["text"]
        print(f"{row['id']}  [{row.get('agent', '?')}]  {outcome.get('status', 'pending')}")
        print(f"  subject: {row.get('subject', '')}")
        print(f"  draft:   {row.get('draft', '')[:200]}")
        if final:
            print(f"  final:   {final[:280]}")
        if outcome.get("feedback"):
            print(f"  feedback: {outcome['feedback'][:200]}")
        for correction in row.get("corrections", [])[:5]:
            print(f"  fixed:   {correction[:160]}")


def cmd_show(args):
    print(find(args.id).read_text(encoding="utf-8"), end="")


def cmd_outcome(args):
    path = find(args.id)
    record = json.loads(path.read_text(encoding="utf-8"))
    outcome = record.get("outcome", {})
    outcome["status"] = args.status
    if args.option is not None:
        if args.option not in (1, 2, 3):
            sys.exit("--option must be 1, 2 or 3")
        outcome["option"] = args.option
    if args.final is not None:
        outcome["final_text"] = args.final
        outcome["final_length"] = weighted_length(args.final)
    if args.feedback is not None:
        outcome["feedback"] = args.feedback
    outcome["updated_at"] = now()
    record["outcome"] = outcome
    write_atomic(path, record)
    print(f"{args.id}: {args.status}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    listing = sub.add_parser("list")
    listing.add_argument("--limit", type=int, default=10)
    listing.add_argument("--json", action="store_true")
    sub.add_parser("new")
    show = sub.add_parser("show")
    show.add_argument("id")
    outcome = sub.add_parser("outcome")
    outcome.add_argument("id")
    outcome.add_argument("--status", required=True, choices=STATUSES)
    outcome.add_argument("--option", type=int)
    outcome.add_argument("--final")
    outcome.add_argument("--feedback")
    sub.add_parser("path")
    args = parser.parse_args()
    if args.command == "path":
        print(HISTORY)
        return
    {"new": cmd_new, "list": cmd_list, "show": cmd_show, "outcome": cmd_outcome}[args.command](args)


if __name__ == "__main__":
    main()
