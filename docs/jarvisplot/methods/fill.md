---
page_type: catalog
applies_to: Jarvis-PLOT 2.1.13
sources:
  - cmd: jplot man fill
  - cmd: jplot cap methods --json
  - tex: 46-plot-layers
---

# fill

Fills the polygon that the points make, in the order of the rows.

- Function: the Matplotlib function `Axes.fill`. `style` takes its keyword arguments.
- Axes families: `any`, `rect`.
- Required coordinates: `x`, `y`.
- Optional coordinates: none.

## Example

The example reads `data/points.csv` of the [Plot Quick Start](../quickstart.md). Add this data set and this figure to the scene:

```yaml
DataSet:
  - {name: samples, path: data/points.csv, type: csv}
```

```yaml
Figures:
  - name: ex_fill
    style: [a4paper_2x1, rect]
    frame: {ax: {xlim: [0, 5], ylim: [0, 5]}}
    layers:
      - name: region
        axes: ax
        method: fill
        coordinates: {x: [1, 4, 2.5], y: [1, 1, 4]}
        style: {color: "#4477aa", alpha: 0.3}
```

![The example figure of fill](../gallery/ex_fill.png)

## Notes

- Do not put `lim` or `scale` in `coordinates`. Set the range in `frame`.

See [Plot Methods](../methods.md) for the rules of all methods.
