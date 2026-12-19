---
page_type: concept
applies_to: Jarvis-HEP 2.1.5, Jarvis-PLOT 2.2.1
sources:
  - cmd: jplot fonts -h
  - tex: 41-jarvisplot
  - cmd: jplot -h
  - cmd: Jarvis plot -h
  - cmd: jplot man
  - code: Jarvis-HEP/jarvishep2/plot_scene.py
---

# Jarvis-PLOT Overview

This page defines four concepts: the plot scene, the `Jarvis plot` command, the figures of each run, and a scene from your data.

## The plot scene

**The problem.** After a scan, you need figures: scatter plots, posteriors, contours. If you write plotting code for each scan, you do the same work many times. When the scan becomes larger, you must find and run the code again.

**The result you want.** You describe a figure one time, in a file. When the data changes, you draw it again with one command.

**What Jarvis-PLOT does.** You write a *scene*, a YAML file that describes the figure. Jarvis-PLOT reads the data, applies the transforms and draws the figure. You write no Python.

An analogy: a scene is the drawing of a building, and Jarvis-PLOT is the builder. When the data changes, you give the same drawing to the builder again.

A scene has three main blocks:

```text
DataSet      the data files, each with a name
   ↓
Figures      one entry for each figure
   ├─ frame      the axes: limits, scales, labels
   └─ layers     what to draw: the data, the method, the coordinates, the style
   ↓
output       where the figures go
```

Each layer answers three questions:

1. Which data? The `source` of the layer names a `DataSet` entry.
2. What to draw? The `method`, for example `scatter`, `contourf` or `hist`.
3. Which values on which axis? The `coordinates`, for example `x: {expr: x}`. Each coordinate is an expression over the columns.

See [The Plot Scene](yaml-schema.md) for all blocks.

## Jarvis plot and jplot

**The problem.** A plotting tool that you install separately can have a different version from the scan tool. Two commands to learn are also more work.

**The result you want.** You draw from the same `Jarvis` command that ran the scan.

**What Jarvis-PLOT does.** Jarvis-PLOT installs with Jarvis-HEP. It gives the command `jplot`. `Jarvis plot` sends all its arguments to `jplot`. Thus these two commands do the same work:

```bash
Jarvis plot scenes/money_plot.yaml
jplot scenes/money_plot.yaml
```

- Exit code `0`: the figures are drawn.
- Exit code `1`: a figure failed.
- Exit code `2`: a usage error, or Jarvis-PLOT is not installed.

The `jplot` commands are in groups:

| Group | Commands | What they do |
| --- | --- | --- |
| Discover | `data`, `cap`, `man`, `explain`, `fonts` | Examine a data file, list the legal names, read the manual, explain a `JP-*` code |
| Draft and edit | `template`, `suggest`, `config` | Get a template, make a scene from data, edit a scene by address |
| Judge | `dryrun`, `doctor` | Examine a scene without drawing it |
| Render | `jplot <file>`, `jplot report`, `jplot flowchart` | Draw figures, build A4 reports or draw workflow diagrams |
| Maintain | `cache` | List or clean the plot caches |

See [jplot Commands](cli.md) for each command.

!!! warning "CAUTION"
    `Jarvis plot` takes a scene, not a task card. If you give it a task card, it draws nothing and stops with exit code 2:

    ```text
    Jarvis plot needs a plotting YAML with a DataSet block; this file is a scan task card. First run: Jarvis gen-plot-yaml ck.yaml. Then pass the generated plotting YAML to Jarvis plot.
    ```

## The figures of each run

**The problem.** After a long scan, you want to see the result at once, before you write a scene.

**The result you want.** Each run gives a first figure with no work from you.

**What Jarvis-HEP does.** At the end of a run, Jarvis-HEP writes one scene and draws it:

```text
images/<scan>/
├── plot.yaml        # the scene
├── samples.png      # the first two variables, coloured by LogL
├── scatter_x__z.png # one figure for each other pair of variables
├── flowchart.json   # the workflow, when the card has calculators
└── flowchart.png
```

