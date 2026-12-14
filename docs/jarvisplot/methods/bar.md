---
page_type: catalog
applies_to: Jarvis-PLOT 2.1.17
sources:
  - cmd: jplot man bar
  - cmd: jplot cap methods --json
  - tex: 46-plot-layers
---

# bar

Draws vertical bars of the height `height` at the positions `x`. `bottom` sets the base of each bar.

- Function: the Matplotlib function `Axes.bar`. `style` takes its keyword arguments.
- Axes families: `any`, `rect`.
- Required coordinates: `x`, `height`.
- Optional coordinates: `bottom`.

## Example

The example reads `data/points.csv` of the [Plot Quick Start](../quickstart.md). Add this data set and this figure to the scene:

```yaml
DataSet:
  - {name: samples, path: data/points.csv, type: csv}
```

```yaml
Figures:
  - name: ex_bar
    style: [a4paper_2x1, rect]
    frame: {ax: {xlim: [0, 5], ylim: [0, 0.2]}}
    layers:
      - name: bars
        data:
          - source: samples
            transform:
              - bin_stat: {x: x, bins: 10, range: [0, 5]}
        axes: ax
        method: bar
        coordinates: {x: {expr: x_center}, height: {expr: density}}
        style: {width: 0.4, color: "#4477aa"}
```

![The example figure of bar](../gallery/ex_bar.png)

## Notes

- On a web card, `segment_gap_px` in `style` sets the gap between the parts of a stacked bar, in pixels.
- Do not put `lim` or `scale` in `coordinates`. Set the range in `frame`.

See [Plot Methods](../methods.md) for the rules of all methods.
