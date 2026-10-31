---
page_type: catalog
applies_to: Jarvis-PLOT 2.1.13
sources:
  - cmd: jplot man tricontour
  - cmd: jplot cap methods --json
  - tex: 46-plot-layers
---

# tricontour

Joins the points into a mesh of triangles, and draws contour lines on the mesh.

- Function: the Matplotlib function `Axes.tricontour`. `style` takes its keyword arguments.
- Axes families: `any`, `tri`.
- Required coordinates: `x`, `y`, `z`.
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
  - name: ex_tricontour
    style: [a4paper_2x1, rect]
    frame: {ax: {xlim: [0, 5], ylim: [0, 5]}}
    layers:
      - name: lines
        data: [{source: samples}]
        axes: ax
        method: tricontour
        coordinates: {x: {expr: x}, y: {expr: y}, z: {expr: LogL}}
        style: {levels: [-8, -4, -2, -1], colors: black, linewidths: 0.6, linestyles: solid}
```

![The example figure of tricontour](../gallery/ex_tricontour.png)

## Notes

- With one colour for all lines, Matplotlib draws the lines of negative levels dashed. `linestyles: solid` draws solid lines.
- Do not put `lim` or `scale` in `coordinates`. Set the range in `frame`.

See [Plot Methods](../methods.md) for the rules of all methods.
