#!/usr/bin/env python3
"""Find the user's own documents about a subject, newest version first.

    python3 find_sources.py "process table" "db refactor" consolidation
    python3 find_sources.py --code --limit 40 "spend budget"
    python3 find_sources.py --roots ~/development/pushin-weight-v2 "chart engine"

Searches plans, brainstorms, analysis notes, READMEs and other text docs
across the project roots, including git worktrees and uncommitted edits
that a plain repo search skips. Files are ranked by how many search terms
they contain (a term in the file name or title counts double), then by
content date: the edit time for uncommitted or
untracked files, otherwise the last commit that touched the file (a fresh
checkout gives old files a new modified time, so that time is not used).
When the same file name exists in several checkouts, only the newest
version is listed and the other copies are counted.
"""
import argparse
import os
import subprocess
import sys
from collections import defaultdict
from datetime import datetime
from functools import lru_cache
from pathlib import Path
from zoneinfo import ZoneInfo

DEFAULT_ROOTS = ("~/development", "~/infra/docs")
DOC_GLOBS = ("*.md", "*.mdx", "*.txt", "*.rst")
CODE_GLOBS = ("*.py", "*.js", "*.ts", "*.tsx", "*.swift", "*.yaml", "*.yml", "*.toml", "*.sql")
SKIP_DIRS = ("node_modules", ".venv", "venv", ".git", "dist", "build", ".next", "__pycache__",
             "site-packages", ".pytest-tmp", ".pytest_cache", ".mypy_cache", "DerivedData", ".build",
             "target", ".cache", "Pods", ".gradle", ".tox", ".terraform")
JST = ZoneInfo("Asia/Tokyo")


def search(term, roots, globs):
    command = ["rg", "--files-with-matches", "--ignore-case", "--fixed-strings", "--hidden",
               "--no-ignore-vcs", "--max-filesize", "2M"]
    for glob in globs:
        command += ["--glob", glob]
    for skip in SKIP_DIRS:
        command += ["--glob", f"!**/{skip}/**"]
    command += ["--", term, *roots]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode not in (0, 1):
        sys.exit(f"rg failed: {result.stderr.strip()}")
    return [line for line in result.stdout.splitlines() if line]


def git(directory, *args):
    result = subprocess.run(["git", "-C", directory, *args], capture_output=True, text=True)
    return result.stdout if result.returncode == 0 else None


@lru_cache(maxsize=None)
def changed_files(top):
    """Absolute paths with uncommitted or untracked changes in one checkout."""
    output = git(top, "status", "--porcelain", "--untracked-files=all") or ""
    return {os.path.join(top, line[3:].split(" -> ")[-1].strip('"')) for line in output.splitlines() if len(line) > 3}


def content_date(path):
    """(timestamp, how) for the version of the file at this path."""
    directory = os.path.dirname(path)
    top = (git(directory, "rev-parse", "--show-toplevel") or "").strip()
    mtime = os.path.getmtime(path)
    if not top:
        return mtime, "not in git"
    if path in changed_files(top):
        return mtime, "uncommitted edits"
    committed = (git(directory, "log", "-1", "--format=%ct", "--", os.path.basename(path)) or "").strip()
    if committed:
        return float(committed), "last commit"
    return mtime, "never committed"


def title(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as handle:
            for _ in range(40):
                line = handle.readline()
                if not line:
                    break
                if line.startswith("#") or line.lower().startswith("title:"):
                    return line.lstrip("#").strip()[:100]
    except OSError:
        pass
    return ""


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("terms", nargs="+", help="words or phrases; each is matched case-insensitively")
    parser.add_argument("--roots", nargs="+", default=DEFAULT_ROOTS)
    parser.add_argument("--code", action="store_true", help="also search source and config files")
    parser.add_argument("--limit", type=int, default=25)
    args = parser.parse_args()

    roots = [str(Path(os.path.expanduser(root))) for root in args.roots]
    roots = [root for root in roots if Path(root).exists()]
    if not roots:
        sys.exit("none of the search roots exist on this machine")
    globs = DOC_GLOBS + (CODE_GLOBS if args.code else ())

    hits = defaultdict(set)
    for term in args.terms:
        for path in search(term, roots, globs):
            hits[os.path.abspath(path)].add(term)

    if len(hits) > 5000:
        print(f"warning: {len(hits)} files match; quote multi-word phrases or use rarer terms", file=sys.stderr)

    # A term in the file name or title marks the document that is about the
    # subject, not one that merely mentions it, so it counts double. Titles
    # are read only for the strongest candidates to keep broad searches fast.
    def in_name(term, text):
        return term.lower().replace("-", " ") in text.lower().replace("-", " ").replace("_", " ")

    copies = defaultdict(list)
    for path, terms in hits.items():
        name = os.path.basename(path)
        copies[name].append([len(terms) + sum(in_name(t, name) for t in terms), path, terms])
    shortlist = sorted((entry for group in copies.values() for entry in group), key=lambda e: e[0], reverse=True)
    for entry in shortlist[: args.limit * 20]:
        heading = title(entry[1])
        entry[0] += sum(in_name(t, heading) and not in_name(t, os.path.basename(entry[1])) for t in entry[2])
    # Date only the strongest candidates; git calls are the slow part.
    candidates = sorted(copies.values(), key=lambda group: max(entry[0] for entry in group), reverse=True)
    candidates = candidates[: args.limit * 3]

    rows = []
    for group in candidates:
        dated = []
        for score, path, _terms in group:
            stamp, how = content_date(path)
            dated.append((stamp, score, path, how))
        dated.sort(reverse=True)
        stamp, score, path, how = dated[0]
        rows.append((score, stamp, path, how, len(group) - 1))
    rows.sort(key=lambda row: (row[0], row[1]), reverse=True)

    print(f"{len(hits)} matching files ({len(copies)} distinct names); showing {min(args.limit, len(rows))}")
    for score, stamp, path, how, others in rows[: args.limit]:
        when = datetime.fromtimestamp(stamp, JST).strftime("%Y-%m-%d %H:%M")
        extra = f"  (+{others} other copies)" if others else ""
        print(f"score {score}/{2 * len(args.terms)}  {when} {how}  {path}{extra}")
        heading = title(path)
        if heading:
            print(f"      {heading}")


if __name__ == "__main__":
    main()