- The figure `samples` is a scatter of the points over the first two variables, coloured by `LogL`. A card with three or more variables gives one more figure for each other pair, for example `scatter_x__z`.
- The scene reads `DATABASE/samples.csv` and each closed CSV shard as one data set.
- For `AdaptiveBridson`, the figure of the two variables also draws the contour from `levelset.json`.
- For `Dynesty` and `MultiNest`, the scene also has the figure `runplot`, from `dynesty_result.csv` or `multinest_result.csv`. See [Figure Types](figure-types.md#diagnostics-of-a-nested-sampling-run).
- A failed figure does not stop the run. The log `core.log` then gives the line `plot YAML ready (render with: Jarvis plot <path>)`.

!!! warning "CAUTION"
    If the log names a missing font, run `jplot fonts check`. Install the missing faces, then run `Jarvis plot images/<scan>/plot.yaml`. See [Style Cards and Fonts](style.md#fonts).

To write the scene again from the current data, also for a stopped or a running scan:

```bash
Jarvis gen-plot-yaml scan.yaml
```

It writes `images/<scan>/plot.yaml` and does not draw. Then run `Jarvis plot images/<scan>/plot.yaml`.

## A scene from your data

**The problem.** A new scene from an empty file takes time, and a wrong key gives an error only when you draw.

**The result you want.** You start from a scene that draws, and you examine it before you draw.

**What Jarvis-PLOT does.** `suggest` reads a data file and writes a scene. `doctor` examines the scene without drawing it.

```bash
Jarvis plot suggest --data outputs/scan-01/DATABASE/samples.csv --kind scatter_2d --write scenes/xy.yaml
Jarvis plot doctor scenes/xy.yaml
Jarvis plot scenes/xy.yaml
```

The output of `doctor`:

```text
scenes/xy.yaml: doctor  status=ok  coverage=full  renderable=True
  validate: 0 error(s), 0 warning(s)
  dryrun:   0 error(s), 0 warning(s)
  OK
```

`--kind` selects the figure:

| `--kind` | Draws | Column options |
| --- | --- | --- |
| `posterior_2d` | A posterior density with highest-density contours. The default | `--x`, `--y`, `--weight` |
| `profile_2d` | A profile likelihood with confidence-level contours | `--x`, `--y`, `--z` |
| `scatter_2d` | The points, coloured by a third column | `--x`, `--y`, `--c` |
| `correlation_matrix` | The correlations between the columns | none |

- Without column options, `suggest` uses the first two parameter columns for `x` and `y`, and `LogL` for the colour, the profile or the weight.
- The axis limits and the linear or log scales come from the spread of the data. `suggest` prints the reason for each choice.
- Without `--write`, `suggest` writes no file.

!!! warning "CAUTION"
    `suggest` writes the data path from the root of the file system. When you move the project, the scene does not find the data. Change the path to a relative path. A relative path in a scene starts from the folder of the scene file, not from the current directory.

The scene that `suggest` wrote, with a relative data path:

```yaml
version: '0.3'
DataSet:
  - {name: samples, type: csv, path: ../outputs/scan-01/DATABASE/samples.csv}
Figures:
  - name: scatter_2d
    style: [a4paper_2x1, rectcmap]
    frame:
      ax:
        xscale: linear
        yscale: linear
        xlim: [0.0, 5.0]
        ylim: [0.0, 5.0]
    layers:
      - name: pts
        data:
          - {source: samples}
        axes: ax
        method: scatter
        coordinates:
          x: {expr: x}
          y: {expr: y}
          c: {expr: LogL}
        style: {s: 6, marker: .}
        colorbar: axc
output: {dir: ./plots}
```

The figure goes to `scenes/plots/scatter_2d.png`. There is one PNG for each figure, with the name of the figure.

!!! tip "TIP"
    Keep your scenes in `scenes/` in the project. Copy `images/<scan>/plot.yaml` to `scenes/` before you edit it. The next run and `gen-plot-yaml` write `images/<scan>/plot.yaml` again.

## Next steps

- [Plot Quick Start](quickstart.md): write and draw a first scene.
- [The Plot Scene](yaml-schema.md): all blocks of a scene.
- [Plot Methods](methods.md): the methods that a layer can use.
- [Figure Gallery](gallery.md): examples with their scenes.
