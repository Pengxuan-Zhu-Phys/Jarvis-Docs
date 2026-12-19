---
page_type: operations
applies_to: Jarvis-PLOT 2.2.1
sources:
  - cmd: jplot fonts -h
  - tex: 50-plot-tools
  - tex: 46-plot-layers
  - tex: 47-plot-transforms
  - cmd: jplot explain -h
  - cmd: jplot -h
---

# Plot Troubleshooting

Use this page when a figure is wrong, or when a draw stops. Find what you see in the headings below, and do the steps in order.

## Start with the check

For each problem, the first tool is the same:

```bash
jplot doctor <scene>.yaml
```

Each block of the output has a `JP-` code. To get the remedy for a code:

```bash
jplot explain JP-COL-001
```

See [jplot Commands](cli.md#the-diagnostic-codes) for the code families.

## The draw stops before a figure

1. Read the first `[error]` block of `jplot doctor`. The path, for example `$.Figures[0].layers[0].method`, tells where the error is.
2. For `JP-SCH-001` (unknown key), compare the key with `jplot cap` or `jplot man <topic>`. Spelling and case matter.
3. For `JP-COL-001` or `name '<column>' is not defined`, read the real column names:

    ```bash
    jplot data describe <data file>
    ```

4. For `JP-DAT-004`, correct the path. A relative path starts from the workdir, not from the shell. With `project.workdir`, `doctor` can give this code for a correct path. See [The Plot Scene](yaml-schema.md#project).
5. For `asks for axes '<name>', which this style card does not provide`, use an axes name from `jplot cap styles`.
6. Run `jplot doctor` again until it gives no `[error]` block.

If the error names a font, run `jplot fonts check`. Check the weight and style as well as the family. See [Style Cards and Fonts](style.md#fonts).

If `Jarvis plot <file>` stops with exit code 2 and names `gen-plot-yaml`, the file is a task card, not a scene. Run `Jarvis gen-plot-yaml <card>` and draw the scene that it writes.

## The figure is empty

1. Run `jplot dryrun <scene>.yaml`. It counts the rows of each data set and each layer.
2. If a layer has zero rows after a `filter` (`JP-VIZ-003`), test the filter on the data:

    ```bash
    jplot data eval 'LogL > -5' --data <data file>
    ```

3. If the filter uses `&`, write `&&`. `x > 1 & y > 1` fails with `JP-EXP-001`. See [Coordinates and Expressions](coordinates-expressions.md#expressions).
4. If a transform gives the table, add `to_csv` after the step, draw, and read the file with `jplot data head`. See [Transforms](transforms.md#look-inside-the-pipeline).
5. If a data block ends with `to_df`, the block draws nothing. Add `keep: true`, or draw the table in a later block.

!!! note "NOTE"
    In Jarvis-PLOT 2.1.17, `jplot doctor` gives `JP-VIZ-001 has zero points` for the contours of `profile_2d`, although the figure draws correctly. The check does not calculate the profile.

## The data is outside the figure

1. Read the range of each column with `jplot data describe`.
2. Set `xlim` and `ylim` in `frame.<axes>`. The field methods (`jpfield`, `jpcontour`, `jpcontourf`, `contour`, `contourf`) do not set the range. Without limits, the range is 0 to 1.
3. Do not put `lim` in a coordinate. It has no effect (`JP-OWN-001`).
4. For a log scale, remove the rows with values ≤ 0, or use a linear scale. A log scale with such values gives `JP-VIZ-005`.

## The map has white areas

1. Find the cause in the table of [Functions and Interpolators](functions-interpolators.md#find-the-cause-of-a-white-area).
2. For `jpcontourf`, make sure that `levels` starts at the minimum of `z`. The regions below the first level stay white.
3. For `profile_2d` with `method: grid`, decrease `bins`. More cells give more empty cells.
4. Draw with `--debug` to see how many cores and query points Jarvis-PLOT removed.

A white area outside the support of a posterior density is correct. The scan has no point there.

## The map shows values where the scan has no point

The interpolation fills a region with no points from the points around it. To keep such a region white, add `backend_options: {max_fill_spacing: 3}` to the interpolation. To see the real coverage, draw a `profile_2d` with `method: grid` and `interp: false`.

## The colours are wrong

1. Write the colour range in `frame.axc.color` (`vmin`, `vmax`, `scale`). A `vmin` or `vmax` in the `style` of a layer has no effect when the layer feeds a colour bar.
2. `frame.axc.color.cmap` replaces the `cmap` of the layer. Set the map in one place.
3. If the colour range is too small, `doctor` gives `JP-VIZ-004`. Read the range of the colour column with `jplot data describe`.

## The legend is wrong

1. A layer without `legend` makes no entry. A `label` in `style` or in a data block makes none.
2. A `scatter` layer needs `role: marker`. Without it, the entry has text and no marker.
3. All layers with the same `object` must give the same `label`. Otherwise the check gives `JP-LEG-005`.

See [Figures and Layers](figures-layers.md#legends-from-layers).

## The figure is not where you expect

1. Look in `output.dir`. The default is `plots/` in the workdir, next to the scene.
2. `--out` does not change the folder of the figures. For a plot scene, `--out` sets the YAML path with `--parse-data`.
3. A figure with `enable: false` is skipped.

## The figure has the Jarvis badge

Draw the final figures with `--print`. Only `--print` removes the badge.

## The draw is slow

1. Put `filter` as the first step. The heavy steps then work on fewer rows.
2. For `profile` on a large table, let `pregrid` reduce the table first. It is on by default for a large table.
3. Draw the same scene again. Jarvis-PLOT reads the heavy results from `.cache/`. See [Transforms](transforms.md#the-cache).
4. Do not use `--rebuild-cache` for each draw. It calculates all cached results again.

## The automatic plots of a scan fail

At the end of a scan, Jarvis-HEP writes the scene `images/<scan>/plot.yaml` and draws its figures into the same folder.

1. Draw the scene yourself, and read the error:

    ```bash
    jplot images/<scan>/plot.yaml
    ```

2. If the message names Fira Code, check the installed weights with `jplot fonts list --filter Fira`. See [Style Cards and Fonts](style.md#fonts).
3. For a different error, run `jplot doctor` on `plot.yaml`. Then edit the scene as a normal scene.

## Next steps

- [jplot Commands](cli.md): all commands and options.
- [Plot Recipes](recipes.md): complete scenes for common figures.
