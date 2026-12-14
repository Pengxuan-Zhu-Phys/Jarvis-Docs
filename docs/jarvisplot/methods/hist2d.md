---
page_type: catalog
applies_to: Jarvis-PLOT 2.1.17
sources:
  - cmd: jplot man hist2d
  - cmd: jplot cap methods --json
  - tex: 46-plot-layers
---

# hist2d

Draws the histogram of two columns as a colour map.

- Function: the Matplotlib function `Axes.hist2d`. `style` takes its keyword arguments.
- Axes families: `any`, `rect`.
- Required coordinates: `x`, `y`.
- Optional coordinates: `weights`.

## Example

The example reads `data/points.csv` of the [Plot Quick Start](../quickstart.md). Add this data set and this figure to the scene:

```yaml
DataSet:
  - {name: samples, path: data/points.csv, type: csv}
```

```yaml
Figures:
  - name: ex_hist2d
    style: [a4paper_2x1, rectcmap]
    frame: {ax: {xlim: [0, 5], ylim: [0, 5]}}
    layers:
      - name: h2
        data: [{source: samples}]
        axes: ax
        method: hist2d
        coordinates: {x: {expr: x}, y: {expr: y}}
        style: {bins: 10, range: [[0, 5], [0, 5]], cmin: 1}
```

![The example figure of hist2d](../gallery/ex_hist2d.png)

## Notes

- `cmin: 1` keeps the empty cells white.
- `style` takes `bins`, `range`, `density`, `cmin` and `cmax`.
- Do not put `lim` or `scale` in `coordinates`. Set the range in `frame`.

See [Plot Methods](../methods.md) for the rules of all methods.
