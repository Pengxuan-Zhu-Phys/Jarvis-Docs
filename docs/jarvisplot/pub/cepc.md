---
page_type: example
applies_to: Jarvis-PLOT 2.1.17
sources:
  - code: Jarvis-PLOT/bin/cepc.yaml
---

# Example: CEPC

This example draws distributions, not profile maps. One scene reads 24 signal and background tables of a CEPC study and draws a histogram figure for each variable.

The scene was made with Jarvis-PLOT 1.x in October 2025. This page keeps it as it was made.

## The scene file

- File: `bin/cepc.yaml` in the Jarvis-PLOT repository, at tag `v1.3.3`. Jarvis-PLOT 2.1.11 and later releases do not include the `bin/` directory.
- Data: 24 CSV files of the CEPC study. The data is not public. Each `DataSet[].path` is an absolute path on the computer of the author.

## What the scene shows

- **Many inputs in one scene.** The scene declares 24 data sets, one for each signal or background process.
- **Histogram layers.** The three figures `dist_mrcmin`, `dist_pVa.E` and `dist_pVb.E` use `method: hist`.
- **Derived columns.** The `add_column` steps calculate new columns before the histograms.

Look at how each figure stays clear with many sources: each layer names its data set and its column.

## Run the scene

1. Change each `DataSet[].path` to your own CSV files.
2. Check the scene:

    ```bash
    jplot doctor cepc.yaml
    ```

3. Draw the figures:

    ```bash
    jplot cepc.yaml
    ```

!!! note "NOTE"
    Jarvis-PLOT 2.1.17 can need changes to this scene. Correct each key that `jplot doctor` reports. See [Plot Troubleshooting](../faq-troubleshooting.md).

## Next steps

- [Research Examples](../../examples/examples.md): the other examples.
- [Transforms](../transforms.md#rows-and-columns): the `add_column` step.
- [Plot Methods](../methods.md): the `hist` method.
