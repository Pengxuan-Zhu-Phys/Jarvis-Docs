---
page_type: operations
applies_to: Jarvis-PLOT 2.2.1
sources:
  - cmd: jplot cap styles
  - cmd: jplot report -h
  - tex: 50-plot-tools
  - cmd: jplot -h
  - cmd: jplot cap -h
  - cmd: jplot config -h
  - cmd: jplot cache -h
  - cmd: jplot fonts -h
  - cmd: jplot explain -h
---

# jplot Commands

A scene has many words: method names, transform keys, column names, colour maps. Each wrong word costs one draw. `jplot` tells you the correct words, and checks a scene before you draw it. When a check fails, the message tells you what to do.

`Jarvis plot` sends its arguments to `jplot`. The two commands are the same. See [Jarvis-PLOT Overview](jarvisplot.md).

## The commands

The commands are in groups, like the places in a workshop: measuring tools, a bench to write and edit, inspectors, the machine, and a broom.

Discover:

- `jplot data`: reads a data file: `describe`, `head`, `eval`, `suggest-axes`. See [DataSet](dataset.md#read-the-data-before-you-write).
- `jplot cap`: lists the correct words.
- `jplot man`: the manual of Jarvis-PLOT, in the command.
- `jplot explain`: explains a `JP-` code, or expands a figure type.
- `jplot fonts`: shows and changes the typography card. See [Style Cards and Fonts](style.md#fonts).

Draft and edit:

- `jplot template`, `jplot suggest`: write a first scene. See [Figure Types](figure-types.md).
- `jplot config`: reads and changes a scene by address.

Judge:

- `jplot doctor`, `jplot dryrun`: check a scene and do not draw.

Render:

- `jplot <scene>.yaml`: draws the figures.
- `jplot report`: checks a JSON card or builds an A4 report. See [A4 reports](#a4-reports).

Maintain:

- `jplot cache`: lists and removes caches.

Flowchart:

- `jplot flowchart`: draws the flowchart of a scan. It does not read a plot scene.

Two rules apply to each command:

- With `--json`, or when the output goes to a pipe or a file, the command prints one JSON object. Its keys are `api_version`, `kind`, `ok`, `data`, `diagnostics` and `error`.
- The exit code is `0` for success, `1` for a failed check or search, and `2` for an incorrect command line.

## Find the correct words

`jplot cap` lists each closed vocabulary. The list comes from the installed Jarvis-PLOT, thus it is always current.

- `jplot cap methods`: the drawing methods and their coordinates. Jarvis-PLOT 2.2.1 has 31. See [Plot Methods](methods.md).
- `jplot cap transforms`: the transform steps and their keys. Jarvis-PLOT 2.2.1 has 19. See [Transforms](transforms.md).
- `jplot cap types`: the figure types. Jarvis-PLOT 2.2.1 has 4.
- `jplot cap styles`: the style cards and the axes of each card. Jarvis-PLOT 2.2.1 has 43.
- `jplot cap cmaps`: the colour maps of Jarvis-PLOT and of Matplotlib. Jarvis-PLOT 2.2.1 adds 12 maps of its own.
- `jplot cap funcs`: the functions of an expression. It shows a sample of the names.
- `jplot cap datasets`: the `DataSet` types and the generated data. Jarvis-PLOT 2.2.1 has 6 types.
- `jplot cap cli`: the commands of this page.
- `jplot cap all`: all of the above, in one JSON document.

`jplot man` is the manual in the command. Without an argument, it lists the topics. A page has the contract, an example, notes and traps:

- A method: `jplot man scatter`.
- A transform: `jplot man transform.profile`.
- A topic, for example `workflow`, `yaml-root`, `data-columns`, `field-interp`, `style-axes`, `legend`, `fonts`, `doctor`, `cache`, `agent-output` or `agent-readme`.

On a terminal, a page is short. With `--json`, you get the full page. If a page and this site disagree, the page is correct for your version.

## Check a scene

A scene can be wrong in three ways:

- The shape: a key that does not exist, or a value of the wrong type.
- The data: a column that does not exist, or a filter that removes all rows.
- The picture: an empty figure, or a range that does not show the data.

Two commands find these problems. Neither draws a figure.

- `jplot doctor <scene>`: checks the keys, the types, the references between layers and data, the file paths, the columns, and the keys that Jarvis-PLOT ignores. Then a light dry run. `--no-columns` skips the column check.
- `jplot dryrun <scene>`: checks the data only. It loads each table, runs the light steps, and counts the rows of each data set and each layer. It looks for the problems of a picture (`JP-VIZ-*`).

Run `jplot doctor` before each draw:

```bash
jplot doctor bad.yaml
```

```text
bad.yaml: doctor  status=failed  coverage=full  renderable=False
  validate: 3 error(s), 1 warning(s)
  dryrun:   0 error(s), 0 warning(s)

JP-COL-001 [error] $.Figures[0].layers[0].coordinates.y.expr
  dataset 'samples' has no column 'yy'. Did you mean 'y'?
  -> Run `jplot data describe <file>` for the real column names; that is the only reliable source.

JP-MTH-001 [error] $.Figures[0].layers[0].method
  unknown method 'scater'. Did you mean 'scatter'?
  -> Set layers[].method to a name from jplot cap methods.

JP-OWN-001 [warning] $.Figures[0].layers[0].coordinates.x.lim
  'lim' is accepted here but never read; it has no effect
  -> Move it to frame.<axes>.xlim / ylim.
```

Read each block from the top:

1. The code tells the kind of problem.
2. The path tells where. `$.Figures[0].layers[0].method` is the first layer of the first figure.
3. The text tells what is wrong. It often gives a suggestion: `Did you mean`.
4. The arrow tells what to do.

The exit code is `0` when the structure is correct and `1` for a failure. Jarvis-PLOT never changes your scene to repair it. Edit the scene and run `doctor` again.

!!! note "NOTE"
    A scene with a figure type or a heavy transform gives the status `partial_renderable` and `JP-VIZ-010`. This is not an error. The check skips the heavy steps. Do not change a correct scene because of this status.

!!! warning "CAUTION"
    Check the rendered figure as well as the output of `doctor`.

    - A scene with `project.workdir`: `doctor` starts a relative `DataSet.path` from the folder of the scene, not from the workdir. It gives `JP-DAT-004`, and the figure draws.
    - A `profile_2d` figure with `credible_region`: `doctor` gives `JP-VIZ-001` for the contour layer and the status `failed`. The figure draws.
    - For a missing font or weight, run `jplot fonts check`. See [Style Cards and Fonts](style.md#fonts).

## The diagnostic codes

Each problem has a code of the form `JP-<FAMILY>-<number>`. Get the remedy and an example for one code:

```bash
jplot explain JP-OWN-001
```

```text
JP-OWN-001: Move the ignored setting to the owner shown in context.belongs_to; axis limits and labels belong under frame.<axes>.
example:
frame:
  ax:
    xlim: [0, 1]
```

| Family | What the codes tell |
| --- | --- |
| `JP-YML` | The file: it does not exist, the syntax is wrong, `DataSet` or `Figures` is missing |
| `JP-SCH` | The schema: an unknown key (`001`), a missing key (`002`), a value not in the list (`003`), a wrong type (`004`), a wrong shape (`005`), a broken constraint (`009`) |
| `JP-DAT`, `JP-REF`, `JP-FIG` | The data and the names: a path to nowhere (`JP-DAT-004`), a name used two times (`JP-DAT-005`, `JP-FIG-003`), an unknown `source` (`JP-REF-001`) |
| `JP-COL`, `JP-EXP` | The columns and the expressions: a missing column (`JP-COL-001`), an expression with an error (`JP-EXP-001`, `JP-EXP-002`) |
| `JP-MTH` | The methods: unknown (`001`), a missing coordinate (`002`), a method that does not fit the axes (`003`), no method (`004`) |
| `JP-LAY` | The layers: no `axes` (`001`), expression coordinates and no `data` (`002`) |
| `JP-OWN` | A key that Jarvis-PLOT accepts and ignores (`001`) |
| `JP-LEG` | The legend: a wrong declaration (`001`), a card or template (`003`), the groups or the roles (`005`) |
| `JP-VIZ` | The picture: an axes that the style card does not have (`000`), an empty layer (`001`), data outside the axes (`002`), an empty table after a filter (`003`), a small colour range (`004`), a log scale with values ≤ 0 (`005`), one layer that covers another (`006`), heavy steps skipped (`010`) |
| `JP-TPL` | The command `suggest`: a wrong file, kind or column |
| `JP-AGT` | The digest for an agent |
| `JP-FOR`, `JP-COR`, `JP-PIE` | The forest, the correlation matrix and the pie |
| `JP-WEB` | The web cards |

Each code has a level:

- An `error` stops the draw.
- A `warning` does not stop the draw.
- An `info` message, such as `JP-VIZ-010`, tells a fact.

`jplot explain` has two more uses. `jplot explain posterior_2d` shows the layers of a figure type. `jplot explain <scene>` expands each type of the scene and does not change the file.

## Edit a scene by address

A script that changes one value in a scene must not search the text. `jplot config` reads and writes a value by its address. An address uses the names of the figures and the layers: `Figures[st_log].layers[pts].style.s`. This is why each layer must have a `name`.

- `jplot config paths <scene>`: Lists the addresses of the scene.
- `jplot config get <scene> <address>`: Prints one value, or a block.
- `jplot config set <scene> <address> <value>`: Sets a value. Jarvis-PLOT checks the scene, then prints the difference. `--write` saves it.
- `jplot config rm <scene> <address>`: Removes a key or a list item, with the same rules.
- `jplot config expand <scene>`: Expands the figure types to layers. `--figure NAME` expands one figure.

```bash
jplot config paths st.yaml
```

```text
  DataSet[samples]
  DataSet[samples].path
  DataSet[samples].type
  Figures[st_log]
  Figures[st_log].style
  Figures[st_log].layers[pts]
  Figures[st_log].layers[pts].method
  Figures[st_log].layers[pts].style
```

!!! warning "CAUTION"
    `config set --write`, `config rm --write` and `config expand --write` write the file again with a standard layout. The comments of the file can be lost. Read the difference first. It is the default output.

## Fonts

- `jplot fonts list` shows the shared aliases in the terminal. Use `--all` for the inventory or `--filter Fira` for one family.
- `jplot fonts show [ROLE]` shows the current settings. Add `--recommended` for the defaults.
- `jplot fonts resolve @mono --weight 600` finds the file for a particular weight.
- `jplot fonts check [CARD]` checks the shared settings or a document. A missing face gives exit code `1`. Use `--strict` to reject substitutions.
- `jplot fonts install standard` installs Fira Code and Liberation Sans. Give a local file path in place of `standard` to install one file.
- `jplot fonts remove FACE_ID --dry-run` previews removal of a managed font. System fonts stay in place.
- `jplot fonts set roles.title.size_pt 14` sets the title size for later runs.
- `jplot fonts reset [PATH]` restores one setting or all settings.

See [Style Cards and Fonts](style.md#fonts) for the aliases and the default families.

## A4 reports

Use a JSON report card for a multi-page document. For a card named `report.json`, follow these steps.

1. Run `jplot report validate report.json` to check the layout.
2. Run `jplot report inspect report.json` to see where each component goes.
3. Run `jplot report build report.json --out report --both` to write print and design PDFs.

The separate option `jplot demo.yaml --report` writes diagnostics for a plot scene.

## The cache

Jarvis-PLOT keeps the tables and the heavy results in `.cache/` in the workdir. See [Transforms](transforms.md#the-cache). A central file, `plot.json` in `JARVIS_HOME`, lists all caches.

Jarvis-PLOT cleans at the start and the end of each run. It keeps the total under 5 GiB, and removes the caches that no run used for 30 days. To change the limits, set `max_size_gib` and `max_age_days` in `plot-cache.json`, or the environment variables `JP_CACHE_MAX_GIB` and `JP_CACHE_MAX_AGE_DAYS`.

```bash
jplot cache list
```

```text
Registry: /home/you/.jarvis/plot.json
Caches: 135 · Size: 232.49 MiB
Policy: 5 GiB · 30 days · idle caches only
```

- `jplot cache list`: The caches, with their size and the time of the last use.
- `jplot cache scan <directory>`: Adds the old caches of a folder tree to the list.
- `jplot cache clean`: Needs `--all`, or one or more `--workdir PATH`. A path includes all folders below it. `--older-than N` limits the clean to caches not used for *N* days. `--dry-run` shows the caches and removes nothing.

`cache clean` skips a cache that a run uses. Your data, your figures and the other files in `.cache/` stay.

## Options of a draw

- `--design` adds a design grid to each figure. See [Publication figures](style.md#publication-figures).
- `--print`: Draws the final figures without the badge. After all figures are saved, removes the cache of this run.
- `--report`: Writes `<scene>.render-report.json` next to the scene. It gives the points of each layer, the part of finite values, and the ranges of the data, the axes and the colours.
- `--rebuild-cache`: Calculates the cache again. It fails if another run uses the cache.
- `--debug`, `-d`: More messages in the log. For a pie without the key `debug`, also the layout guides on the figure.
- `--parse-data`: Reads the data sets and writes a scene with their metadata to `<stem>.parsed.yaml`. `--out` sets the path. `--inplace` writes the input scene.

`--out` does not change the folder of the figures. The figures go to `output.dir`. See [The Plot Scene](yaml-schema.md#output).

## A digest for an agent

A coding agent cannot look at a picture. It can read numbers. The figure key `agent_output` writes a short JSON digest of the figure when Jarvis-PLOT draws it:

```yaml
Figures:
  - name: posterior
    type: posterior_2d
    style: [a4paper_2x1, rectcmap]
    data: samples
    x: {expr: x, lim: [0, 5]}
    y: {expr: y, lim: [0, 5]}
    weight: {expr: "exp(LogL)"}
    agent_output:
      method: voronoi
      max_cells: 64
      path: auto
      seed: 0
```

| Key | Meaning |
| --- | --- |
| `method` | Only `voronoi` |
| `max_cells` | The largest number of cells, from 4 to 50000. It is a limit, not a grid |
| `path` | `auto` writes `<output.dir>/<name>.agent.json` |
| `seed` | Sets the random choices |

- The digest is lossy. It keeps the site, the box, the count, the mass, the density and the area of each cell, not the samples.
- The keys of the file are `figure`, `lossy`, `algorithm`, `provenance`, `axes`, `global`, `highlights` and `cells`.
- `provenance` gives the number of source rows, a hash of the data and the version of Jarvis-PLOT.
- `doctor` lists the planned digests. Only a draw writes them.

Delete the digests and the render reports when the figures are final.

!!! tip "TIP"
    A loop for you and for an agent:

    1. Read the columns with `jplot data describe`.
    2. Get the correct words with `jplot cap` and `jplot man`.
    3. Write the scene.
    4. Check it with `jplot doctor`, and correct it from the codes.
    5. Draw it with `--report`.
    6. Read the figure or the digest, and do the loop again.

    `jplot man agent-readme` describes this loop.

## Next steps

- [Plot Troubleshooting](faq-troubleshooting.md): the symptoms of a bad figure and their remedies.
- [Plot Recipes](recipes.md): complete scenes for common figures.
