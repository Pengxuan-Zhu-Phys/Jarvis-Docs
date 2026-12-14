---
page_type: tutorial
applies_to: Jarvis-PLOT 2.1.17
sources:
  - tex: 41-jarvisplot
  - tex: 51-plot-recipes
  - cmd: jplot template -h
  - cmd: jplot doctor -h
  - cmd: Jarvis gen-plot-yaml -h
---

# Plot Quick Start

On this page, you write a scene for a scatter plot, examine it, and draw it. Then you change it to a posterior density. It takes ten minutes.

## Before you start

- Jarvis-HEP is installed. Jarvis-PLOT installs with it. `jplot -v` prints `Jarvis-PLOT 2.1.17`.
- The font Fira Code is installed. The figures on this page use it for the badge. `jplot fonts resolve "Fira Code"` prints its path. To install it, see [Style Cards and Fonts](style.md#fonts).
- You have a CSV file with a header line. This page uses `data/points.csv` with the columns `x`, `y` and `LogL`. The `DATABASE/samples.csv` of a scan is also correct.

To make a test file:

```bash
mkdir -p data
python3 -c "
import numpy as np, pandas as pd
r = np.random.default_rng(1)
x, y = r.uniform(0, 5, 500), r.uniform(0, 5, 500)
pd.DataFrame({'x': x, 'y': y, 'LogL': -((x-2.5)**2 + (y-2.5)**2)}).to_csv('data/points.csv', index=False)
"
```

## Write the scene

Save this file as `demo.yaml`, in the folder that holds `data/`:

```yaml
version: "0.3"

DataSet:
  - name: pts
    path: data/points.csv
    type: csv

Figures:
  - name: demo_scatter
    style: [a4paper_2x1, rectcmap]
    frame:
      ax:
        labels: {x: "$x$", y: "$y$"}
        xlim: [0, 5]
        ylim: [0, 5]
      axc:
        label: {ylabel: "$\\log L$"}
    layers:
      - name: points
        data:
          - source: pts
        axes: ax
        method: scatter
        coordinates:
          x: {expr: x}
          y: {expr: y}
          c: {expr: LogL}
        style: {s: 4, marker: .}
        colorbar: axc

output:
  dir: ./plots
  formats: [png, pdf]
```

- `DataSet` gives the file the name `pts`. The layer reads it with `source: pts`.
- `style: [a4paper_2x1, rectcmap]` selects the style cards: the page size, and one rectangular axis with a colour bar. The axis is `ax`, and the colour bar is `axc`.
- `coordinates` gives an expression for each axis. `c` is the colour. `colorbar: axc` draws its scale.
- `style` under the layer goes to the Matplotlib method, here `scatter(s=4, marker='.')`.
- A relative path starts from the folder of the scene file.

## Examine and draw

1. Examine the scene. `doctor` reads the data and does the steps of each layer, but it does not draw:

    ```bash
    jplot doctor demo.yaml
    ```

    ```text
    demo.yaml: doctor  status=ok  coverage=full  renderable=True
      validate: 0 error(s), 0 warning(s)
      dryrun:   0 error(s), 0 warning(s)
      OK
    ```

2. Draw the figure:

    ```bash
    jplot demo.yaml
    ```

3. Open `plots/demo_scatter.png`. There is one file for each figure and each format: `demo_scatter.png` and `demo_scatter.pdf`.

!!! note "NOTE"
    Jarvis-PLOT keeps the loaded data in `.cache/` next to the scene. The next draw is faster. See [Transforms](transforms.md#the-cache).

## Change it to a posterior density

A figure type makes a full figure from a few keys. `jplot template list` lists the types. `jplot template show posterior_2d` prints a template.

Add this figure to `Figures` in `demo.yaml`:

```yaml
  - name: posterior
    type: posterior_2d
    style: [a4paper_2x1, rectcmap]
    data: pts
    x: {expr: x}
    y: {expr: y}
    weight: {expr: exp(LogL)}
    frame:
      ax: {xlim: [0, 5], ylim: [0, 5]}
```

Run `jplot demo.yaml` again. `plots/posterior.png` shows the density, with the 1σ and 2σ contours.

- `weight` is the weight of each point. For a scan with a likelihood, use `exp(LogL)`.
- With a few hundred points, the density has much noise. Use the output of a full scan.
- For this type, `doctor` gives `status=partial_renderable`. The density is too slow for a check without drawing, so `doctor` does not compute it.

See [Figure Types](figure-types.md) for each type.

## Draw the output of a scan

Each run writes a scene to `images/<scan>/plot.yaml` and draws it. To write it again for a stopped or a running scan:

```bash
Jarvis gen-plot-yaml bin/scan.yaml
Jarvis plot images/<scan>/plot.yaml
```

Copy the scene to your own folder before you edit it. The next run writes `images/<scan>/plot.yaml` again.

## Next steps

- [The Plot Scene](yaml-schema.md): all blocks of a scene.
- [Figures and Layers](figures-layers.md): more layers on one axis.
- [Plot Methods](methods.md): the methods that a layer can use.
- [jplot Commands](cli.md): `doctor`, `dryrun`, `suggest` and the other commands.
