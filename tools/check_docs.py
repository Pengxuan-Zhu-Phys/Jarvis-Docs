#!/usr/bin/env python3
"""Check Jarvis-Docs pages against the writing standard.

Pages with front matter (page_type, applies_to, sources) get every check.
Pages without front matter are legacy pages: they are counted, and their
language is checked only with --legacy (legacy findings never fail the run).

Writing standard: https://github.com/Pengxuan-Zhu-Phys/Jarvis-Books/blob/main/Docs/Jarvis-Docs/WRITING_STANDARD.md

Exit codes: 0 no errors, 1 errors (or warnings with --strict), 2 usage error.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from docmeta import (  # noqa: E402
    DOCS, PAGE_TYPES, REPO, SOURCE_KINDS, is_read_only, iter_pages, page_sources, rel,
    split_front_matter, yaml,
)

WORKSPACE = REPO.parent
TEX_DIR = WORKSPACE / "Jarvis-Books" / "TeX" / "Jarvis-HEP-V2 manual"
BOOKS_DOCS = WORKSPACE / "Jarvis-Books" / "Docs"

RULES = {
    "STE-MODAL": ("error", "Use only can, must or will. Write a condition as 'If ...'."),
    "STE-HEDGE": ("error", "Remove the hedge word, or write 'often' or the condition."),
    "STE-LATIN": ("error", "Do not use e.g., i.e., etc. or et al."),
    "STE-CONTRACTION": ("error", "Write the full form ('do not', 'it is')."),
    "STE-SEMICOLON": ("error", "Split the sentence. Do not use a semicolon."),
    "STE-HISTORY": ("error", "Describe the current behaviour only (manual style guide 5.3a)."),
    "STE-DASH": ("warning", "Split the sentence instead of using a dash."),
    "STE-PERFECT": ("warning", "Use the present or past tense, not the present perfect."),
    "STE-PROGRESSIVE": ("warning", "Use the simple present, not the progressive."),
    "STE-LONG": ("warning", "Sentence too long: at most 25 words, 20 in a procedure step."),
    "MD-HTML-MDLINK": ("error", "Raw HTML links to .md files are not rewritten. Use a Markdown link."),
    "MD-NOTION": ("error", "Do not link to Notion. Link to a page on this site."),
    "MD-HOMEPATH": ("error", "Use a relative path or /home/user/, not a real home directory."),
    "MD-ADMONITION": ("error", 'Use note "NOTE", tip "TIP", warning "CAUTION" or danger "WARNING".'),
    "MD-ASIDE": ("warning", 'Use an admonition (!!! note "NOTE") instead of <aside>.'),
    "MD-FENCE-LANG": ("warning", "Give the code block a language (bash, yaml, text, json, python)."),
    "MD-PROMPT": ("warning", "Do not start a command with a '$' prompt."),
    "STRUCT-FRONT-MATTER": ("error", "Front matter needs page_type, applies_to and sources."),
    "STRUCT-SOURCE-CMD": ("error", "A cmd source must be a read-only command (tools/docmeta.py)."),
    "STRUCT-SOURCE-PATH": ("error", "A tex, code or doc source must point to an existing file."),
    "STRUCT-H1": ("error", "A page has exactly one H1 heading."),
    "STRUCT-SECTIONS": ("error", "A required H2 section for this page type is missing."),
    "STRUCT-CLOSER": ("error", "The last H2 section is wrong for this page type."),
    "STRUCT-CONCEPT": ("error", "A concept page needs The problem. / The result you want. / What Jarvis-... does."),
    "STRUCT-OPENER": ("warning", "Keep the opener to at most two paragraphs before the first H2."),
    "SITE-REDIRECT": ("error", "A redirect needs a deleted old .md page and an existing target page."),
}

REQUIRED = {
    "home": ["Start here"],
    "tutorial": ["Before you start", "Next steps"],
    "concept": ["Next steps"],
    "reference": ["Keys", "Failure modes"],
    "sampler": ["How it works", "Minimal card", "Keys", "Checkpoint and resume", "Reading the log", "Summary"],
    "operations": ["Next steps"],
}
CLOSERS = {
    "tutorial": ["Next steps"],
    "concept": ["Next steps"],
    "reference": ["Failure modes", "Not in this block"],
    "sampler": ["Summary"],
    "operations": ["Next steps"],
}
ADMONITIONS = {"note": "NOTE", "tip": "TIP", "warning": "CAUTION", "danger": "WARNING"}
CONCEPT_MARKERS = [
    ("**The problem.**", re.compile(r"\*\*The problem\.\*\*")),
    ("**The result you want.**", re.compile(r"\*\*The result you want\.\*\*")),
    ("**What Jarvis-... does.**", re.compile(r"\*\*What Jarvis-[\w-]+ does\.\*\*")),
]

WORD_RULES = [
    ("STE-MODAL", re.compile(r"\b(should|may|might|would|could|shall)\b", re.I)),
    ("STE-HEDGE", re.compile(
        r"\b(usually|typically|generally|simply|just|very|quite|really|actually|essentially|basically)\b", re.I)),
    ("STE-LATIN", re.compile(r"(?<![\w.])(e\.g\.|i\.e\.|etc\.|et al\.)", re.I)),
    ("STE-CONTRACTION", re.compile(r"\b\w+n['’]t\b|\b\w+['’](?:re|ve|ll|d)\b|\b(?:it|that|there|what|here|let)['’]s\b", re.I)),
    ("STE-SEMICOLON", re.compile(r";")),
    ("STE-HISTORY", re.compile(
        r"\b(?<!is )(?<!are )(?<!be )(?<!was )(?<!were )used to\b"
        r"|\b(no longer|not any more|went away|previously|unlike earlier|in V1|in version 1)\b", re.I)),
    ("STE-DASH", re.compile(r"—|(?<!\d)–(?!\d)|\s--\s")),
    ("STE-PERFECT", re.compile(r"\b(?:has|have|had)\s+(?:been\s+)?[a-z]+(?:ed|en)\b", re.I)),
    ("STE-PROGRESSIVE", re.compile(
        r"\b(?:is|are|was|were)\s+(?!(?:thing|nothing|something|anything|everything|string|during|missing)\b)"
        r"[a-z]+ing\b", re.I)),
]
RAW_RULES = [
    ("MD-NOTION", re.compile(r"notion\.so", re.I)),
    ("MD-HOMEPATH", re.compile(
        r"/Users/(?!user\b|you\b|example\b|name\b)[A-Za-z][\w.-]*"
        r"|/home/(?!user\b|you\b|example\b|name\b)[a-z][\w.-]*")),
]
HTML_MDLINK = re.compile(r"""href=["'][^"']+\.md(?:#[^"']*)?["']""", re.I)

