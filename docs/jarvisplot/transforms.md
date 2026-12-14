---
page_type: reference
applies_to: Jarvis-PLOT 2.1.17
sources:
  - tex: 47-plot-transforms
  - tex: 50-plot-tools
  - cmd: jplot cap transforms
  - cmd: jplot cache -h
---

# Transforms

A transform is one step that changes a table before a layer draws it. A list of steps is an assembly line. Each step takes the table from the step before it and gives a table to the next step. With steps, you cut rows, add columns, make histograms, profiles and densities, and do not change the data file.

## Keys

A `transform` list can be in two places:

| Place | When the steps run | Who sees the result |
| --- | --- | --- |
| `DataSet[].transform` | One time, when Jarvis-PLOT loads the table | Each layer that reads the table |
| `layers[].data[].transform` | For this data block only | This layer only |

A step has the name of the step as its key. The value has one of three forms:

- A scalar: `filter: "LogL > -5"`.
- An object, a block of keys: `add_column: {name: r, expr: "x + y"}`.
- A mapping with `coordinates`: `PDF1D` and `CDF1D`.

The 19 steps:

| Group | Step | What it does |
| --- | --- | --- |
| Rows and columns | `filter` | Keeps the rows for which an expression is true |
| | `add_column` | Adds one column from an expression |
| | `sortby` | Sorts the rows, ascending |
| | `keep_columns`, `drop_columns` | Keeps, or removes, named columns |
| Share and inspect | `to_df`, `duplicate`, `to_ds` | Publishes, copies or stores a table |
| | `to_csv`, `to_parquet` | Writes the table at this point to a file |
| One parameter | `bin_stat` | One row for each bin of one column |
| | `CDF1D`, `PDF1D` | A smooth cumulative distribution, and its density |
| Two parameters | `profile` | The best value of an objective in each cell of a plane |
| | `posterior_density`, `make_density_core`, `make_interp_2d` | The posterior density on a regular grid |
| Statistics | `correlation` | The correlation of pairs of columns |
| | `significance` | A figure of merit in each bin of a signal and a background |

Get the keys, the defaults and the output columns of each step from Jarvis-PLOT:

```bash
jplot cap transforms --json
```

Three rules apply to each step:

- The steps run in the order of the list. A column that a step makes is available to the steps after it.
- `jplot dryrun` and `jplot doctor` skip the expensive steps: `profile`, the density steps, `CDF1D` and `PDF1D`. A `doctor` status of `partial_renderable` is then normal. Draw the figure to test these steps.
- Jarvis-PLOT loads a `DataSet` entry only when a figure uses it. The steps of an entry that no figure uses do not run.

## Rows and columns

| Step | Value |
| --- | --- |
| `filter` | An expression. Jarvis-PLOT removes the rows for which it is false. The literal `true` keeps all rows. `false` or `0` empties the table |
| `add_column` | `{name, expr}`. The optional key `fillna` gives the value that replaces `nan` |
| `sortby` | One column or one expression. Jarvis-PLOT sorts from the smallest value to the largest |
| `keep_columns` | A column or a list. Jarvis-PLOT removes all other columns |
| `drop_columns` | A column or a list. Jarvis-PLOT removes these columns |

```yaml
DataSet:
  - name: good
    path: ../outputs/eggbox/DATABASE/samples.csv
    type: csv
    transform:
      - filter: "LogL > -5"
      - add_column:
          name: r
          expr: "sqrt((x - 2.5)**2 + (y - 2.5)**2)"
      - sortby: LogL
      - keep_columns: [x, y, LogL, r]
```

The expressions follow the rules in [Coordinates and Expressions](coordinates-expressions.md).

!!! warning "CAUTION"
    In Jarvis-PLOT 2.1.17, `sortby` with a list of keys does not sort. The log gives the warning `sort_by failed`, and the table stays in its order. Give one key.

!!! tip "TIP"
    Put `filter` first. The steps after it then work on fewer rows. Jarvis-PLOT already reads only the columns that the figures use. Thus `keep_columns` is necessary only for a column that a step makes and that you do not need later.

