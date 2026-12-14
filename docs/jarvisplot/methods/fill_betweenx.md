---
page_type: catalog
applies_to: Jarvis-PLOT 2.1.17
sources:
  - cmd: jplot man fill_betweenx
  - cmd: jplot cap methods --json
  - tex: 46-plot-layers
---

# fill_betweenx

Fills the band between the curves `x1` and `x2` along `y`. The roles of the axes are swapped.

- Function: the Matplotlib function `Axes.fill_betweenx`. `style` takes its keyword arguments.
- Axes families: `any`, `rect`.
- Required coordinates: `y`, `x1`, `x2`.
- Optional coordinates: none.

## Example

The example reads `data/points.csv` of the [Plot Quick Start](../quickstart.md). Add this data set and this figure to the scene:

```yaml
DataSet:
  - {name: samples, path: data/points.csv, type: csv}
```

```yaml
Figures:
  - name: ex_fill_betweenx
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
        method: fill_betweenx
        coordinates: {y: {expr: t}, x1: {expr: lo}, x2: {expr: hi}}
        style: {color: "#cc3311", alpha: 0.25, linewidth: 0}
```

![The example figure of fill_betweenx](../gallery/ex_fill_betweenx.png)

## Notes

- Do not put `lim` or `scale` in `coordinates`. Set the range in `frame`.

See [Plot Methods](../methods.md) for the rules of all methods.