FENCE = re.compile(r"^(\s*)(`{3,}|~{3,})(.*)$")
ADMON = re.compile(r"^\s*(?:!!!|\?\?\?\+?)\s+(\w+)(?:\s+\"([^\"]*)\")?")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
TABLE_SEP = re.compile(r"^\s*\|?[\s:|-]+\|?\s*$")
LIST_ITEM = re.compile(r"^\s*(?:([-*+])|(\d+)[.)])\s+")
INLINE_CODE = re.compile(r"`+[^`]*`+")
LINK = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")
URL = re.compile(r"https?://\S+")
TAG = re.compile(r"<[^>]+>")
ENTITY = re.compile(r"&#?\w+;")
MATH = re.compile(r"\$[^$\n]+\$")
SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])")
WORD = re.compile(r"[A-Za-z0-9][\w'’.-]*")
SHELL_LANGS = {"bash", "sh", "shell", "zsh", "console"}


def clean(line: str) -> str:
    line = INLINE_CODE.sub(" CODE ", line)
    line = LINK.sub(r"\1", line)
    line = URL.sub(" URL ", line)
    line = TAG.sub(" ", line)
    line = ENTITY.sub(" ", line)
    return MATH.sub(" MATH ", line)


class Page:
    def __init__(self, path: Path):
        self.path = path
        self.findings = []
        text = path.read_text(encoding="utf-8")
        self.meta, self.body, self.offset = split_front_matter(text)
        self.legacy = self.meta is None

    def add(self, line: int, rule: str, text: str = ""):
        severity, hint = RULES[rule]
        self.findings.append({"line": line, "severity": severity, "rule": rule,
                              "text": text.strip()[:80], "message": hint})


