---
page_type: catalog
applies_to: Jarvis-PLOT 2.1.17
sources:
  - cmd: jplot man stairs
  - cmd: jplot cap methods --json
  - tex: 46-plot-layers
---

# stairs

Draws one step for each bin, from the bin edges `x_lo` and `x_hi`. It draws the output of the transform `bin_stat`.

- Function: the Matplotlib function `Axes.stairs`. `style` takes its keyword arguments.
- Axes families: `any`, `rect`.
- Required coordinates: `x_lo`, `x_hi`, `y`.
- Optional coordinates: none.

## Example

The example reads `data/points.csv` of the [Plot Quick Start](../quickstart.md). Add this data set and this figure to the scene:

```yaml
DataSet:
  - {name: samples, path: data/points.csv, type: csv}
```

```yaml
Figures:
  - name: ex_stairs
    style: [a4paper_2x1, rect]
    frame: {ax: {xlim: [0, 5], ylim: [0, 0.2]}}
    layers:
      - name: hist
        data:
          - source: samples
            transform:
              - bin_stat: {x: x, bins: 10, range: [0, 5]}
        axes: ax
        method: stairs
        coordinates: {x_lo: {expr: x_lo}, x_hi: {expr: x_hi}, y: {expr: density}}
```

![The example figure of stairs](../gallery/ex_stairs.png)

## Notes

- Do not put `lim` or `scale` in `coordinates`. Set the range in `frame`.

See [Plot Methods](../methods.md) for the rules of all methods.