## Look inside the pipeline

When a figure is empty or wrong, find the step where the table goes wrong. A dump step is a stethoscope: it does not change the table.

`to_csv` and `to_parquet` write the table at their position in the list. Each takes a path, or `{path: ...}`. A relative path starts from the workdir. Jarvis-PLOT makes the folders.

```yaml
transform:
  - posterior_density: {x: x, y: y, weight: "exp(LogL)"}
  - to_csv: ./debug/post.csv
```

Read the file with `jplot data describe debug/post.csv` or `jplot data head debug/post.csv -n 3`.

- `to_csv` works in a `DataSet` entry and in a data block. `to_parquet` works in a `DataSet` entry.
- The file can have private columns, for example `__jp_row_idx__` or `__grid_nx__`. Jarvis-PLOT uses them for the order of the rows and the shape of a grid. You do not need them.
- Remove the dump steps when the figure is final.

## Share a table in a layer

| Step | Value | What it does |
| --- | --- | --- |
| `to_df` | A name, or `{name, keep}` | Publishes the table of this block under the name. A later data block of the same layer uses the name as its `source`. It must be the last step of its block |
| `duplicate` | `true` | Makes a private copy. Use it as the first step of a block that edits a published table |
| `to_ds` | `true` | Stores the finished table in a `DataSet` entry of the type `pd.DataFrame`. It also releases the tables that `to_df` made in this layer |

- A block that ends with `to_df` draws nothing. It gives its table to the name, not to the layer. Set `keep: true` to give the table to both.
- The name of `to_df` is visible only in the layer that makes it. To share a table between layers, use `share_data` on the layer. See [Figures and Layers](figures-layers.md).

