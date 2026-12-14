---
page_type: catalog
applies_to: Jarvis-PLOT 2.1.17
sources:
  - cmd: jplot man pie
  - cmd: jplot cap methods --json
  - code: Jarvis-PLOT/Example/pie/plot.yaml
---

# pie

Draws the shares of a total as a pie or a donut, with one slice for each row of a table.

- Function: the Matplotlib function `Axes.pie`. `style` takes only the options below.
- Axes families: `any`, `rect`.
- Required coordinates: `label`, `value`.
- Optional coordinates: `id`, `color`.

## Example

The example reads the table `data/shares.csv`:

```text
name,amount
Accepted,55
Outside limits,30
Failed,15
```

Add this data set and this figure to the scene:

```yaml
DataSet:
  - {name: shares, path: data/shares.csv, type: csv}
```

```yaml
Figures:
  - name: ex_pie
    style: [pie, swiss_column]
    layers:
      - name: shares
        data: [{source: shares}]
        axes: ax
        method: pie
        coordinates: {label: name, value: amount}
        style: {inner_radius: 0.55}
```

![The example figure of pie](../gallery/ex_pie.png)

## Notes

- `label` and `value` take the names of two columns. Do not write `{expr: ...}`. An expression stops the figure with `JP-PIE-001`.
- `color` names a column with one colour for each row. `id` names a column with a fixed name for each row. `output.interaction` needs it.
- The slices follow the order of the rows. Jarvis-PLOT calculates the percentages. It ignores a row with the value 0. A negative value stops the figure.
- The figure takes one layer, on one of these styles: `[pie, swiss_column]`, or a web card with `pie` or `half_pie`, for example `[web2x1, pie]`. See [Style Cards and Fonts](../style.md#web-cards).
- `frame.ax.title` gives the title.

The options of `style`:

- `inner_radius`: the radius of the hole, as a part of the outer radius, from 0 to less than 1. The default 0 gives a full pie. `0.55` gives a donut.
- `start_angle`: the start of the first slice, in degrees from the right, counterclockwise. The default is 90, the top.
- `sweep`: the angle that all slices cover, clockwise. The default is 360. For the upper half of a circle, write `start_angle: 180` and `sweep: 180`.
- `labels`: `legend` (default) writes the labels below or beside the pie, `inside` writes them on the slices, and `none` writes no labels.
- `label_box`: `false` removes the background of a label on a slice. The default is `true`.
- `label_overflow`: `show` or `hide`, for a label that is larger than its slice.

See [Plot Methods](../methods.md) for the rules of all methods.
