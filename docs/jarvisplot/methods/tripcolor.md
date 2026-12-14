---
page_type: catalog
applies_to: Jarvis-PLOT 2.1.17
sources:
  - cmd: jplot man tripcolor
  - cmd: jplot cap methods --json
  - tex: 46-plot-layers
---

# tripcolor

Joins the points into a mesh of triangles, and gives each triangle a colour from `z`.

- Function: the Matplotlib function `Axes.tripcolor`. `style` takes its keyword arguments.
- Axes families: `any`, `tri`.
- Required coordinates: `x`, `y`, `z`.
- Optional coordinates: none.

## Example

The example reads `data/points.csv` of the [Plot Quick Start](../quickstart.md). Add this data set and this figure to the scene:

```yaml
DataSet:
  - {name: samples, path: data/points.csv, type: csv}
```

```yaml
Figures:
  - name: ex_tripcolor
    style: [a4paper_2x1, rectcmap]
    frame: {ax: {xlim: [0, 5], ylim: [0, 5]}}
    layers:
      - name: mesh
        data: [{source: samples}]
        axes: ax
        method: tripcolor
        coordinates: {x: {expr: x}, y: {expr: y}, z: {expr: LogL}}
```

![The example figure of tripcolor](../gallery/ex_tripcolor.png)

## Notes

- Jarvis-PLOT makes the mesh in the space of the axes, so a log scale does not distort the triangles. `style.space: data` changes this.
- Do not put `lim` or `scale` in `coordinates`. Set the range in `frame`.

See [Plot Methods](../methods.md) for the rules of all methods.
