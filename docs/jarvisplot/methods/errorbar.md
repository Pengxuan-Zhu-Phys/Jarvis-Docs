---
page_type: catalog
applies_to: Jarvis-PLOT 2.1.13
sources:
  - cmd: jplot man errorbar
  - cmd: jplot cap methods --json
  - tex: 46-plot-layers
---

# errorbar

Draws points with error bars. `xerr` and `yerr` give the half-width of each bar.

- Function: the Matplotlib function `Axes.errorbar`. `style` takes its keyword arguments.
- Axes families: `any`, `rect`.
- Required coordinates: `x`, `y`.
- Optional coordinates: `xerr`, `yerr`.

## Example

The example reads `data/points.csv` of the [Plot Quick Start](../quickstart.md). Add this data set and this figure to the scene:

```yaml
DataSet:
  - {name: samples, path: data/points.csv, type: csv}
```

```yaml
Figures:
  - name: ex_errorbar
    style: [a4paper_2x1, rect]
    frame: {ax: {xlim: [0, 5], ylim: [0, 5]}}
    layers:
      - name: points
        data:
          - generate:
              columns:
                t: {linspace: [0.5, 4.5, 9]}
                u: {expr: "2.5 + sin(t)"}
                err: {full: [9, 0.3]}
        axes: ax
        method: errorbar
        coordinates: {x: {expr: t}, y: {expr: u}, yerr: {expr: err}}
        style: {fmt: o, color: "#cc3311", markersize: 3, capsize: 2}
```

![The example figure of errorbar](../gallery/ex_errorbar.png)

## Notes

- Use `legend: {..., role: errorbar}` for the legend entry.
- Do not put `lim` or `scale` in `coordinates`. Set the range in `frame`.

See [Plot Methods](../methods.md) for the rules of all methods.