def check_language(page: Page, line_no: int, text: str):
    for rule, rx in WORD_RULES:
        for m in rx.finditer(text):
            page.add(line_no, rule, m.group(0))


def check_sentences(page: Page, unit):
    start, parts, is_step, _ = unit
    limit = 20 if is_step else 25
    for sentence in SENTENCE_SPLIT.split(" ".join(parts)):
        n = len(WORD.findall(sentence))
        if n > limit:
            page.add(start, "STE-LONG", f"{n} words: {sentence}")


def scan_body(page: Page, structure: bool):
    """Walk the page body once. Collect headings and language findings."""
    headings, opener_paras, seen_h2 = [], 0, False
    fence = None  # (marker char, length, lang)
    unit = None   # [start line, cleaned parts, is_step, is_list]

    def flush():
        nonlocal unit, opener_paras
        if unit:
            check_sentences(page, unit)
            if not seen_h2 and headings and not unit[3]:
                opener_paras += 1
        unit = None

    for i, raw in enumerate(page.body.split("\n")):
        n = i + page.offset
        for rule, rx in RAW_RULES:
            for m in rx.finditer(raw):
                page.add(n, rule, m.group(0))
        if fence:
            stripped = raw.strip()
            if stripped and set(stripped) == {fence[0]} and len(stripped) >= fence[1]:
                fence = None
            elif fence[2] in SHELL_LANGS and raw.lstrip().startswith("$ "):
                page.add(n, "MD-PROMPT", raw)
            continue
        m = FENCE.match(raw)
        if m:
            flush()
            lang = m.group(3).strip().split(" ")[0].lstrip("{.").rstrip("}")
            fence = (m.group(2)[0], len(m.group(2)), lang.lower())
            if structure and not lang:
                page.add(n, "MD-FENCE-LANG", raw)
            continue
        if HTML_MDLINK.search(raw):
            page.add(n, "MD-HTML-MDLINK", HTML_MDLINK.search(raw).group(0))
        if structure and "<aside" in raw.lower():
            page.add(n, "MD-ASIDE", raw)
        if not raw.strip():
            flush()
            continue
        m = ADMON.match(raw)
        if m:
            flush()
            kind, title = m.group(1).lower(), m.group(2)
            if structure and (kind not in ADMONITIONS or title != ADMONITIONS[kind]):
                page.add(n, "MD-ADMONITION", raw)
            continue
        m = HEADING.match(raw)
        if m:
            flush()
            level, title = len(m.group(1)), m.group(2)
            headings.append((level, title, n))
            if level == 2:
                seen_h2 = True
            check_language(page, n, clean(title))
            continue
        if raw.lstrip().startswith("|"):
            flush()
            if not TABLE_SEP.match(raw):
                check_language(page, n, clean(raw))
            continue
        if raw.lstrip().startswith("<"):
            flush()
            continue
        text = clean(raw)
        check_language(page, n, text)
        m = LIST_ITEM.match(raw)
        if m:
            flush()
            unit = [n, [LIST_ITEM.sub("", text, count=1)], bool(m.group(2)), True]
        elif unit:
            unit[1].append(text.strip())
        else:
            unit = [n, [text.strip()], False, False]
    flush()
    return headings, opener_paras


def check_source_path(kind: str, value: str):
    if kind == "code":
        top = WORKSPACE / Path(value).parts[0]
        return (not top.exists()) or (WORKSPACE / value).exists()
    if kind == "tex":
        if not TEX_DIR.exists():
            return True
        return any((TEX_DIR / d / f"{value}.tex").exists() for d in ("chapters", "appendix"))
    if kind == "doc":
        return (not BOOKS_DOCS.exists()) or (BOOKS_DOCS / value).exists()
    return True


