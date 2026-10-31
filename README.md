# Jarvis-Docs

Jarvis-Docs is the online user guide for Jarvis-HEP and its ecosystem packages:
Jarvis-HEP, Jarvis-HEP-Sampler, Jarvis-Operas, Jarvis-PLOT and Jarvis-Portal.

- Site: <https://pengxuan-zhu-phys.github.io/Jarvis-Docs/>
- Pages: `docs/`. Navigation and Markdown extensions: `mkdocs.yml`.
- Writing standard, task ledger and agent workflow:
  [Jarvis-Books `Docs/Jarvis-Docs/`](https://github.com/Pengxuan-Zhu-Phys/Jarvis-Books/blob/main/Docs/Jarvis-Docs/README.md).
- PDF user manual: `Jarvis download-manual`, or the
  [Jarvis-HEP releases](https://github.com/Pengxuan-Zhu-Phys/Jarvis-HEP/releases).

## Status

The pages describe Jarvis-HEP 2.1.2 and Jarvis-PLOT 2.1.13. Each page starts with front
matter (`page_type`, `applies_to`, `sources`) and follows the current writing standard.
Its `applies_to` field gives the package version that the page was checked against. The
research example pages keep their scenes and figures as they were made with
Jarvis-PLOT 1.x. The old pages are in `archive/`. The task ledger in Jarvis-Books lists
the open tasks.

## Writing rules in short

The pages use Simplified Technical English (ASD-STE100), the language of aircraft
maintenance manuals:

- Short sentences: one idea in each sentence.
- Procedures with numbered steps: one action in each step, with the expected result.
- Notices before the step that they apply to: **WARNING** (wrong results or lost data),
  **CAUTION** (a failed run or lost compute time), **NOTE** (useful information).
- Facts come from the installed command-line tools and the source code, not from memory.

The full rules are in the writing standard.

## Build the site on your computer

You need Python 3.10 or later.

1. Install the build tools:

   ```bash
   python3 -m pip install -r requirements.txt
   ```

2. Start the preview server, then open <http://127.0.0.1:8000/>:

   ```bash
   mkdocs serve
   ```

3. Before you send a change, build the site in strict mode. The build must finish
   without warnings:

   ```bash
   mkdocs build --strict
   ```

## Check the pages

`tools/check_docs.py` checks pages against the writing standard. It checks the language,
the front matter, the sections of each page type and the Markdown markup.

```bash
python3 tools/check_docs.py docs/samplers/mcmc.md
```

Without a path, it checks all of `docs/`. Pages without front matter are legacy pages.
The tool counts them but does not check them. Add `--json` for output that an agent
can read, `--strict` to count warnings as errors, and `--rules` to list the rules.

## Move or retire a page

Other sites can link to the old address of a page. The old address must open the
nearest current page, not "404 Not Found".

1. In `mkdocs.yml`, add the line `old/page.md: new/page.md` under
   `plugins.redirects.redirect_maps`.
2. Move the old file from `docs/` to `archive/` and keep its path. For example,
   `docs/core/utils.md` goes to `archive/docs/core/utils.md`.
3. Change the links in other pages to the new address.

If the old file stays in `docs/`, the redirect replaces it with no warning.
`tools/check_docs.py` without a path checks each redirect. `mkdocs build --strict` stops
when a redirect goes to a page that does not exist. Do not add `-q`, because `-q` hides
this warning.

## Collect the source of truth

Each page lists its sources in its front matter. `tools/sources.py` runs the cited
read-only commands (for example `Jarvis man sampler.MCMC --json`) and saves the output
in `.sources/`. Git ignores this directory.

```bash
python3 tools/sources.py fetch docs/samplers/mcmc.md
```

After a Jarvis release, find the pages that need a check:

```bash
python3 tools/sources.py snapshot
python3 tools/sources.py stale
```

`stale` compares the last two snapshots. It lists each command with a changed output
and the pages that cite that command.

## Repository layout

| Path | Contents |
| --- | --- |
| `docs/` | Site pages, images and style sheets |
| `archive/` | Retired pages and files. MkDocs does not publish this directory |
| `mkdocs.yml` | Site settings, navigation and Markdown extensions |
| `tools/` | Page checker and source collector |
| `requirements.txt` | Build dependencies |
| `CHANGELOG.md` | Changes that readers can see |

## Publish

The maintainer publishes the site to the `gh-pages` branch with `mkdocs gh-deploy`.

## License

MIT. See `LICENSE`.
