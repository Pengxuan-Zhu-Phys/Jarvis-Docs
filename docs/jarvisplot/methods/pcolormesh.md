---
page_type: catalog
applies_to: Jarvis-PLOT 2.1.17
sources:
  - cmd: jplot man pcolormesh
  - cmd: jplot cap methods --json
  - tex: 46-plot-layers
---

# pcolormesh

Draws a colour map on a regular grid. It draws the output of `profile`, `posterior_density` and `make_interp_2d`.

- Function: the Matplotlib function `Axes.pcolormesh`. `style` takes its keyword arguments.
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
  - name: ex_pcolormesh
    style: [a4paper_2x1, rectcmap]
    frame: {ax: {xlim: [0, 5], ylim: [0, 5]}}
    layers:
      - name: prof
        data:
          - source: samples
            transform:
              - profile:
                  method: grid
                  bin: 10
                  coordinates:
                    x: {expr: x, lim: [0, 5]}
                    y: {expr: y, lim: [0, 5]}
                    z: {expr: LogL}
        axes: ax
        method: pcolormesh
        coordinates: {x: {expr: x}, y: {expr: y}, z: {expr: z}}
        style: {rasterized: true}
```

![The example figure of pcolormesh](../gallery/ex_pcolormesh.png)

## Notes

- `rasterized: true` puts the map into a PDF as one image. The file stays small.
- A cell with no point has no value, and stays white.
- Do not put `lim` or `scale` in `coordinates`. Set the range in `frame`.

See [Plot Methods](../methods.md) for the rules of all methods.
