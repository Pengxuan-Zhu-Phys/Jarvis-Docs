---
page_type: catalog
applies_to: Jarvis-PLOT 2.1.17
sources:
  - cmd: jplot man pcolor
  - cmd: jplot cap methods --json
  - tex: 46-plot-layers
---

# pcolor

Draws a colour map on a regular grid, as `pcolormesh` does, with a different Matplotlib function.

- Function: the Matplotlib function `Axes.pcolor`. `style` takes its keyword arguments.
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
  - name: ex_pcolor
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
        method: pcolor
        coordinates: {x: {expr: x}, y: {expr: y}, z: {expr: z}}
        style: {rasterized: true}
```

![The example figure of pcolor](../gallery/ex_pcolor.png)

## Notes

- For a large grid, use [pcolormesh](pcolormesh.md) with the same coordinates. It is faster.
- Do not put `lim` or `scale` in `coordinates`. Set the range in `frame`.

See [Plot Methods](../methods.md) for the rules of all methods.
