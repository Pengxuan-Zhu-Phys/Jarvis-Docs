---
page_type: example
applies_to: Jarvis-PLOT 2.1.17
sources:
  - code: Jarvis-PLOT/bin/EggBox_Dynesty_06.yaml
---

# Example: EggBox Dynesty

This example is a small profile-likelihood scene. It reads the points of one EggBox scan and draws the same profile in three styles.

The scene was made with Jarvis-PLOT 1.x between February and March 2026. This page keeps it as it was made.

## The scene file

- File: `bin/EggBox_Dynesty_06.yaml` in the Jarvis-PLOT repository, at tag `v1.3.3`. Jarvis-PLOT 2.1.11 and later releases do not include the `bin/` directory.
- Data: one CSV file, `./outputs/EggBox_Bridson/DATABASE/samples.0.csv`. Make it with an EggBox scan of Jarvis-HEP.

## What the scene shows

The scene has four figures:

- `Scatter_XY`: the raw points.
- `XY_profL`: the profile likelihood, drawn with `voronoi`.
- `XY_triprofL`: the same profile, drawn with `tripcolor`.
- `XY_gridprofL`: the profile on a grid, drawn with `grid_profile`.

The `profile` transform calculates the profile one time. The key `share_data` gives the result of one layer to the later layers. Compare the cells of `voronoi` with the triangles of `tripcolor`.

## Run the scene

1. Run an EggBox scan, or change `DataSet[].path` to your own points.
2. Check the scene:

    ```bash
    jplot doctor EggBox_Dynesty_06.yaml
    ```

3. Draw the figures:

    ```bash
    jplot EggBox_Dynesty_06.yaml
    ```

!!! warning "CAUTION"
    Jarvis-PLOT 2.1.17 does not have the method `grid_profile`. `jplot doctor` reports `JP-MTH-001` for the figure `XY_gridprofL`. Remove this figure, or draw the profile with `voronoi` or `tripcolor`. Correct each other key that `jplot doctor` reports. See [Plot Troubleshooting](../faq-troubleshooting.md).

## Next steps

- [Research Examples](../../examples/examples.md): the other examples.
- [Transforms](../transforms.md#profile): the `profile` step.
- [profile_2d](../figure-types/profile_2d.md): the profile figure of Jarvis-PLOT 2.1.17.
