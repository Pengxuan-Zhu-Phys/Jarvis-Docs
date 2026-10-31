---
page_type: catalog
applies_to: Jarvis-PLOT 2.1.13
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

!!! warning "CAUTION"
    In Jarvis-PLOT 2.1.13, a `pcolor` layer stops the figure with `pcolor() takes 1 or 3 positional arguments but 0 were given`. Use [pcolormesh](pcolormesh.md) with the same coordinates.

## Notes

- `pcolormesh` is faster for a large grid.
- Do not put `lim` or `scale` in `coordinates`. Set the range in `frame`.

See [Plot Methods](../methods.md) for the rules of all methods.