def check_front_matter(page: Page) -> str | None:
    meta = page.meta
    if "__error__" in meta:
        page.add(1, "STRUCT-FRONT-MATTER", meta["__error__"])
        return None
    ptype = meta.get("page_type")
    if ptype not in PAGE_TYPES:
        page.add(1, "STRUCT-FRONT-MATTER", f"page_type: {ptype!r}")
        ptype = None
    applies = meta.get("applies_to")
    if not isinstance(applies, str) or not re.search(r"\S+ \d+\.\d+", applies):
        page.add(1, "STRUCT-FRONT-MATTER", f"applies_to: {applies!r}")
    sources = page_sources(meta)
    if not sources:
        page.add(1, "STRUCT-FRONT-MATTER", "sources: empty")
    for kind, value in sources:
        if kind not in SOURCE_KINDS:
            page.add(1, "STRUCT-FRONT-MATTER", f"source kind {kind!r}: {value}")
        elif kind == "cmd" and not is_read_only(value):
            page.add(1, "STRUCT-SOURCE-CMD", value)
        elif not check_source_path(kind, value):
            page.add(1, "STRUCT-SOURCE-PATH", f"{kind}: {value}")
    return ptype


def check_structure(page: Page, ptype: str | None, headings, opener_paras: int):
    h1 = [h for h in headings if h[0] == 1]
    if len(h1) != 1:
        page.add(h1[1][2] if len(h1) > 1 else page.offset, "STRUCT-H1", f"{len(h1)} H1 headings")
    if opener_paras > 2:
        page.add(h1[0][2] if h1 else page.offset, "STRUCT-OPENER", f"{opener_paras} paragraphs")
    if not ptype:
        return
    h2 = [h[1] for h in headings if h[0] == 2]
    for name in REQUIRED.get(ptype, []):
        if name not in h2:
            page.add(page.offset, "STRUCT-SECTIONS", f"## {name}")
    if ptype in CLOSERS and h2 and h2[-1] not in CLOSERS[ptype]:
        page.add(page.offset, "STRUCT-CLOSER", f"last H2 is '{h2[-1]}', expected {' or '.join(CLOSERS[ptype])}")
    if ptype == "concept":
        for label, rx in CONCEPT_MARKERS:
            if not rx.search(page.body):
                page.add(page.offset, "STRUCT-CONCEPT", label)


def load_config():
    """Return mkdocs.yml as a dict (unknown YAML tags become None), or None."""
    if yaml is None:
        return None

    class Loader(yaml.SafeLoader):
        pass

    Loader.add_multi_constructor("", lambda loader, suffix, node: None)
    try:
        cfg = yaml.load((REPO / "mkdocs.yml").read_text(encoding="utf-8"), Loader=Loader)
    except (OSError, yaml.YAMLError):
        return None
    return cfg if isinstance(cfg, dict) else None


def nav_pages(cfg):
    """Return the set of docs-relative paths listed in the nav."""
    found = set()

    def walk(node):
        if isinstance(node, str) and node.endswith(".md"):
            found.add(node)
        elif isinstance(node, list):
            for x in node:
                walk(x)
        elif isinstance(node, dict):
            for x in node.values():
                walk(x)

    walk(cfg.get("nav") or [])
    return found


def check_redirects(cfg):
    """The redirects plugin writes its page over a real page without a warning: catch that here."""
    maps = {}
    for plugin in cfg.get("plugins") or []:
        if isinstance(plugin, dict) and isinstance(plugin.get("redirects"), dict):
            maps = plugin["redirects"].get("redirect_maps") or {}
    findings = []

    def add(text):
        severity, hint = RULES["SITE-REDIRECT"]
        findings.append({"line": 0, "severity": severity, "rule": "SITE-REDIRECT", "text": text, "message": hint})

    for old, new in maps.items():
        old, new = str(old), str(new)
        if not old.endswith(".md"):
            add(f"{old}: the old path is not a .md page")
        elif (DOCS / old).exists():
            add(f"{old}: the old page still exists and the redirect will hide it")
        target = new.split("#", 1)[0]
        if not new.lower().startswith(("http://", "https://")) and not (DOCS / target).is_file():
            add(f"{old} -> {new}: the target page does not exist")
    return findings


