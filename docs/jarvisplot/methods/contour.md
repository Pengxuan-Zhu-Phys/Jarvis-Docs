---
page_type: catalog
applies_to: Jarvis-PLOT 2.1.17
sources:
  - cmd: jplot man contour
  - cmd: jplot cap methods --json
  - tex: 46-plot-layers
---

# contour

Draws contour lines. With `style.interp`, Jarvis-PLOT first interpolates scattered points on a grid. The figure types use it for the HPD and profile contours.

- Function: the Matplotlib function `Axes.contour`. `style` takes its keyword arguments.
- Axes families: `any`, `rect`.
- Required coordinates: `x`, `y`, `z`.
- Optional coordinates: none.

## Example

The example reads `data/points.csv` of the [Plot Quick Start](../quickstart.md). Add this data set and this figure to the scene:

```yaml
DataSet:
  - {name: samples, path: data/points.csv, type: csv}
```

```yaml
Figures:
  - name: ex_contour
    style: [a4paper_2x1, rect]
    frame: {ax: {xlim: [0, 5], ylim: [0, 5]}}
    layers:
      - name: lines
        data: [{source: samples}]
        axes: ax
        method: contour
        coordinates: {x: {expr: x}, y: {expr: y}, z: {expr: LogL}}
        style: {levels: [-4, -2, -1], colors: black, linewidths: 0.6, linestyles: solid, interp: {method: natural_neighbor, bin: 200}}
```

![The example figure of contour](../gallery/ex_contour.png)

## Notes

- Set `xlim` and `ylim` in `frame`.
- `style.contour_mode: posterior_hpd` (with `masses`) and `profile_likelihood` (with `sigma`, `ndof`) draw confidence contours. The figure types `posterior_2d` and `profile_2d` write these for you.
- With one colour for all lines, Matplotlib draws the lines of negative levels dashed. `linestyles: solid` draws solid lines.
- `interp.bin` is the grid of the picture. A larger value gives a smoother line. It does not fill a hole in the data.
- `interp.backend_options.max_fill_spacing` keeps a region with no points white.

See [Plot Methods](../methods.md) for the rules of all methods.
