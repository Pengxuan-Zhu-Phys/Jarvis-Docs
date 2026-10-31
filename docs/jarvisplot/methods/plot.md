---
page_type: catalog
applies_to: Jarvis-PLOT 2.1.13
sources:
  - cmd: jplot man plot
  - cmd: jplot cap methods --json
  - tex: 46-plot-layers
---

# plot

Draws a line through the points, in the order of the rows.

- Function: the Matplotlib function `Axes.plot`. `style` takes its keyword arguments.
- Axes families: `any`, `rect`.
- Required coordinates: `x`, `y`.
- Optional coordinates: none.
- On the triangle axes `axtri`, the method takes `left`, `right` and `bottom` in place of `x` and `y`. See [Axes](../axes-rect-ternary.md#triangle-axes).

## Example

The example reads `data/points.csv` of the [Plot Quick Start](../quickstart.md). Add this data set and this figure to the scene:

```yaml
DataSet:
  - {name: samples, path: data/points.csv, type: csv}
```

```yaml
Figures:
  - name: ex_plot
    style: [a4paper_2x1, rect]
    frame: {ax: {xlim: [0, 5], ylim: [0, 5]}}
    layers:
      - name: curve
        data:
          - generate:
              columns:
                t: {linspace: [0, 5, 200]}
                u: {expr: "2.5 + 2 * sin(2 * t)"}
        axes: ax
        method: plot
        coordinates: {x: {expr: t}, y: {expr: u}}
        style: {color: black, linewidth: 1}
```

![The example figure of plot](../gallery/ex_plot.png)

## Notes

- Sort the rows first if the table is not in the order of `x`. Use the transform `sortby`.
- Literal lists draw a reference line: `coordinates: {x: [0, 5], y: [2.5, 2.5]}`.
- Do not put `lim` or `scale` in `coordinates`. Set the range in `frame`.

See [Plot Methods](../methods.md) for the rules of all methods.
