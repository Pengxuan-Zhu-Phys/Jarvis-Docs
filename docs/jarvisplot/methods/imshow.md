---
page_type: catalog
applies_to: Jarvis-PLOT 2.1.17
sources:
  - cmd: jplot man imshow
  - cmd: jplot cap methods --json
  - tex: 46-plot-layers
---

# imshow

Draws a matrix as an image. The position of a cell is its index. It draws the output of the transform `correlation`.

- Function: the Matplotlib function `Axes.imshow`. `style` takes its keyword arguments.
- Axes families: `any`, `rect`.
- Required coordinates: `z`.
- Optional coordinates: none.

## Example

The example reads `data/points.csv` of the [Plot Quick Start](../quickstart.md). Add this data set and this figure to the scene:

```yaml
DataSet:
  - {name: samples, path: data/points.csv, type: csv}
```

```yaml
Figures:
  - name: ex_imshow
    style: [a4paper_2x1, rectcmap]
    frame: {ax: {xlim: [-0.5, 2.5], ylim: [-0.5, 2.5]}, axc: {color: {cmap: coolwarm, vmin: -1, vmax: 1}}}
    layers:
      - name: rho
        data:
          - source: samples
            transform:
              - correlation: {columns: [x, y, LogL]}
        axes: ax
        method: imshow
        coordinates: {z: {expr: rho}}
        style: {interpolation: nearest}
```

![The example figure of imshow](../gallery/ex_imshow.png)

## Notes

- The method takes only `z`. The private columns of the transform give the size of the matrix.
- The cards set `interpolation: bilinear`. A matrix needs `interpolation: nearest` in the `style` of the layer.
- A cell that the table does not have stays transparent. Thus a triangle of a correlation matrix draws as a triangle.
- To place the cells by the values of columns, use `pcolormesh`.
- Do not put `lim` or `scale` in `coordinates`. Set the range in `frame`.

See [Plot Methods](../methods.md) for the rules of all methods.
