"""Shared helpers for the Jarvis-Docs tools: page discovery, front matter, read-only commands.

Writing standard: https://github.com/Pengxuan-Zhu-Phys/Jarvis-Books/blob/main/Docs/Jarvis-Docs/WRITING_STANDARD.md
"""
from __future__ import annotations

import shlex
from pathlib import Path

try:
    import yaml
except ImportError:  # MkDocs depends on PyYAML, so a docs environment has it.
    yaml = None

REPO = Path(__file__).resolve().parent.parent
DOCS = REPO / "docs"

PAGE_TYPES = ("home", "tutorial", "concept", "reference", "sampler", "operations", "catalog", "example")
SOURCE_KINDS = ("cmd", "tex", "code", "doc")

# Subcommands that only print installed manuals, schemas, templates or catalogs.
# `-h` / `--help` anywhere in the command is always read-only.
_READ_ONLY = {
    "Jarvis": {"man", "agent", "--version", "-v", "-V", "--refs"},
    "jplot": {"man", "cap", "explain", "template", "-v"},
    "jportal": {"man", "-v"},
    "jopera": {"help", "info", "list", "namespaces"},
    "jsampler": set(),
}
# `Jarvis agent` helpers that read a task file or draft an email are excluded.
_AGENT_EXCLUDED = {"inspect", "request"}


def is_read_only(command: str) -> bool:
    try:
        argv = shlex.split(command)
    except ValueError:
        return False
    if not argv or argv[0] not in _READ_ONLY:
        return False
    if "-h" in argv or "--help" in argv:
        return True
    if len(argv) < 2 or argv[1] not in _READ_ONLY[argv[0]]:
        return False
    if argv[:2] == ["Jarvis", "agent"] and len(argv) > 2 and argv[2] in _AGENT_EXCLUDED:
        return False
    return True


def split_front_matter(text: str):
    """Return (meta, body, body_start_line). meta is None when the page has no front matter."""
    if not text.startswith("---\n"):
        return None, text, 1
    end = text.find("\n---\n", 4)
    if end < 0:
        return None, text, 1
    raw = text[4:end]
    body = text[end + 5:]
    start = raw.count("\n") + 3
    if yaml is None:
        raise SystemExit("PyYAML is not installed. Run: python3 -m pip install -r requirements.txt")
    try:
        meta = yaml.safe_load(raw) or {}
    except yaml.YAMLError as exc:
        meta = {"__error__": str(exc)}
    if not isinstance(meta, dict):
        meta = {"__error__": "front matter is not a mapping"}
    return meta, body, start


def iter_pages(paths):
    """Yield Markdown files under the given files or directories, sorted."""
    seen = set()
    for p in paths:
        p = Path(p)
        files = sorted(p.rglob("*.md")) if p.is_dir() else [p]
        for f in files:
            f = f.resolve()
            if f.suffix == ".md" and f not in seen:
                seen.add(f)
                yield f


def page_sources(meta):
    """Return [(kind, value)] from the `sources` list of a page's front matter."""
    out = []
    for item in (meta or {}).get("sources") or []:
        if isinstance(item, dict) and len(item) == 1:
            kind, value = next(iter(item.items()))
            out.append((kind, str(value)))
        else:
            out.append(("?", str(item)))
    return out


def rel(path: Path) -> str:
    try:
        return str(path.relative_to(REPO))
    except ValueError:
        return str(path)
