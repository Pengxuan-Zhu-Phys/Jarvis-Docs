---
page_type: catalog
applies_to: Jarvis-PLOT 2.1.17
sources:
  - cmd: jplot man corrplot
  - cmd: jplot cap methods --json
  - tex: 46-plot-layers
---

# corrplot

Draws a correlation matrix with glyphs. The figure type `correlation_matrix` writes this layer for you.

- Function: a Jarvis-PLOT helper.
- Axes families: `any`, `rect`.
- Required coordinates: none.
- Optional coordinates: `x`, `y`, `c`.

## Notes

- The method works only with the style cards `[corrplot, matrix]` and `[corrplot, diamond]`.
- Use the figure type. See [Figure Types](../figure-types.md#correlation-matrix).
- Do not put `lim` or `scale` in `coordinates`. Set the range in `frame`.

See [Plot Methods](../methods.md) for the rules of all methods.
