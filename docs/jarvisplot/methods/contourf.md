---
page_type: catalog
applies_to: Jarvis-PLOT 2.1.17
sources:
  - cmd: jplot man contourf
  - cmd: jplot cap methods --json
  - tex: 46-plot-layers
---

# contourf

Draws filled contours. With `style.interp`, Jarvis-PLOT first interpolates scattered points on a grid.

- Function: the Matplotlib function `Axes.contourf`. `style` takes its keyword arguments.
- Axes families: `any`, `rect`.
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
  - name: ex_contourf
    style: [a4paper_2x1, rectcmap]
    frame: {ax: {xlim: [0, 5], ylim: [0, 5]}}
    layers:
      - name: filled
        data: [{source: samples}]
        axes: ax
        method: contourf
        coordinates: {x: {expr: x}, y: {expr: y}, z: {expr: LogL}}
        style: {levels: [-12, -8, -4, -2, -1, 0], cmap: viridis, interp: {method: natural_neighbor, bin: 200}}
```

![The example figure of contourf](../gallery/ex_contourf.png)

## Notes

- Set `xlim` and `ylim` in `frame`.

See [Plot Methods](../methods.md) for the rules of all methods.
