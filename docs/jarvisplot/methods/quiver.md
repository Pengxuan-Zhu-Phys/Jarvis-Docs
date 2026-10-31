---
page_type: catalog
applies_to: Jarvis-PLOT 2.1.13
sources:
  - cmd: jplot man quiver
  - cmd: jplot cap methods --json
  - tex: 46-plot-layers
---

# quiver

Draws an arrow at each point. `u` and `v` are the two parts of the arrow. `C` colours the arrows.

- Function: the Matplotlib function `Axes.quiver`. `style` takes its keyword arguments.
- Axes families: `any`, `rect`.
- Required coordinates: `x`, `y`, `u`, `v`.
- Optional coordinates: `C`.

## Example

The example reads `data/points.csv` of the [Plot Quick Start](../quickstart.md). Add this data set and this figure to the scene:

```yaml
DataSet:
  - {name: samples, path: data/points.csv, type: csv}
```

```yaml
Figures:
  - name: ex_quiver
    style: [a4paper_2x1, rect]
    frame: {ax: {xlim: [0, 5], ylim: [0, 5]}}
    layers:
      - name: arrows
        data:
          - source: samples
            transform:
              - filter: "x < 1 || x > 4"
        axes: ax
        method: quiver
        coordinates: {x: {expr: x}, y: {expr: y}, u: {expr: "2.5 - x"}, v: {expr: "2.5 - y"}}
        style: {color: "#4477aa"}
```

![The example figure of quiver](../gallery/ex_quiver.png)

## Notes

- Do not put `lim` or `scale` in `coordinates`. Set the range in `frame`.

See [Plot Methods](../methods.md) for the rules of all methods.
