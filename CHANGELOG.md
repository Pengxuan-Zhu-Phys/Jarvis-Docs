# Changelog

Changes to the Jarvis-Docs site.

Each publication of the site gets one heading: `## YYYY-MM-DD — Jarvis-HEP X.Y.Z`.
The version is the Jarvis-HEP release that the changed pages describe. Until then,
changes collect under `## Unreleased`.

## 2026-12-20 — Jarvis-HEP 2.1.5

- Checkpoint and Resume explains how to back up a scan and check for missing or
  repeated results. Distributed Runtime covers the retry limit and pending results.
- The CSV replay example selects only input parameters. Check a Calculator Module
  explains repeated point IDs and short CSV files.
- The Profile1D example includes the EggBox module. The page explains how to check
  that predictions match the best parameter.
- The MCMC pages distinguish proposals from chain positions and explain the
  256-event window for the log-likelihood diagnostics.
- Installation, the plotting commands and the font instructions cover Jarvis-PLOT
  2.2.1, including publication layouts and A4 reports.
- Links to renamed sections still open the corresponding content.
- Links that opened "404 Not Found" are replaced or removed on the Command-Line Reference,
  Write and Load Your Own Sampler and Units pages.
- The guide covers Jarvis-HEP 2.1.5, Jarvis-Operas 1.6.1,
  Jarvis-HEP-Portal 1.5.6 and Jarvis-HEP-Sampler 1.2.2.
- The checkpoint, resume and summary sections of the sampler pages, the Checkpoint and Resume
  page and the external sampler page describe the current checkpoint files and the resume checks.
- The Operas pages list the current functions and show how to call a function from Python.
- New page for the plot method `pie`, and a section about the web style cards.
- The Installation page and the plot pages tell how to install the font Fira Code, which the
  figures with the Jarvis badge need.
- The notes about plot problems agree with Jarvis-PLOT 2.1.17, and the gallery figures are new.

## 2026-12-13 — Jarvis-HEP 2.1.4

- The File Formats page covers SLHA block writes, MSSM spectrum conversion, DAT table validation and schema checks with HEP 2.1.4 and Portal 1.5.5.

## 2026-10-31 — Jarvis-HEP 2.1.2

### Added

- Notices in the style of a maintenance manual: WARNING, CAUTION, NOTE and TIP boxes
  (Markdown admonitions).
- Syntax highlighting in code blocks and a permanent link on each heading.
- Definition lists, Markdown inside HTML blocks and attribute lists for page layout.
- Redirects (`mkdocs-redirects`): the old address of a moved or deleted page opens the
  nearest current page.
- Core Concepts page: the running scan, the project root, tokens, u-space, the Sample
  lifecycle and observables.
- Units page: the unit contract, unit modules in the task card, `jopera call`
  conversions, the unit symbols and the `JV2-UNIT` codes.
- Advanced pages: Distributed Runtime (the processes, the Redis keys and the life of a
  Worker), Performance (measure first, Workers, pools and storage) and Reproducibility
  (determinism, the seed, the identity of a run and the bundle).
- Reference pages: Glossary, Troubleshooting (symptom, cause and steps, in the order of a
  run) and Citing Jarvis and the PDF Manual (`Jarvis --refs` and
  `Jarvis download-manual`).

### Changed

- The navigation follows the parts of the Jarvis-HEP PDF manual: Getting Started, The Task
  Card, Workflow Backends, Operas, Samplers, Running and Outputs, Plotting with
  Jarvis-PLOT, Advanced and Reference. All sampler, plot method and research example
  pages are in the navigation.
- The PTMCMC page address is `samplers/ptmcmc/`. The old address `samplers/tpmcmc/`
  opens it.
- Getting Started pages describe Jarvis-HEP 2.1.2: Home, Installation (Redis and the
  smoke test), Quick Start, Your First Calculator and the YAML Primer. Each task card on
  these pages was run with the current release.
- Task Card pages describe Jarvis-HEP 2.1.2: The Task Card, Expressions and Tokens, The
  Sampling Block, Variables, LogLikelihood, EnvReqs and Validate a Task Card. Each key and
  diagnostic was checked with `Jarvis validate`.
- Command-Line Reference describes each `Jarvis` command of 2.1.2.
- Sampler pages describe Jarvis-HEP 2.1.2: Choosing a Sampler, the fifteen built-in
  methods, SliceMCMC, Write and Load Your Own Sampler, and Nuisance Parameters. Each page
  has a minimal card, the keys with their defaults and validation codes, the checkpoint
  and a real log. Each card and each code was checked with a live run.
- Nuisance Parameters is one reference page. It gives the lower-case keys of 2.1.2. The
  old address `samplers/nuisance-profile1d/` opens it.
- Workflow Backend pages describe Jarvis-HEP 2.1.2: Commands and the Workflow (new),
  Calculators, File Formats and LibDeps. Each key, log line and error message was checked
  with a live run.
- Operas pages: Operas in the Task Card, Use the Jarvis-Operas Registry and the Function
  Catalog describe Jarvis-HEP 2.1.2 and Jarvis-Operas 1.5.1. The catalog lists the 90
  shipped functions with their units and mass ranges.
- Running and Outputs pages describe Jarvis-HEP 2.1.2: Check a Calculator Module, The AI
  Agent Interface, Standalone Projects, Checkpoint and Resume, Scan Outputs, Monitor and
  Stop a Scan, and Logs. Each command and its output was checked with a live run.
- Plotting pages describe Jarvis-PLOT 2.1.13: the overview, Plot Quick Start, The Plot
  Scene, DataSet, Figures and Layers, Coordinates and Expressions, Transforms, Functions
  and Interpolators, Figure Types, Style Cards and Fonts, Axes, jplot Commands, Plot
  Recipes (new) and Plot Troubleshooting. Each scene was drawn with the current release.
- Plot Methods: one page for each of the 30 methods, with its coordinates from
  `jplot cap methods` and a tested example. `corrplot`, `hist2d` and `stairs` are new.
- The Gallery images were drawn again from the YAML on the method and figure-type pages.
- Profiling and Cache is a part of Transforms. The old address
  `jarvisplot/profiling-preprofiling-cache/` opens it.
- Research Examples: the index and the five example pages give the source of each scene,
  the Jarvis-PLOT 1.x release that made it, and the steps to check it with
  `jplot doctor`. The scene files and the figures are as they were made.

### Removed

- Pages for nine sampling methods that Jarvis-HEP does not have: Diver, DNN, RobustAM,
  DREAM, DREAMLite, ESS, MALA, HMC and NUTS. Their old addresses open Choosing a Sampler.
- The `Utils` page. `Utils` is not a task-card key. The old address opens The Task Card.
- The package summary page (the old address opens Home) and the `tutorial/old.zip`
  download.

### Maintenance

- `README.md` with build, check and publication steps.
- `tools/check_docs.py` checks pages against the writing standard: Simplified
  Technical English, front matter, sections of each page type, notices, links and paths.
- `tools/sources.py` runs the read-only commands that pages cite. It saves their output
  and lists the pages to check after a Jarvis release.
- Git ignores the `.sources/` output directory.
- Retired pages and files move to `archive/`. MkDocs does not publish this directory.
- `tools/check_docs.py` checks the redirects in `mkdocs.yml`: the old file must not
  exist, and the target page must exist.
- `requirements.txt` keeps `mkdocs-redirects` below 1.2.3. Version 1.2.3 adds a
  dependency on the ProperDocs fork of MkDocs.

## Earlier changes

The Git history records the changes before this file.
