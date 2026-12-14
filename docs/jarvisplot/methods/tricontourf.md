---
page_type: catalog
applies_to: Jarvis-PLOT 2.1.17
sources:
  - cmd: jplot man tricontourf
  - cmd: jplot cap methods --json
  - tex: 46-plot-layers
---

# tricontourf

Joins the points into a mesh of triangles, and draws filled contours on the mesh.

- Function: the Matplotlib function `Axes.tricontourf`. `style` takes its keyword arguments.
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
  - name: ex_tricontourf
    style: [a4paper_2x1, rectcmap]
    frame: {ax: {xlim: [0, 5], ylim: [0, 5]}}
    layers:
      - name: filled
        data: [{source: samples}]
        axes: ax
        method: tricontourf
        coordinates: {x: {expr: x}, y: {expr: y}, z: {expr: LogL}}
        style: {levels: [-12, -8, -4, -2, -1, 0], cmap: viridis}
```

![The example figure of tricontourf](../gallery/ex_tricontourf.png)

## Notes

- Do not put `lim` or `scale` in `coordinates`. Set the range in `frame`.

See [Plot Methods](../methods.md) for the rules of all methods.
