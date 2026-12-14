---
page_type: catalog
applies_to: Jarvis-PLOT 2.1.17
sources:
  - cmd: jplot man tripcolor_axes
  - cmd: jplot cap methods --json
  - tex: 46-plot-layers
---

# tripcolor_axes

Gives each triangle of the mesh a colour, as `tripcolor` does, with smooth shading by default.

- Function: a Jarvis-PLOT variant of `tripcolor`.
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
  - name: ex_tripcolor_axes
    style: [a4paper_2x1, rectcmap]
    frame: {ax: {xlim: [0, 5], ylim: [0, 5]}}
    layers:
      - name: mesh
        data: [{source: samples}]
        axes: ax
        method: tripcolor_axes
        coordinates: {x: {expr: x}, y: {expr: y}, z: {expr: LogL}}
```

![The example figure of tripcolor_axes](../gallery/ex_tripcolor_axes.png)

## Notes

- Do not put `lim` or `scale` in `coordinates`. Set the range in `frame`.

See [Plot Methods](../methods.md) for the rules of all methods.
