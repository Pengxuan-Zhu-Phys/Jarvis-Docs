---
page_type: catalog
applies_to: Jarvis-PLOT 2.1.17
sources:
  - cmd: jplot man jpcontour
  - cmd: jplot cap methods --json
  - tex: 46-plot-layers
---

# jpcontour

Draws the contour lines of scattered points. Jarvis-PLOT interpolates the points with `style.interp`.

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
  - name: ex_jpcontour
    style: [a4paper_2x1, rect]
    frame: {ax: {xlim: [0, 5], ylim: [0, 5]}}
    layers:
      - name: lines
        data: [{source: samples}]
        axes: ax
        method: jpcontour
        coordinates: {x: {expr: x}, y: {expr: y}, z: {expr: LogL}}
        style: {levels: [-8, -4, -2, -1], colors: black, linewidths: 0.6, linestyles: solid, interp: {method: natural_neighbor, bin: 200}}
```

![The example figure of jpcontour](../gallery/ex_jpcontour.png)

## Notes

- Set `xlim` and `ylim` in `frame`.
- `levels` sets the values of the lines.
- With one colour for all lines, Matplotlib draws the lines of negative levels dashed. `linestyles: solid` draws solid lines.

See [Plot Methods](../methods.md) for the rules of all methods.
