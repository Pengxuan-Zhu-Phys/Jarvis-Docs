---
page_type: catalog
applies_to: Jarvis-PLOT 2.1.13
sources:
  - cmd: jplot man jpcontourf
  - cmd: jplot cap methods --json
  - tex: 46-plot-layers
---

# jpcontourf

Draws the filled contours of scattered points. Jarvis-PLOT interpolates the points with `style.interp`.

- Function: a Jarvis-PLOT helper.
- Axes families: `any`, `rect`, `tri`.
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
  - name: ex_jpcontourf
    style: [a4paper_2x1, rectcmap]
    frame: {ax: {xlim: [0, 5], ylim: [0, 5]}}
    layers:
      - name: filled
        data: [{source: samples}]
        axes: ax
        method: jpcontourf
        coordinates: {x: {expr: x}, y: {expr: y}, z: {expr: LogL}}
        style: {levels: [-12, -8, -4, -2, -1, 0], cmap: viridis, interp: {method: natural_neighbor, bin: 200}}
```

![The example figure of jpcontourf](../gallery/ex_jpcontourf.png)

## Notes

- Start `levels` at the minimum of `z`. The regions below the first level stay white.
- Set `xlim` and `ylim` in `frame`.

See [Plot Methods](../methods.md) for the rules of all methods.
