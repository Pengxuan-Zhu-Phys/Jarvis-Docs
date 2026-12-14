---
page_type: reference
applies_to: Jarvis-PLOT 2.1.17
sources:
  - tex: 48-plot-figure-types
  - cmd: jplot template -h
---

# profile_2d

The type `profile_2d` shows where an objective, for example `LogL`, is high, with the other parameters free. It makes a profile with the transform `profile`, interpolates it on a grid, and draws it as a colour map.

`posterior_2d` needs a `weight`. `profile_2d` needs an objective `z`. This is the difference between the two map types.

## Keys

| Slot | Required | Default | Meaning |
| --- | --- | --- | --- |
| `data` | yes | | The name of a `DataSet` entry |
| `x`, `y` | yes | | A column name, or a block with `expr`, `lim`, `scale` and `label` |
| `z` | yes | | The objective |
| `style` | yes | | The style cards, for example `[a4paper_2x1, rectcmap]` |
| `method` | no | `bridson` | `bridson` or `grid`, the methods of the transform `profile`. `cell` and `voronoi` are `bridson` without interpolation. `mesh`, `heatmap` and `pcolormesh` are `grid` |
| `interp` | no | on | `false` stops the interpolation. A block changes one setting, for example `{grid: 300}` |
| `bins`, `objective`, `grid_points`, `fill_empty`, `empty_value` | no | | The keys of the transform `profile`. The transform calls `bins` `bin`. See [Transforms](../transforms.md#profile) |
| `credible_region` | no | no contours | Contours at the confidence levels of the profile. Also `contour` |
| `colorbar`, `extra_layers`, `frame` | no | | As for [posterior_2d](posterior_2d.md) |

The values of `credible_region`:

| Value | Contours |
| --- | --- |
| `{sigma: [1, 2], ndof: 2}` | 1σ and 2σ for two degrees of freedom |
| `{levels: [...]}` | At the values that you write |
| `true` | The same as `sigma: [1, 2]` |

## Example

```yaml
Figures:
  - name: eggbox_profile
    type: profile_2d
    style: [a4paper_2x1, rectcmap]
    data: samples
    x: {expr: x, lim: [0, 5]}
    y: {expr: y, lim: [0, 5]}
    z: {expr: LogL}
    credible_region: {sigma: [1, 2], ndof: 2}
```

!!! note "NOTE"
    In Jarvis-PLOT 2.1.17, `jplot doctor` gives `JP-VIZ-001` for the layer `_credible_region`, and the status `failed`. The check does not calculate the profile. The figure draws correctly.

## What the type writes

`jplot config expand <scene> --figure eggbox_profile` shows three layers:

1. `_profile_bridson` runs `profile` (`method: bridson`, `bin: 100`, `objective: max`). It draws nothing and publishes the profile points with `share_data`.
2. `_profile_interp` puts the profile points on a 500 × 500 grid with `make_interp_2d`, and draws the grid with `pcolormesh`. It uses `nan_policy: ignore` and `boundary: clamp`, so the map has no white frame and no white patch.
3. `_credible_region` draws the contours with `contour` and `contour_mode: profile_likelihood`. This layer is there only with `credible_region`.

## Empty cells

With `method: grid` and `interp: false`, Jarvis-PLOT draws each cell as it is. A cell with no sample stays white. With `method: grid` only, Jarvis-PLOT interpolates over the empty cells.

!!! warning "CAUTION"
    `bins` sets the number of cells of the profile. More cells do not fill a hole. More cells give more empty cells. For a few thousand points, start with the default 100 and decrease it if the map has holes.

!!! danger "WARNING"
    The interpolation fills a region where the scan has no point. The map looks complete, but it shows values that no sample gave. To see the real coverage, draw the map one time with `method: grid` and `interp: false`.

## Failure modes

| Symptom | Cause | Remedy |
| --- | --- | --- |
| A required slot is missing | No `z` | Add `z`. For a weighted scan, use [posterior_2d](posterior_2d.md) |
| Many white cells | `method: grid`, `interp: false` and too many `bins` | Decrease `bins`, or turn the interpolation on |
| `JP-VIZ-001` for `_credible_region` | `doctor` does not calculate the profile | Draw the figure, and look at it |
| No contours | No `credible_region` | Add `credible_region: true` |
| The colour range does not change | `vmin` or `vmax` in the style of a layer | Write the range in `frame.axc.color` |
