---
page_type: catalog
applies_to: Jarvis-PLOT 2.1.17
sources:
  - cmd: jplot man step
  - cmd: jplot cap methods --json
  - tex: 46-plot-layers
---

# step

Draws a line in steps. `style.where` (`pre`, `post` or `mid`) sets where each step occurs.

- Function: the Matplotlib function `Axes.step`. `style` takes its keyword arguments.
- Axes families: `any`, `rect`.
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
  - name: ex_step
    style: [a4paper_2x1, rect]
    frame: {ax: {xlim: [0, 5], ylim: [0, 0.2]}}
    layers:
      - name: steps
        data:
          - source: samples
            transform:
              - bin_stat: {x: x, bins: 10, range: [0, 5]}
        axes: ax
        method: step
        coordinates: {x: {expr: x_center}, y: {expr: density}}
        style: {where: mid, color: "#4477aa"}
```

![The example figure of step](../gallery/ex_step.png)

## Notes

- Do not put `lim` or `scale` in `coordinates`. Set the range in `frame`.

See [Plot Methods](../methods.md) for the rules of all methods.
