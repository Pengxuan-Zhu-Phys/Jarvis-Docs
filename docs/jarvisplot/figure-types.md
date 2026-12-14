---
page_type: reference
applies_to: Jarvis-PLOT 2.1.17
sources:
  - tex: 48-plot-figure-types
  - cmd: jplot template -h
  - cmd: jplot man corrplot
---

# Figure Types

Most scans need the same figures: a map of the posterior, a map of the profile likelihood, a correlation matrix and a plot of intervals. Each of these needs layers, transforms, a colour bar and contours. A figure type writes all of this for you. You give the data and the columns. You do not write the layers.

A figure type is a form with slots, like a visa form. You write your entries in the slots. You do not design the form.

## Keys

A figure with the key `type` is a figure type. Jarvis-PLOT has four:

| `type` | Required slots | What it draws | Kind |
| --- | --- | --- | --- |
| `posterior_2d` | `data`, `x`, `y`, `weight` | The posterior density on a grid, with the contours of the highest posterior density. See [posterior_2d](figure-types/posterior_2d.md) | Macro |
| `profile_2d` | `data`, `x`, `y`, `z` | The profile of an objective on a grid. See [profile_2d](figure-types/profile_2d.md) | Macro |
| `correlation_matrix` | `data` | The Pearson correlation of many columns, in the style of the R package `corrplot` | Macro |
| `forest` | `data` | Rows of values with intervals, on one shared axis | Native |

- Jarvis-PLOT expands a macro to ordinary layers before it draws.
- Jarvis-PLOT draws a native type with its own code. A native type has no layers.
- A figure type and a figure with `layers` can be in the same scene.

## Templates and expansion

Three commands help you with the types:

```bash
jplot template list
```

```text
  forest           forest   Continuous forest (type: forest)
  posterior_2d     rect     2D posterior density (type: posterior_2d)
  profile_2d       rect     2D profile likelihood (type: profile_2d)
  correlation_matrix corrplot Correlation matrix (type: correlation_matrix)
  scatter_2d       rect     2D scatter with optional colour
```

- `jplot template show <kind>` prints a complete scene for the kind. The first lines list its slots. Copy the scene and write your column names in it.
- `jplot config expand <scene> --figure <name>` shows the scene after Jarvis-PLOT expands the type to layers. It prints the difference and changes nothing.
- Add `--write` to save the expanded scene in place. The figure is then made of ordinary layers, and you can edit each layer. After `--write`, Jarvis-PLOT treats the figure as an ordinary figure, not as a type.

When no type fits your figure, expand the nearest type with `--write`, and edit the layers.

## Correlation matrix

The type `correlation_matrix` calculates the correlation of the columns that you select. It draws one cell for each pair. The area of the glyph shows the size of the coefficient. The colour shows the sign and the size.

```yaml
DataSet:
  - name: samples
    path: ../outputs/eggbox/DATABASE/samples.csv
    type: csv
    transform:
      - add_column: {name: s, expr: "x + y"}
      - add_column: {name: d, expr: "x - y"}
Figures:
  - name: eggbox_corr
    type: correlation_matrix
    data: samples
    variables: [x, y, s, d, LogL]
    corrplot:
      method: circle
      type: upper
      order: hclust
```

