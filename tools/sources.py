#!/usr/bin/env python3
"""Collect the ground truth that Jarvis-Docs pages cite in their front matter.

  fetch PAGE ...  run the read-only commands that these pages cite, save the output
                  under .sources/fetch/, and print the tex/code/doc files to read
  snapshot        run the commands of every page plus a base set; the last snapshot
                  moves from .sources/current/ to .sources/previous/
  stale           compare the last two snapshots and list the pages that cite a
                  command whose output changed
  list            print the commands a snapshot runs and the pages that cite them

Only read-only commands run (tools/docmeta.py, is_read_only). The output can hold
details of this machine, so .sources/ is ignored by Git.

Writing standard: https://github.com/Pengxuan-Zhu-Phys/Jarvis-Books/blob/main/Docs/Jarvis-Docs/WRITING_STANDARD.md
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from docmeta import DOCS, REPO, is_read_only, iter_pages, page_sources, rel, split_front_matter  # noqa: E402

SOURCES = REPO / ".sources"
WORKSPACE = REPO.parent
TEX_DIR = WORKSPACE / "Jarvis-Books" / "TeX" / "Jarvis-HEP-V2 manual"
VERSION_CMD = "Jarvis --version --json"
BASE_COMMANDS = [
    VERSION_CMD,
    "Jarvis -h",
    "Jarvis agent --json",
    "Jarvis agent schema --list --json",
    "Jarvis agent template --json",
    "Jarvis man --json",
    "Jarvis man yaml --json",
    "Jarvis man sampler --full --json",
    "jplot -h",
    "jplot man --json",
    "jplot cap methods --json",
    "jportal man",
    "jopera -h",
    "jsampler -h",
]


def command_env():
    env = dict(os.environ, NO_COLOR="1", COLUMNS="100", TERM="dumb", PYTHONIOENCODING="utf-8")
    env.pop("FORCE_COLOR", None)
    return env


def out_name(cmd: str) -> str:
    stem = re.sub(r"[^A-Za-z0-9]+", "_", cmd).strip("_")[:80]
    return f"{stem}-{hashlib.sha1(cmd.encode()).hexdigest()[:6]}.txt"


def run_command(cmd: str, dest: Path, cwd: str) -> dict:
    """Run one read-only command. Hash stdout only: stderr holds onboarding text that varies."""
    name = out_name(cmd)
    try:
        proc = subprocess.run(shlex.split(cmd), capture_output=True, text=True, timeout=120,
                              env=command_env(), cwd=cwd)
        stdout, stderr, code = proc.stdout, proc.stderr, proc.returncode
    except FileNotFoundError:
        stdout, stderr, code = "", f"command not found: {shlex.split(cmd)[0]}\n", 127
    except subprocess.TimeoutExpired:
        stdout, stderr, code = "", "timed out after 120 s\n", 124
    (dest / name).write_text(stdout, encoding="utf-8")
    if stderr.strip():
        (dest / (name[:-4] + ".stderr.txt")).write_text(stderr, encoding="utf-8")
    return {"file": name, "sha256": hashlib.sha256(stdout.encode()).hexdigest(), "exit": code}


def collect(pages):
    """Return ({cmd: [pages]}, {rejected cmd: [pages]}, {page: [(kind, value)]})."""
    cmds, rejected, other = {}, {}, {}
    for path in pages:
        meta, _, _ = split_front_matter(path.read_text(encoding="utf-8"))
        for kind, value in page_sources(meta):
            if kind == "cmd":
                target = cmds if is_read_only(value) else rejected
                target.setdefault(value, []).append(rel(path))
            else:
                other.setdefault(rel(path), []).append((kind, value))
    return cmds, rejected, other


def ecosystem_versions(dest: Path, entry: dict) -> dict:
    try:
        data = json.loads((dest / entry["file"]).read_text(encoding="utf-8"))
        return {item["name"]: item["version"] for item in data.get("ecosystem", [])}
    except (OSError, ValueError, KeyError, TypeError):
        return {}


def run_all(cmds: dict, dest: Path) -> dict:
    dest.mkdir(parents=True, exist_ok=True)
    results = {}
    with tempfile.TemporaryDirectory() as cwd:
        for cmd in sorted(cmds):
            results[cmd] = run_command(cmd, dest, cwd)
            results[cmd]["pages"] = sorted(set(cmds[cmd]))
    return results


def write_index(dest: Path, results: dict, rejected: dict):
    index = {
        "created": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "versions": ecosystem_versions(dest, results[VERSION_CMD]) if VERSION_CMD in results else {},
        "commands": results,
        "rejected": rejected,
    }
    (dest / "index.json").write_text(json.dumps(index, indent=2), encoding="utf-8")
    return index


def report_failures(results: dict, rejected: dict):
    for cmd, info in sorted(results.items()):
        if info["exit"] != 0:
            print(f"  exit {info['exit']}: {cmd}  (see {info['file'][:-4]}.stderr.txt)")
    for cmd, pages in sorted(rejected.items()):
        print(f"  not run, not read-only: {cmd}  (cited by {', '.join(pages)})")


def resolve_path(kind: str, value: str):
    if kind == "code":
        return WORKSPACE / value
    if kind == "doc":
        return WORKSPACE / "Jarvis-Books" / "Docs" / value
    if kind == "tex":
        for sub in ("chapters", "appendix"):
            candidate = TEX_DIR / sub / f"{value}.tex"
            if candidate.exists():
                return candidate
        return TEX_DIR / "chapters" / f"{value}.tex"
    return None


def cmd_fetch(args) -> int:
    pages = list(iter_pages(args.pages))
    if not pages:
        print("error: no pages given", file=sys.stderr)
        return 2
    cmds, rejected, other = collect(pages)
    cmds.setdefault(VERSION_CMD, [])
    dest = SOURCES / "fetch"
    if dest.exists():
        shutil.rmtree(dest)
    results = run_all(cmds, dest)
    index = write_index(dest, results, rejected)
    print(f"Versions: {', '.join(f'{k} {v}' for k, v in index['versions'].items()) or 'unknown'}")
    print(f"Command output in {rel(dest)}/:")
    for cmd, info in sorted(results.items()):
        print(f"  {info['file']:60} {cmd}")
    report_failures(results, rejected)
    files = [(page, kind, resolve_path(kind, value)) for page, items in other.items() for kind, value in items]
    if files:
        print("Files to read:")
        for page, kind, path in files:
            mark = "" if path and path.exists() else "  (missing)"
            print(f"  {kind:5} {path}{mark}")
    return 1 if rejected or any(i["exit"] != 0 for i in results.values()) else 0


def snapshot_commands():
    cmds, rejected, _ = collect(iter_pages([DOCS]))
    for cmd in BASE_COMMANDS:
        cmds.setdefault(cmd, [])
    return cmds, rejected


def cmd_snapshot(args) -> int:
    cmds, rejected = snapshot_commands()
    current, previous = SOURCES / "current", SOURCES / "previous"
    if current.exists():
        if previous.exists():
            shutil.rmtree(previous)
        current.rename(previous)
    results = run_all(cmds, current)
    index = write_index(current, results, rejected)
    print(f"Snapshot of {len(results)} commands in {rel(current)}/ "
          f"({', '.join(f'{k} {v}' for k, v in index['versions'].items()) or 'versions unknown'}).")
    report_failures(results, rejected)
    return 0


def load_index(name: str):
    path = SOURCES / name / "index.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def cmd_stale(args) -> int:
    old, new = load_index("previous"), load_index("current")
    if not old or not new:
        print("error: need two snapshots. Run `python3 tools/sources.py snapshot` twice "
              "(before and after a release).", file=sys.stderr)
        return 2
    changed = {}
    for cmd in sorted(set(old["commands"]) | set(new["commands"])):
        a, b = old["commands"].get(cmd), new["commands"].get(cmd)
        if a is None:
            reason = "new command"
        elif b is None:
            reason = "no longer cited"
        elif a["sha256"] != b["sha256"] or a["exit"] != b["exit"]:
            reason = "output changed"
        else:
            continue
        changed[cmd] = {"reason": reason, "pages": (b or a).get("pages", [])}
    pages = {}
    for cmd, info in changed.items():
        for page in info["pages"]:
            pages.setdefault(page, []).append(cmd)
    versions = {k: [old["versions"].get(k), new["versions"].get(k)]
                for k in sorted(set(old["versions"]) | set(new["versions"]))
                if old["versions"].get(k) != new["versions"].get(k)}
    if args.json:
        print(json.dumps({"versions_changed": versions, "commands": changed, "pages": pages}, indent=2))
        return 0
    for name, (a, b) in versions.items():
        print(f"{name}: {a} -> {b}")
    if not changed:
        print("No cited command output changed.")
        return 0
    print("Changed commands:")
    for cmd, info in changed.items():
        print(f"  {info['reason']:16} {cmd}")
    print("Pages to check:" if pages else "No page cites a changed command.")
    for page, page_cmds in sorted(pages.items()):
        print(f"  {page}: {'; '.join(page_cmds)}")
    return 0


def cmd_list(args) -> int:
    cmds, rejected = snapshot_commands()
    for cmd in sorted(cmds):
        print(f"{cmd}" + (f"  <- {', '.join(sorted(set(cmds[cmd])))}" if cmds[cmd] else "  (base)"))
    for cmd, pages in sorted(rejected.items()):
        print(f"NOT READ-ONLY, skipped: {cmd}  <- {', '.join(pages)}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Collect the ground truth that Jarvis-Docs pages cite.")
    sub = ap.add_subparsers(dest="command", required=True)
    p = sub.add_parser("fetch", help="run the commands that these pages cite")
    p.add_argument("pages", nargs="+")
    p.set_defaults(func=cmd_fetch)
    sub.add_parser("snapshot", help="snapshot every cited command plus the base set").set_defaults(func=cmd_snapshot)
    p = sub.add_parser("stale", help="list pages whose cited output changed between the last two snapshots")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_stale)
    sub.add_parser("list", help="print the commands a snapshot runs").set_defaults(func=cmd_list)
    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
