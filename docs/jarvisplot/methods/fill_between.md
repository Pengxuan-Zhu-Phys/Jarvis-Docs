---
page_type: catalog
applies_to: Jarvis-PLOT 2.1.13
sources:
  - cmd: jplot man fill_between
  - cmd: jplot cap methods --json
  - tex: 46-plot-layers
---

# fill_between

Fills the band between the curves `y1` and `y2` along `x`.

- Function: the Matplotlib function `Axes.fill_between`. `style` takes its keyword arguments.
- Axes families: `any`, `rect`.
- Required coordinates: `x`, `y1`, `y2`.
- Optional coordinates: none.

## Example

The example reads `data/points.csv` of the [Plot Quick Start](../quickstart.md). Add this data set and this figure to the scene:

```yaml
DataSet:
  - {name: samples, path: data/points.csv, type: csv}
```

```yaml
Figures:
  - name: ex_fill_between
    style: [a4paper_2x1, rect]
    frame: {ax: {xlim: [0, 5], ylim: [0, 5]}}
    layers:
      - name: band
        data:
          - generate:
              columns:
                t: {linspace: [0, 5, 100]}
                lo: {expr: "2 + 0.3 * sin(t)"}
                hi: {expr: "3 + 0.3 * sin(t)"}
        axes: ax
        method: fill_between
        coordinates: {x: {expr: t}, y1: {expr: lo}, y2: {expr: hi}}
        style: {color: "#4477aa", alpha: 0.25, linewidth: 0}
```

![The example figure of fill_between](../gallery/ex_fill_between.png)

## Notes

- Use `legend: {..., role: band}`. A band and a line with the same `object` make one legend entry.
- Do not put `lim` or `scale` in `coordinates`. Set the range in `frame`.

See [Plot Methods](../methods.md) for the rules of all methods.