| Slot | Required | Meaning |
| --- | --- | --- |
| `data` | yes | The table |
| `variables` | no | A list of columns, in the order of the matrix. Or a block with `regex` or `exclude`, for example `{exclude: [weight, label]}` |
| `corrplot` | no | The settings of the drawing, with the names that R uses. `jplot man corrplot` lists all of them |
| `style` | no | Without it, the figure is a square matrix. `[corrplot, diamond]` gives one triangle, turned by 45 degrees |
| `correlation` | no | The settings of the transform `correlation`. See [Transforms](transforms.md#correlation) |

The main keys of `corrplot`:

| Key | Meaning |
| --- | --- |
| `method` | The glyph: `circle`, `square`, `ellipse`, `color`, `shade`, `pie` or `number` |
| `type` | The part of the matrix: `full`, `upper` or `lower`. The diamond card does not accept `full` |
| `order` | The order of the variables: `original`, `alphabet`, `AOE`, `FPC` or `hclust`. `hclust` puts correlated variables together |
| `addrect` | The number of boxes around the clusters. It needs `order: hclust` |
| `diag` | `true` or `false`: the glyph on the diagonal |
| `sig.level` | Starts a significance test at this level |
| `addCoef.col`, `number.cex`, `number.digits` | Write the coefficient in each cell |

- The card calculates the size of the figure. The cell and the font have a fixed size, and the figure grows with the number of variables. At 170 mm the figure stops, and the cell shrinks. Do not set `figsize`.
- The diamond card has the extra keys `side` (`left` or `right`) and `stripe` (`alternate`, `selected` or `none`).
- The card accepts one layer, with the method `corrplot` only.
- Put the selection of the columns in `variables`, not in `correlation`.

!!! tip "TIP"
    Select the glyph for the question. `circle` and `ellipse` show the size at a glance. `number` shows the exact coefficient. `color` is good for a matrix with many variables.

## Forest

The type `forest` draws rows of values with intervals on one shared axis, like a ruler with many marks. Use it to compare the same measurement in several scans or cuts.

Jarvis-PLOT does not calculate a mean, an interval or a quartile. It draws the numbers that you supply. Thus the meaning of each interval stays with you.

The table of rows, `studies.csv`:

```text
row,label,estimate,lower,upper
x|all,"x, all",2.5,0.8,4.2
y|all,"y, all",2.46,0.76,4.18
x|good,"x, LogL > -2",2.6,1.6,3.4
```

```yaml
DataSet:
  - {name: studies, path: ./studies.csv, type: csv}
Figures:
  - name: eggbox_forest
    type: forest
    data: studies
    glyph: interval
    title: {text: "Median and 68% range"}
    x:
      label: "Parameter value"
      reference: 2.5
      lim: [0, 5]
      ticks: [0, 1, 2, 3, 4, 5]
    columns:
      - {field: label, label: Selection, role: row_name}
    forest:
      axis: {tick_suffix: ""}
```

| Slot | Required | Meaning |
| --- | --- | --- |
| `data` | yes | The table of rows. The column `row` has a unique name for each row |
| `glyph` | no | `interval` (default) reads `estimate`, `lower` and `upper`. `box` reads `lower`, `q1`, `median`, `q3` and `upper`, and draws a box with whiskers |
| `points` | no | A second table with one dot for each observation: `row`, `id`, `x`, and an optional `class` (`normal`, `outlier`, `unrated` or `singleton`) |
| `intervals` | no | A third table with more intervals for each row: `row`, `id`, `estimate`, `lower`, `upper`, `class` |
| `x` | no | The shared axis: `label`, `reference` (a dashed line), `lim`, `ticks`. Without `lim`, the range holds all drawn values |
| `columns` | no | The text columns. Each has `field`, `label` and `role` (`row_name`, `left` or `right`). `math: true` reads formulas |
| `title`, `header_note`, `description` | no | Text blocks with `text`, and optionally `fontsize`, `color`, `math` |
| `forest` | no | The appearance: `axis`, `grid`, `box`, `overlays`, `geometry` and others |
| `web_rows` | no | `{width_px: 560, row_height_px: 32}`: also writes one SVG file for each row, and the shared axis in `header.svg`, into the folder `<name>.web/` |

- The width of the figure is 82.5 mm. The height is 20 mm for the header, 5.5 mm for each row and 20 mm for the footer.
- Jarvis-PLOT never clips, shrinks or drops data to make it fit. If the text or the dots do not fit, the draw stops with `JP-FOR-002`, and the message names the row. Increase `forest.geometry.row_band_mm` or `row_pitch_mm`.
- The draw also writes `<name>.layout.json` next to the figure.
- The keys `layers`, `method` and `figsize` are not allowed in a forest.

!!! warning "CAUTION"
    The default `forest.axis.tick_suffix` is `%`. If your numbers are not percentages, write `tick_suffix: ""`.

## Diagnostics of a nested-sampling run

The method `dynesty_runplot` draws five panels against −ln *X*, where *X* is the part of the prior volume inside the current likelihood contour. The style card `[a4paper_2x1, dynesty_runplot]` has the layers, so the scene has none:

```yaml
DataSet:
  - name: dynesty
    path: ./outputs/dynesty_result.csv
    type: csv
Figures:
  - name: dynesty_runplot
    style: [a4paper_2x1, dynesty_runplot]
```

The panels, from the top:

1. Live points: the number of live points at each value of −ln *X*.
2. Likelihood: the likelihood, scaled to its maximum.
3. Importance weight: the peak is where most of the posterior mass is.
4. Evidence: the running evidence, with its error as a band. A flat curve at the right edge shows that the run is complete.
5. Iterations: the iteration at which the sampler found each point.

The method reads these columns: `log_PriorVolume`, `log_Like`, `log_weight`, `log_Evidence`, `log_Evidence_err`, `samples_nlive` and `samples_it`. The short names `logvol`, `logl`, `logwt`, `logz`, `logzerr`, `nlive` and `it` also work.

After a `Dynesty` or a `MultiNest` scan, Jarvis-HEP writes this figure into the scene of the run. See [Jarvis-PLOT Overview](jarvisplot.md#the-figures-of-each-run).

## Failure modes

| Symptom | Cause | Remedy |
| --- | --- | --- |
| `JP-SCH-001` | An unknown slot | Run `jplot template show <kind>` and read the slots |
| A required slot is missing | `posterior_2d` without `weight`, or `profile_2d` without `z` | Add the slot |
| The contour labels do not agree with the masses | `hpd.masses` changed, `hpd.labels` did not | Change both. See [posterior_2d](figure-types/posterior_2d.md) |
| `JP-FOR-002` | The text or the dots of a forest row do not fit | Increase `forest.geometry.row_band_mm` or `row_pitch_mm` |
| `JP-FOR-001` | An error in the appearance or in the source tables of a forest | Read the message, and correct the named key or column |
| The forest axis shows `%` | The default `tick_suffix` | Set `forest.axis.tick_suffix: ""` |
| The correlation card stops | A second layer, or a method other than `corrplot` | Use one figure for each matrix |
| `could not find a column for` | A run plot on a table without the run columns | Use the result file of the nested sampler |
