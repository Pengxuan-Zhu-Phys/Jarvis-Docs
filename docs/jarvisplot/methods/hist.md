---
page_type: catalog
applies_to: Jarvis-PLOT 2.1.13
sources:
  - cmd: jplot man hist
  - cmd: jplot cap methods --json
  - tex: 46-plot-layers
---

# hist

Draws the histogram of one column. Jarvis-PLOT counts the rows in each bin. `weights` gives each row a weight.

- Function: the Matplotlib function `Axes.hist`. `style` takes its keyword arguments.
- Axes families: `any`, `rect`.
- Required coordinates: `x`.
- Optional coordinates: `weights`.

## Example

The example reads `data/points.csv` of the [Plot Quick Start](../quickstart.md). Add this data set and this figure to the scene:

```yaml
DataSet:
  - {name: samples, path: data/points.csv, type: csv}
```

```yaml
Figures:
  - name: ex_hist
    style: [a4paper_2x1, rect]
    frame: {ax: {xlim: [0, 5]}}
    layers:
      - name: hx
        data: [{source: samples}]
        axes: ax
        method: hist
        coordinates: {x: {expr: x}}
        style: {bins: 25, range: [0, 5], color: "#4477aa"}
```

![The example figure of hist](../gallery/ex_hist.png)

## Notes

- `style` takes the keys of the Matplotlib function, for example `bins`, `range`, `density`, `histtype`, `orientation`.
- For a histogram as a table, use the transform `bin_stat` and the method `stairs`.
- Do not put `lim` or `scale` in `coordinates`. Set the range in `frame`.

See [Plot Methods](../methods.md) for the rules of all methods.
