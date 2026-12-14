---
page_type: catalog
applies_to: Jarvis-PLOT 2.1.17
sources:
  - cmd: jplot man voronoi
  - cmd: jplot cap methods --json
  - tex: 46-plot-layers
---

# voronoi

Draws the Voronoi cell of each point. `z` colours the cells.

- Function: a Jarvis-PLOT helper.
- Axes families: `any`, `rect`.
- Required coordinates: `x`, `y`.
- Optional coordinates: `z`.

## Example

The example reads `data/points.csv` of the [Plot Quick Start](../quickstart.md). Add this data set and this figure to the scene:

```yaml
DataSet:
  - {name: samples, path: data/points.csv, type: csv}
```

```yaml
Figures:
  - name: ex_voronoi
    style: [a4paper_2x1, rectcmap]
    frame: {ax: {xlim: [0, 5], ylim: [0, 5]}}
    layers:
      - name: cells
        data:
          - source: samples
            transform:
              - filter: "LogL > -6"
        axes: ax
        method: voronoi
        coordinates: {x: {expr: x}, y: {expr: y}, z: {expr: LogL}}
        style: {cmap: viridis}
```

![The example figure of voronoi](../gallery/ex_voronoi.png)

## Notes

- Set `xlim` and `ylim` in `frame`. The method does not set the range.

See [Plot Methods](../methods.md) for the rules of all methods.
