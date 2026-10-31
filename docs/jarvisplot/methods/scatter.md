---
page_type: catalog
applies_to: Jarvis-PLOT 2.1.13
sources:
  - cmd: jplot man scatter
  - cmd: jplot cap methods --json
  - tex: 46-plot-layers
---

# scatter

Draws one marker for each row. The input `c` colours the markers, and `s` sets their size.

- Function: the Matplotlib function `Axes.scatter`. `style` takes its keyword arguments.
- Axes families: `any`, `rect`.
- Required coordinates: `x`, `y`.
- Optional coordinates: `c`, `s`, `marker`.
- On the triangle axes `axtri`, the method takes `left`, `right` and `bottom` in place of `x` and `y`. See [Axes](../axes-rect-ternary.md#triangle-axes).

## Example

The example reads `data/points.csv` of the [Plot Quick Start](../quickstart.md). Add this data set and this figure to the scene:

```yaml
DataSet:
  - {name: samples, path: data/points.csv, type: csv}
```

```yaml
Figures:
  - name: ex_scatter
    style: [a4paper_2x1, rectcmap]
    frame: {ax: {xlim: [0, 5], ylim: [0, 5]}}
    layers:
      - name: pts
        data: [{source: samples}]
        axes: ax
        method: scatter
        coordinates: {x: {expr: x}, y: {expr: y}, c: {expr: LogL}}
        style: {s: 8, marker: .}
```

![The example figure of scatter](../gallery/ex_scatter.png)

## Notes

- With `c`, the layer feeds the colour bar `axc`. Use a `cmap` style card.
- For a large table, filter the rows first. Each marker adds to the size of a PDF.
- Do not put `lim` or `scale` in `coordinates`. Set the range in `frame`.

See [Plot Methods](../methods.md) for the rules of all methods.
