---
page_type: catalog
applies_to: Jarvis-PLOT 2.1.17
sources:
  - cmd: jplot man triplot
  - cmd: jplot cap methods --json
  - tex: 46-plot-layers
---

# triplot

Draws the edges of the mesh of triangles that joins the points.

- Function: the Matplotlib function `Axes.triplot`. `style` takes its keyword arguments.
- Axes families: `any`, `tri`.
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
  - name: ex_triplot
    style: [a4paper_2x1, rect]
    frame: {ax: {xlim: [0, 5], ylim: [0, 5]}}
    layers:
      - name: edges
        data:
          - source: samples
            transform:
              - filter: "LogL > -2"
        axes: ax
        method: triplot
        coordinates: {x: {expr: x}, y: {expr: y}}
        style: {color: "#888888", linewidth: 0.3}
```

![The example figure of triplot](../gallery/ex_triplot.png)

## Notes

- Do not put `lim` or `scale` in `coordinates`. Set the range in `frame`.

See [Plot Methods](../methods.md) for the rules of all methods.
