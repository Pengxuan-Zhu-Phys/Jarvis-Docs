---
page_type: catalog
applies_to: Jarvis-PLOT 2.1.17
sources:
  - cmd: jplot man barh
  - cmd: jplot cap methods --json
  - tex: 46-plot-layers
---

# barh

Draws horizontal bars of the width `width` at the positions `y`. `left` sets the base of each bar.

- Function: the Matplotlib function `Axes.barh`. `style` takes its keyword arguments.
- Axes families: `any`, `rect`.
- Required coordinates: `y`, `width`.
- Optional coordinates: `left`.

## Example

The example reads `data/points.csv` of the [Plot Quick Start](../quickstart.md). Add this data set and this figure to the scene:

```yaml
DataSet:
  - {name: samples, path: data/points.csv, type: csv}
```

```yaml
Figures:
  - name: ex_barh
    style: [a4paper_2x1, rect]
    frame: {ax: {xlim: [0, 0.2], ylim: [0, 5]}}
    layers:
      - name: bars
        data:
          - source: samples
            transform:
              - bin_stat: {x: y, bins: 10, range: [0, 5]}
        axes: ax
        method: barh
        coordinates: {y: {expr: x_center}, width: {expr: density}}
        style: {height: 0.4, color: "#cc3311"}
```

![The example figure of barh](../gallery/ex_barh.png)

## Notes

- Do not put `lim` or `scale` in `coordinates`. Set the range in `frame`.

See [Plot Methods](../methods.md) for the rules of all methods.
