---
page_type: reference
applies_to: Jarvis-PLOT 2.1.13
sources:
  - tex: 45-plot-scene
  - tex: 46-plot-layers
  - cmd: jplot man jpcontourf
---

# Functions and Interpolators

Jarvis-PLOT interpolates in two places. The root block `Functions` makes a function of one variable from a table, for example a limit curve. The block `style.interp` of a field method makes a smooth map from the scattered points of a scan.

## Keys

The keys of one entry in `Functions`:

| Key | Required | Meaning |
| --- | --- | --- |
| `name` | yes | The name that expressions call |
| `source.type` | yes | Only `csv` |
| `source.path` | yes | The table. A relative path starts from the workdir |
| `source.x`, `source.y` | yes | The input column and the output column |
| `source.sort_by`, `source.drop_duplicates` | no | Sort the table, and remove duplicate rows, before Jarvis-PLOT makes the function |
| `method` | yes | Only `interp1d` |
| `options.kind` | no | Only `linear` |
| `options.bounds` | no | The value outside the table. The default is `clamp` |
| `options.fill_value`, `options.assume_sorted` | no | The value for `nan` cells, and no sort of the table |

## A function from a table

This scene keeps the points below a line. The line is a table of three corners in `cut.csv`:

```text
x,y
0,1
2.5,4
5,1
```

```yaml
Functions:
  - name: f_cut
    source: {type: csv, path: ./cut.csv, x: x, y: y}
    method: interp1d
    options: {kind: linear, bounds: clamp}
Figures:
  - name: cutfig
    style: [a4paper_2x1, rect]
    frame: {ax: {xlim: [0, 5], ylim: [0, 5]}}
    layers:
      - name: below
        data:
          - source: pts
            transform: [{filter: "y < f_cut(x)"}]
        axes: ax
        method: scatter
        coordinates: {x: {expr: x}, y: {expr: y}}
```

Jarvis-PLOT reads the file at the first call. Each `expr`, `filter` and `add_column` can call the function.

!!! note "NOTE"
    In Jarvis-PLOT 2.1.13, `jplot doctor` does not load `Functions`. For the scene above, it gives `JP-VIZ-003 transform 'filter' emptied the table` and the status `failed`. The draw is correct: in a test, 236 of 500 points were below the line.

## A map from scattered points

A scan gives points at positions that you did not select. The map functions of Matplotlib need values on a regular grid. Five methods read `style.interp`: `jpfield`, `jpcontour`, `jpcontourf`, `contour` and `contourf`. When the block exists, Jarvis-PLOT interpolates the points on a fine grid before it draws. Other methods ignore the block.

An analogy: the scan points are the weather stations, called the *cores*. The pixels of the map are the *query grid*. A pixel takes its value from the stations around it.

```yaml
- name: field
  data: [{source: samples}]
  axes: ax
  method: jpcontourf
  coordinates: {x: {expr: x}, y: {expr: y}, z: {expr: LogL}}
  style:
    levels: [-102, -80, -60, -40, -30, -20, -10, -5, -2, 0]
    cmap: viridis
    interp:
      method: natural_neighbor
      bin: 200
  colorbar: axc
```

The keys of `style.interp`:

| Key | Default | Meaning |
| --- | --- | --- |
| `method` | `natural_neighbor` | The only method |
| `bin` | `500` | The number of grid cells in each direction. `nx` and `ny` set the two directions separately. It sets the smoothness. It does not fill a hole |
| `xlim`, `ylim` | the axis limits | The range of the query grid |
| `nan_policy` | `ignore` | What to do with a core that has no value: `ignore`, `strict` or `fill` |
| `backend_options` | `boundary: clamp` | `boundary` (`clamp`, `nearest`, `nan`), `max_fill_spacing`, `max_fill_distance`, `max_boundary_spacing`, `max_boundary_distance`, `fill_value` |
| `diagnostics` | `false` | `true` counts the geometry. Add `--debug` to the command to print the counts |

!!! warning "CAUTION"
    These methods do not set the range of the axes. Set `xlim` and `ylim` in the `frame`. If you do not, the range is 0 to 1, and the data can be outside the figure.

!!! warning "CAUTION"
    `jpcontourf` fills only the regions that `levels` covers. If `LogL` goes from -102 to 0 and the levels start at -30, the regions below -30 stay white. Read the range with `jplot data describe` before you write the levels.

The transform `make_interp_2d` takes the same keys, but its defaults are `nan_policy: strict` and `boundary: nan`. A density table needs these strict defaults. See [Transforms](transforms.md).

### Find the cause of a white area

| Cause | What you see | Setting |
| --- | --- | --- |
| A core has no value | A white patch in the map | `nan_policy`: `ignore` closes the gap from the cores around it. `strict` makes the cells around each empty core white. `fill` writes `fill_value` |
| The scan did not go there | A large white region | `max_fill_spacing`: a query point more than *n* core spacings from a real core stays white |
| The point is outside the hull of the cores | A white frame, or a cut corner | `boundary`: `clamp` extends the surface. `nearest` copies the nearest core. `nan` draws only the hull |

!!! danger "WARNING"
    With the default settings, Jarvis-PLOT closes a region with no points from the cores around it. The map looks complete, but it shows values where the scan has no point. To keep such a region white, add `backend_options: {max_fill_spacing: 3}`.

!!! tip "TIP"
    For a map with a white area, run `jplot` with `--debug`. The log tells how many cores Jarvis-PLOT removed, how many query points it masked and how many it extended past the hull.

## Failure modes

| Symptom | Cause | Remedy |
| --- | --- | --- |
| The data is outside the figure, or in a corner | A field method with no axis limits | Set `xlim` and `ylim` in `frame` |
| Large white regions in a `jpcontourf` map | `levels` does not cover the range of `z` | Start the levels at the minimum of `z` |
| A white frame around the map | `boundary: nan` | Use `clamp` or `nearest` |
| The map shows values where the scan has no point | The default fill | Set `max_fill_spacing` |
| `name 'f_cut' is not defined` | The function is not in `Functions`, or its name is different | Correct the name |
