---
page_type: reference
applies_to: Jarvis-PLOT 2.1.17
sources:
  - tex: 45-plot-scene
  - cmd: jplot man yaml-root --json
  - cmd: jplot -h
---

# The Plot Scene

A scene is one YAML file. It names the data, describes the figures, and tells where the files go. The path is always the same: tables go into figures, and figures go into files.

```text
DataSet  →  Figures  →  (type or layers)  →  output
```

## Keys

The root block is closed. Each other key stops the check with `JP-SCH-001`.

| Key | Required | Meaning |
| --- | --- | --- |
| `version` | no | The version of the scene format. The examples use `"0.3"` |
| `project` | no | `name`, and `workdir`: the folder where relative paths start |
| `DataSet` | yes | The list of tables. See [DataSet](dataset.md) |
| `Figures` | yes | The list of figures. See [Figures and Layers](figures-layers.md) |
| `Functions` | no | Functions that expressions can call. See [Functions and Interpolators](functions-interpolators.md) |
| `output` | no | The folder, the formats and the resolution of the files |

A small complete scene:

```yaml
version: "0.3"
DataSet:
  - name: samples
    path: ../outputs/eggbox/DATABASE/samples.csv
    type: csv
Figures:
  - name: eggbox_scatter
    style: [a4paper_2x1, rectcmap]
    frame:
      ax:
        xlim: [0, 5]
        ylim: [0, 5]
        labels: {x: $x$, y: $y$}
      axc:
        label: {ylabel: $\log L$}
    layers:
      - name: points
        data: [{source: samples}]
        axes: ax
        method: scatter
        coordinates:
          x: {expr: x}
          y: {expr: y}
          c: {expr: LogL}
        style: {s: 3, marker: .}
        colorbar: axc
output: {dir: ./plots, dpi: 200}
```

A figure has one of two forms:

- `type`: a figure type, for example `posterior_2d`. It makes the layers for you. See [Figure Types](figure-types.md).
- `layers`: you write each layer.

`jplot config expand <scene> --figure <name> --write` changes a `type` figure into the `layers` form.

## project

```yaml
project:
  name: Demo
  workdir: ..
```

The workdir is the start of each relative path: `DataSet.path`, `Functions` sources and `output.dir`. Jarvis-PLOT also makes the folder `.cache/` in the workdir.

- Without `project.workdir`, the workdir is the folder of the scene file.
- The current directory of the shell has no effect. `jplot scenes/s.yaml` from a different folder gives the same result.

!!! warning "CAUTION"
    In Jarvis-PLOT 2.1.17, `jplot doctor` and `jplot dryrun` ignore `project.workdir` for the path of a data set. They start from the folder of the scene. If the workdir is a different folder, they give `JP-DAT-004`, and the figure draws correctly.

## output

All keys are optional.

| Key | Default | Meaning |
| --- | --- | --- |
| `dir` | `plots/` in the workdir | The folder for the figures |
| `formats` | `png` | One format or a list: `png`, `pdf`, `svg` |
| `dpi` | `600` | The resolution in dots per inch |
| `metadata` | none | A mapping that goes into the metadata of the file |
| `interaction` | `false` | `true` also writes `<name>.interaction.json` for a pie or a web card. See [Web cards](style.md#web-cards) |

Each figure gives one file for each format. The name of the file is the name of the figure, for example `plots/eggbox_scatter.png`.

## Options that change the output

These options of `jplot <scene>` change the output, not the scene:

- `--print`: the figure is final. Jarvis-PLOT removes the logo. When all figures are saved, it deletes the cache entries of this run. If a figure fails, the cache stays.
- `--report`: write a render report next to the scene, for example `scatter.render-report.json`. It gives the points of each layer, the part of finite values, the range of the data and each warning. Delete it when the figure is final.
- `--debug` or `-d`: more messages in the log. Only for a pie, it also draws the layout guides. See [Style Cards and Fonts](style.md#the-design-overlay).

`--out` does not change the folder of the figures. It applies only to `--parse-data` and `flowchart`.

!!! tip "TIP"
    Write the scene one layer at a time. After each change, run `jplot doctor` on the scene, then draw it. A small step that fails is easy to correct.

## Failure modes

| Symptom | Cause | Remedy |
| --- | --- | --- |
| `JP-SCH-001` `unknown key 'Plots'` | A root key that is not in the table above | Remove the key, or correct its spelling |
| `JP-DAT-004` | A data path that does not exist | Correct the path. A relative path starts from the workdir, not from the shell. With `project.workdir`, draw the figure to confirm |
| The figure is not in the current directory | `output.dir` starts from the workdir | Look in `plots/` next to the scene, or set `output.dir` |
| `Jarvis plot` stops with exit code 2 and names `gen-plot-yaml` | The file is a task card, not a scene | Run `Jarvis gen-plot-yaml <card>` and draw the scene that it writes |
