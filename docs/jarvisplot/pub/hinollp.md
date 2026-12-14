---
page_type: example
applies_to: Jarvis-PLOT 2.1.17
sources:
  - code: Jarvis-PLOT/bin/HinoLLP.yaml
---

# Example: HinoLLP

This example is a large scene for a study of long-lived Higgsinos. It reads 21 tables, selects the points with filters, and compares them with experimental limit curves.

The scene was made with Jarvis-PLOT 1.x between December 2025 and March 2026. This page keeps it as it was made.

## The scene file

- File: `bin/HinoLLP.yaml` in the Jarvis-PLOT repository, at tag `v1.3.3`. Jarvis-PLOT 2.1.11 and later releases do not include the `bin/` directory.
- Data: 21 CSV files of the study. The data is not public. Each `DataSet[].path` is an absolute path on the computer of the author.

## What the scene shows

- **Many inputs.** The scene declares 21 data sets.
- **Filters.** The scene has 19 `filter` steps. Each figure draws only the points that it needs.
- **Limit curves as functions.** The `Functions` block makes `interp1d` functions from limit curves, for example `FASER2`, `CMSDpTR` and `ATLASDpTR`. An expression calls a function by its name.
- **Mixed methods.** The six figures use `scatter`, `plot`, `voronoi` and `voronoif`.

Look at how the functions remove repeated expressions, and how each filter changes the points of a layer.

## Run the scene

1. Change each `DataSet[].path` to your own CSV files.
2. Check the scene:

    ```bash
    jplot doctor HinoLLP.yaml
    ```

3. Draw the figures:

    ```bash
    jplot HinoLLP.yaml
    ```

!!! note "NOTE"
    Jarvis-PLOT 2.1.17 can need changes to this scene. Correct each key that `jplot doctor` reports. See [Plot Troubleshooting](../faq-troubleshooting.md).

## Next steps

- [Research Examples](../../examples/examples.md): the other examples.
- [Functions and Interpolators](../functions-interpolators.md): the `Functions` block.
- [Transforms](../transforms.md#rows-and-columns): the `filter` step.
