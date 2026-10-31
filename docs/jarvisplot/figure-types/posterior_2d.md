---
page_type: reference
applies_to: Jarvis-PLOT 2.1.13
sources:
  - tex: 48-plot-figure-types
  - cmd: jplot template -h
---

# posterior_2d

The type `posterior_2d` shows where the posterior mass of a weighted scan is. It draws the posterior density as a colour map, with the contours of the highest posterior density (HPD) on top.

An analogy: the density is a landscape. Fill the valleys with water. Raise the water until the dry land holds 68% of the total mass. The border of the dry land is the 68% HPD contour. The 95% contour is the border for a lower water level.

## Keys

| Slot | Required | Meaning |
| --- | --- | --- |
| `data` | yes | The name of a `DataSet` entry |
| `x`, `y` | yes | A column name, or a block with `expr`, `lim`, `scale` and `label` |
| `weight` | yes | The weight of each sample, for example `{expr: "exp(LogL)"}` |
| `style` | yes | The style cards, for example `[a4paper_2x1, rectcmap]` |
| `density` | no | The settings of the transform `posterior_density`: `method` (`voronoi`, `adaptive`, `kde` or `grid`), `bins`, `grid` and the others. See [Transforms](../transforms.md#posterior_density) |
| `hpd` | no | The contours. `false` removes them. A block changes `masses`, `labels`, `colors`, `linestyles` or `linewidths` |
| `colorbar` | no | Settings that Jarvis-PLOT merges into the colour bar `axc` |
| `extra_layers` | no | Ordinary layers on top. A layer without `data` uses the data of the figure |
| `frame` | no | The frame of the figure. A key here replaces the key that the type writes |

The default contours:

| Key | Default |
| --- | --- |
| `masses` | `[0.6827, 0.9545]` |
| `labels` | `["$1\\sigma$", "$2\\sigma$"]` |
| `colors` | `[black, white]` |
| `linewidths` | `[0.2, 0.2]` |

## Example

```yaml
Figures:
  - name: eggbox_posterior
    type: posterior_2d
    style: [a4paper_2x1, rectcmap]
    data: samples
    x: {expr: x, lim: [0, 5]}
    y: {expr: y, lim: [0, 5]}
    weight: {expr: "exp(LogL)"}
    frame:
      ax:
        labels: {x: $x$, y: $y$}
```

!!! warning "CAUTION"
    If you change `masses`, change `labels` too. The labels do not follow the masses. With `masses: [0.5, 0.9]` and the default labels, the 50% and 90% contours have the text 1σ and 2σ.

## What the type writes

`jplot config expand <scene> --figure eggbox_posterior` shows the layers. The type writes two layers:

- `_density` makes the density with `posterior_density` and draws it with `pcolormesh`. It publishes the density table with `share_data`.
- `_hpd` reads the density table and draws the contours with `contour` and `contour_mode: posterior_hpd`.

```yaml
layers:
  - name: _density
    data:
      - source: samples
        transform:
          - posterior_density:
              method: voronoi
              x: {expr: x, lim: [0, 5]}
              y: {expr: y, lim: [0, 5]}
              weight: {expr: "exp(LogL)"}
    share_data: _eggbox_posterior_posterior_density
    axes: ax
    method: pcolormesh
    coordinates: {x: {expr: x}, y: {expr: y}, z: {expr: density}}
    colorbar: axc
  - name: _hpd
    data: [{source: _eggbox_posterior_posterior_density}]
    axes: ax
    method: contour
    coordinates: {x: {expr: x}, y: {expr: y}, z: {expr: density}}
    style:
      contour_mode: posterior_hpd
      masses: [0.6827, 0.9545]
      labels: ["$1\\sigma$", "$2\\sigma$"]
```

The type also sets the axis limits from `lim`, the colour bar label `density` and the colour map.

## Failure modes

| Symptom | Cause | Remedy |
| --- | --- | --- |
| A required slot is missing | No `weight` | Add `weight`. For a map of an objective, use [profile_2d](profile_2d.md) |
| The contour labels do not agree with the masses | `masses` changed, `labels` did not | Change both |
| A white area at the edge of the map | Grid points outside the support of the samples | This is correct. See [Functions and Interpolators](../functions-interpolators.md) |
| All mass is in one cell | The best points carry almost all the weight, for example `exp(LogL)` when `LogL` spans hundreds of units | Check the range with `jplot data eval 'exp(LogL)' --data <file>` |