def check_page(path: Path, legacy_lint: bool) -> Page:
    page = Page(path)
    if page.legacy:
        if legacy_lint:
            scan_body(page, structure=False)
        return page
    ptype = check_front_matter(page)
    headings, opener_paras = scan_body(page, structure=True)
    check_structure(page, ptype, headings, opener_paras)
    page.findings.sort(key=lambda f: (f["line"], f["rule"]))
    return page


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Check Jarvis-Docs pages against the writing standard.")
    ap.add_argument("paths", nargs="*", help="pages or directories (default: docs/)")
    ap.add_argument("--json", action="store_true", help="print one JSON object")
    ap.add_argument("--strict", action="store_true", help="count warnings as errors")
    ap.add_argument("--legacy", action="store_true", help="also check the language of legacy pages")
    ap.add_argument("--rules", action="store_true", help="list the rules and exit")
    args = ap.parse_args(argv)

    if args.rules:
        for rule, (severity, hint) in RULES.items():
            print(f"{rule:20} {severity:8} {hint}")
        return 0
    paths = [Path(p) for p in args.paths] or [DOCS]
    missing = [str(p) for p in paths if not p.exists()]
    if missing:
        print(f"error: no such file or directory: {', '.join(missing)}", file=sys.stderr)
        return 2

    pages = [check_page(p, args.legacy) for p in iter_pages(paths)]
    standard = [p for p in pages if not p.legacy]
    errors = sum(f["severity"] == "error" for p in standard for f in p.findings)
    warnings = sum(f["severity"] == "warning" for p in standard for f in p.findings)
    legacy = [p for p in pages if p.legacy]
    not_in_nav, site_findings = [], []
    whole_site = not args.paths or any(p.resolve() == DOCS.resolve() for p in paths)
    cfg = load_config() if whole_site else None
    if cfg is not None:
        nav = nav_pages(cfg)
        not_in_nav = sorted(str(p.path.relative_to(DOCS.resolve())) for p in pages
                            if str(p.path.relative_to(DOCS.resolve())) not in nav)
        site_findings = check_redirects(cfg)
        errors += len(site_findings)
    failed = errors > 0 or (args.strict and warnings > 0)

    if args.json:
        print(json.dumps({
            "ok": not failed,
            "summary": {"standard_pages": len(standard), "errors": errors, "warnings": warnings,
                        "legacy_pages": len(legacy), "not_in_nav": len(not_in_nav)},
            "pages": [{"path": rel(p.path), "legacy": p.legacy,
                       "page_type": (p.meta or {}).get("page_type"),
                       "applies_to": (p.meta or {}).get("applies_to"),
                       "findings": p.findings} for p in pages if p.findings or not p.legacy],
            "legacy_pages": [rel(p.path) for p in legacy],
            "not_in_nav": not_in_nav,
            "site_findings": site_findings,
        }, indent=2))
        return 1 if failed else 0

    for p in pages:
        if not p.findings:
            continue
        label = "legacy" if p.legacy else f"{(p.meta or {}).get('page_type')}, {(p.meta or {}).get('applies_to')}"
        print(f"{rel(p.path)}  [{label}]")
        for f in p.findings:
            print(f"  L{f['line']:<5} {f['severity']:8} {f['rule']:20} {f['text']!r}  {f['message']}")
    if site_findings:
        print("mkdocs.yml  [site]")
        for f in site_findings:
            print(f"  {f['severity']:8} {f['rule']:20} {f['text']}")
    if not_in_nav:
        print(f"Not in mkdocs.yml nav ({len(not_in_nav)}): {', '.join(not_in_nav)}")
    print(f"Standard pages: {len(standard)} ({errors} errors, {warnings} warnings). "
          f"Legacy pages without front matter: {len(legacy)}.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
