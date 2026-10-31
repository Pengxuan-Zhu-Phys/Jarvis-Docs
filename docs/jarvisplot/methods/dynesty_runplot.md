---
page_type: catalog
applies_to: Jarvis-PLOT 2.1.13
sources:
  - cmd: jplot man dynesty_runplot
  - cmd: jplot cap methods --json
  - tex: 46-plot-layers
---

# dynesty_runplot

Draws the five diagnostic panels of a nested-sampling run. The style card `[a4paper_2x1, dynesty_runplot]` writes the layers for you.

- Function: a Jarvis-PLOT helper.
- Axes families: `any`, `rect`.
- Required coordinates: none.
- Optional coordinates: none.

## Notes

- The method needs the columns of the result file of the sampler, for example `log_PriorVolume`, `log_Like`, `log_weight` and `log_Evidence`.
- See [Figure Types](../figure-types.md#diagnostics-of-a-nested-sampling-run).
- Do not put `lim` or `scale` in `coordinates`. Set the range in `frame`.

See [Plot Methods](../methods.md) for the rules of all methods.
