---
page_type: catalog
applies_to: Jarvis-PLOT 2.1.13
sources:
  - cmd: jplot man voronoif
  - cmd: jplot cap methods --json
  - tex: 46-plot-layers
---

# voronoif

Fills the Voronoi cells at the edge of a region. The input `where` is a Boolean expression that selects the points of the region.

- Function: a Jarvis-PLOT helper.
- Axes families: `any`, `rect`.
- Required coordinates: `x`, `y`.
- Optional coordinates: `where`.

!!! warning "CAUTION"
    In Jarvis-PLOT 2.1.13, the method also fills the inside of the region with the first colour of the colour cycle. `style` changes only the cells at the edge.

## Example

The example reads `data/points.csv` of the [Plot Quick Start](../quickstart.md). Add this data set and this figure to the scene:

```yaml
DataSet:
  - {name: samples, path: data/points.csv, type: csv}
```

```yaml
Figures:
  - name: ex_voronoif
    style: [a4paper_2x1, rect]
    frame: {ax: {xlim: [0, 5], ylim: [0, 5]}}
    layers:
      - name: edge
        data: [{source: samples}]
        axes: ax
        method: voronoif
        coordinates: {x: {expr: x}, y: {expr: y}, where: {expr: "LogL > -2"}}
        style: {hatch: "////", facecolor: none, edgecolor: "#cc3311", linewidth: 0}
```

![The example figure of voronoif](../gallery/ex_voronoif.png)

## Notes

- Without `where`, each cell is selected.
- `style` takes `hatch`, `facecolor`, `edgecolor`, `linewidth` and `alpha`.
- The method has no `z` and no colour bar. For a colour field, use `voronoi` with `z`.
- Do not put `lim` or `scale` in `coordinates`. Set the range in `frame`.

See [Plot Methods](../methods.md) for the rules of all methods.