The section [Significance](#significance) has a complete example.

## One parameter

### bin_stat

`bin_stat` makes a histogram as a table: one row for each bin of one column.

| Key | Required | Default | Meaning |
| --- | --- | --- | --- |
| `x` | yes | | The column or the expression to bin |
| `bins` | yes | | The number of bins, or a list of increasing edges |
| `range` | when `bins` is a number | | `[lo, hi]` |
| `weights` | no | each row counts 1 | A column or an expression |
| `out` | no | `density` | The name of the binned column |
| `normalise` | no | `sum` | `sum` (the bins add to 1), `integral` (the area is 1) or `none` (the raw sums) |
| `scale_to` | no | | `{name, value}`: adds the column `name` = `value` × `out` |

The output columns are `bin_index`, `x_lo`, `x_hi`, `x_center` and the `out` column. The method `stairs` draws the table:

```yaml
- name: hist
  data:
    - source: samples
      transform:
        - bin_stat: {x: x, bins: 10, range: [0, 5]}
  axes: ax
  method: stairs
  coordinates: {x_lo: {expr: x_lo}, x_hi: {expr: x_hi}, y: {expr: density}}
```

### CDF1D and PDF1D

`CDF1D` gives a smooth cumulative distribution of one column. `PDF1D` gives the same curve and its derivative, the density. Both select anchor points on the weighted empirical distribution, and join them with a smooth monotone curve.

| Key | Required | Default | Meaning |
| --- | --- | --- | --- |
| `coordinates.x` | yes | | `expr`, `lim`, `grid` (the number of output points, 600), `scale`, `name` |
| `coordinates.weight` | no | each row counts 1 | The weight of each sample, for example `{expr: "exp(LogL)"}` |
| `repeat` | no | | The number of repeats. The repeats give `cdf_std` and `pdf_std` |
| `anchors` | no | | `method` (`adaptive` or `all`), `tolerance` (0.005), `min_mass` (0.01), `max_points` (256) |
| `interpolation` | no | | `monotone_c2` or `pchip` |

```yaml
- name: pdf_x
  data:
    - source: samples
      transform:
        - PDF1D:
            coordinates:
              x: {expr: x, lim: [0, 5], grid: 200}
              weight: {expr: "exp(LogL)"}
  axes: ax
  method: plot
  coordinates: {x: {expr: x}, y: {expr: pdf}}
```

The output columns are `x`, `cdf`, `cdf_std` and `n_repeats`. `PDF1D` adds `pdf` and `pdf_std`. The output has one row for each grid point.

- With few samples, the log can give `CDF error ... exceeds tolerance`. The curve is then less precise than `tolerance`. Add samples, or change `anchors`.
- Read the range of `pdf` before you set `ylim`. Dump the table with `to_csv`, then run `jplot data describe` on the file.

## Two parameters

### profile

`profile` gives the best value of an objective, for example `LogL`, in each region of the plane of two parameters.

| Key | Required | Default | Meaning |
| --- | --- | --- | --- |
| `coordinates` | yes | | `x`, `y` and `z`. Each takes `expr`, `lim`, `scale`, `name`. `z` is the objective |
| `method` | no | `bridson` | `bridson` or `grid` |
| `bin` | no | `100` | The number of cells in each direction |
| `objective` | no | `max` | `max`, `min`, `mean` or `sum` |
| `grid_points` | no | `rect` | `rect` or `hex` |
| `fill_empty`, `empty_value` | no | `false` | Method `grid`: give an empty cell a value in place of `nan`. The default value is the smallest `z` minus 0.1 |
| `pregrid`, `pregrid_bin` | no | automatic | A first, coarse reduction of a large table: `{bin: 300, enable: true}`. `false` stops it |

The two methods:

- `grid` cuts the plane into `bin` × `bin` cells. It gives one row for each cell, at the centre of the cell. `z` is the best value in the cell. A cell with no sample has `z` = `nan`. The output columns are `x`, `y`, `z` and private grid columns.
- `bridson` sorts the samples from the best to the worst. It keeps the best sample and removes the samples near it, at about 1/`bin` of the axis range. Then it goes to the next sample that is left. The result is a subset of the real samples at their real positions.

```yaml
frame:
  ax: {xlim: [0, 5], ylim: [0, 5]}
  axc: {color: {vmin: -20, vmax: 0}}
layers:
  - name: prof
    data:
      - source: samples
        transform:
          - profile:
              method: grid
              bin: 40
              objective: max
              coordinates:
                x: {expr: x, lim: [0, 5]}
                y: {expr: y, lim: [0, 5]}
                z: {expr: LogL}
    axes: ax
    method: jpfield
    coordinates: {x: {expr: x}, y: {expr: y}, z: {expr: z}}
    style:
      cmap: viridis
      interp: {method: natural_neighbor, bin: 300}
```

!!! warning "CAUTION"
    A `vmin` or `vmax` in the `style` of a layer has no effect when the layer feeds a colour bar. The colour bar owns the range. Write the range in `frame.axc.color`.

### posterior_density

`posterior_density` gives each sample the weight that you name, for example `exp(LogL)`. It spreads the weight over cells, normalises it, and puts the result on a regular grid.

| Key | Required | Default | Meaning |
| --- | --- | --- | --- |
| `x`, `y` | yes | | A column name, or a block with `expr` and `lim` |
| `weight` | yes | | The weight of each sample |
| `method` | no | `voronoi` | `voronoi`, `adaptive`, `kde` or `grid` |
| `bins` | no | `64` | The size of the cells that carry the weight |
| `grid` | no | `256` | The size of the output grid: a number, `[nx, ny]` or `{nx, ny}` |
| `normalize` | no | `true` | The grid holds a density with a total mass of 1 |
| `output` | no | `density` | The name of the result column |
| `nan_policy` | no | `strict` | See [Functions and Interpolators](functions-interpolators.md) |
| `backend_options` | no | `boundary: nan` | The settings of the interpolation |

```yaml
- name: post
  data:
    - source: samples
      transform:
        - posterior_density:
            bins: 64
            grid: 200
            x: {expr: x, lim: [0, 5]}
            y: {expr: y, lim: [0, 5]}
            weight: {expr: "exp(LogL)"}
  axes: ax
  method: pcolormesh
  coordinates: {x: {expr: x}, y: {expr: y}, z: {expr: density}}
```

The output has one row for each grid point: 200 × 200 = 40000 rows. The columns are `x`, `y`, `density` and private grid columns. A grid point outside the support of the samples has no value, and the map is white there.

!!! warning "CAUTION"
    Keep `boundary: nan` when `normalize` is `true`. Jarvis-PLOT calculates the total mass over the drawn grid. A value outside the support changes the total.

### Two steps in place of one

`posterior_density` is the two steps `make_density_core` and `make_interp_2d` in one. Use the two steps when you need the table between them, or to put a profile on a grid.

| Step | Keys | Output columns |
| --- | --- | --- |
| `make_density_core` | `x`, `y`, `weight`, `method`, `bins`, `normalize` | `x`, `y`, `weight` |
| `make_interp_2d` | `coordinates` (`x`, `y`, `z`, required), `method`, `grid`, `nx`, `ny`, `nan_policy`, `backend_options`, `as_density`, `normalize`, `output` | `x`, `y`, `z` |

The `method` of `make_interp_2d` is `natural_neighbor` (default), `triangulation` or `griddata`. For `griddata`, the block `griddata: {kind: ...}` takes `nearest`, `linear` or `cubic`.

```yaml
transform:
  - make_density_core:
      bins: 64
      x: {expr: x, lim: [0, 5]}
      y: {expr: y, lim: [0, 5]}
      weight: {expr: "exp(LogL)"}
  - make_interp_2d:
      method: natural_neighbor
      grid: 200
      coordinates:
        x: {expr: x}
        y: {expr: y}
        z: {expr: weight}
```

!!! warning "CAUTION"
    The column after `make_density_core` is `weight`, not `density`. The column after `make_interp_2d` is `z`. A wrong name gives `JP-COL-001`, and the draw stops with `name 'density' is not defined`.

The figure types `posterior_2d` and `profile_2d` write these steps for you. For a standard figure, use them. See [Figure Types](figure-types.md).

## Statistics

### correlation

`correlation` calculates the Pearson correlation ρ of pairs of columns. It does not use weights. It gives one row for each pair, with the columns `var_x`, `var_y`, `x_index`, `y_index`, `rho`, `abs_rho` and `n`.

| Key | Default | Meaning |
| --- | --- | --- |
| `columns` | all numeric columns | The columns, in the order of the matrix |
| `regex` | | Takes the numeric columns whose name agrees with the pattern |
| `exclude` | | Names to remove from the selection |
| `missing` | `listwise` | `listwise` removes a row if one selected column is missing. `pairwise` removes it for that pair only |
| `min_periods` | `2` | The smallest number of valid rows for a pair |
| `triangle` | `full` | `full`, `upper` or `lower` |
| `include_diagonal` | `true` | Keep the pairs of a column with itself |

Without `columns`, Jarvis-PLOT loads all columns of the file. With `columns`, it loads only these.

The method `imshow` draws the table as a matrix. It takes only `z`. The private columns of the step give the size of the matrix.

```yaml
frame:
  ax:
    xlim: [-0.5, 2.5]
    ylim: [-0.5, 2.5]
    ticks:
      x: {positions: [0, 1, 2], labels: [x, y, LogL]}
      y: {positions: [0, 1, 2], labels: [x, y, LogL]}
  axc: {color: {cmap: coolwarm, vmin: -1, vmax: 1}}
layers:
  - name: rho
    data:
      - source: samples
        transform:
          - correlation: {columns: [x, y, LogL]}
    axes: ax
    method: imshow
    colorbar: axc
    coordinates: {z: {expr: rho}}
    style: {interpolation: nearest}
```

For a finished correlation figure with glyphs and a significance test, use the figure type `correlation_matrix`. See [Figure Types](figure-types.md).

### significance

`significance` takes two tables from `bin_stat`, a signal table and a background table. It aligns them on the bin index and calculates a figure of merit *Z* in each bin.

| Key | Required | Default | Meaning |
| --- | --- | --- | --- |
| `dfS` | yes | | `{source, Sn, sigmaSn}`: the signal table and the expression of the signal *S* |
| `dfB` | yes | | `{source, Bn, sigmaBn}`: the background table, *B*, and its uncertainty σ<sub>B</sub> |
| `formula` | no | `s_over_sqrt_sb` | One of the formulas below |
| `key` | no | `bin_index` | The column to align on |
| `cumulative` | no | `false` | `true` gives *Z* for all bins above a threshold |
| `drop_invalid` | no | `false` | `true` removes the bins where *Z* is not defined. Otherwise they stay `nan`, and a step line has a gap there |

| `formula` | *Z* |
| --- | --- |
| `s_over_sqrt_sb` | *S* / √(*S* + *B*) |
| `s_over_sqrt_b` | *S* / √*B* |
| `s_over_sqrt_b_syst` | *S* / √(*B* + σ<sub>B</sub>²) |
| `asimov` | √(2 [(*S* + *B*) ln(1 + *S*/*B*) − *S*]) |
| `asimov_syst` | The discovery significance with an uncertainty σ<sub>B</sub> on the background. It goes to `asimov` when σ<sub>B</sub> goes to 0 |

The output columns are `bin_index`, `Sn`, `Bn`, `sigmaBn`, `x_lo`, `x_hi`, `x_center` and `zn`.

This layer has three data blocks. The first two make the signal table and the background table, and publish them with `to_df`. They draw nothing. The third block calculates *Z*:

```yaml
- name: sig
  data:
    - source: samples
      transform:
        - filter: "LogL > -2"
        - bin_stat: {x: x, bins: 10, range: [0, 5], scale_to: {name: Sn, value: 50}}
        - to_df: sig_bins
    - source: samples
      transform:
        - bin_stat: {x: x, bins: 10, range: [0, 5], scale_to: {name: Bn, value: 400}}
        - to_df: bkg_bins
    - source: samples
      transform:
        - significance:
            dfS: {source: sig_bins, Sn: Sn}
            dfB: {source: bkg_bins, Bn: Bn, sigmaBn: "0.2 * Bn"}
            formula: s_over_sqrt_b_syst
  axes: ax
  method: step
  coordinates: {x: {expr: x_center}, y: {expr: zn}}
  style: {where: mid}
```

## The cache

The heavy steps take time on a large scan. Jarvis-PLOT keeps their results in the folder `.cache/` in the workdir. The next draw of the same scene reads the results and does not calculate them again.

- Jarvis-PLOT calculates a step again when the data file, a step before it or a key of the step changes.
- Figures that start from the same table and the same steps before `profile` share one calculation. The log gives a line such as `Prebuild profile pipelines finished -> tasks=1, hits=1, miss=0`.
- `--rebuild-cache` calculates all cached results again. It fails if another run uses the cache.
- `--print` removes the cache entries of the run after all figures are saved.
- `jplot cache list` and `jplot cache clean` show and remove the caches of all projects. See [jplot Commands](cli.md).

## Failure modes

| Symptom | Cause | Remedy |
| --- | --- | --- |
| `JP-SCH-001` | An unknown step name or key | Run `jplot cap transforms --json` and correct the name |
| `JP-COL-001`, or `name 'density' is not defined` | A column name that the step before does not make | Dump the table with `to_csv` and read the names |
| `JP-VIZ-003 transform 'filter' emptied the table` | The filter removes all rows | Test the expression with `jplot data eval` |
| `sort_by failed` in the log | `sortby` with a list | Give one key |
| `has no data source` | A `to_df` name in a different layer | Use `share_data` on the layer |
| A block draws nothing | The block ends with `to_df` | Add `keep: true`, or draw the table in a later block |
| The `to_csv` file is not there | No figure uses the `DataSet` entry, so its steps do not run | Use the entry in a figure |
| `doctor` gives `partial_renderable` and `JP-VIZ-010` | `doctor` skips the expensive steps | Draw the figure to test them |
| A white frame or white area in a density map | Grid points outside the support of the samples | This is correct. See [Functions and Interpolators](functions-interpolators.md) |
| The colour range does not change | `vmin` or `vmax` in the `style` of the layer | Write the range in `frame.axc.color` |
