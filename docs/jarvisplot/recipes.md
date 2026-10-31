---
page_type: tutorial
applies_to: Jarvis-PLOT 2.1.13
sources:
  - tex: 51-plot-recipes
  - cmd: jplot -h
  - cmd: jplot doctor -h
---

# Plot Recipes

A paper needs five or six figures, and you draw them more than one time. The scan grows, a referee asks for a cut, a coauthor wants a larger font. On this page, you put all figures of a paper in one scene, and draw them again with one command. Each recipe is a card in a short cookbook.

## Before you start

- You did the [Plot Quick Start](quickstart.md).
- You have `data/points.csv` with the columns `x`, `y` and `LogL`, or the `DATABASE/samples.csv` of a scan.
- You have `cut.csv`, a table of three corners for a limit line:

    ```text
    x,y
    0,1
    2.5,4
    5,1
    ```

The scene of this page is `scenes/paper.yaml`. Relative paths start from the folder of the scene.

## Put all figures in one scene

A scene can hold any number of figures. All figures share the data sets, the functions and the `output` block. Jarvis-PLOT reads each data set one time.

1. Write the skeleton of the scene:

    ```yaml
    version: "0.3"
    project: {name: eggbox_paper}
    DataSet:
      - name: samples
        path: ../data/points.csv
        type: csv
        transform:
          - add_column: {name: s, expr: "x + y"}
      - name: limit
        path: ../cut.csv
        type: csv
    Functions:
      - name: f_cut
        source: {type: csv, path: ../cut.csv, x: x, y: y}
        method: interp1d
        options: {kind: linear, bounds: clamp}
    Figures:
      - name: fig1_posterior
        type: posterior_2d
        style: [a4paper_2x1, rectcmap]
        data: samples
        x: {expr: x, lim: [0, 5]}
        y: {expr: y, lim: [0, 5]}
        weight: {expr: "exp(LogL)"}
      - name: fig2_profile
        type: profile_2d
        style: [a4paper_2x1, rectcmap]
        data: samples
        x: {expr: x, lim: [0, 5]}
        y: {expr: y, lim: [0, 5]}
        z: {expr: LogL}
        credible_region: {sigma: [1, 2], ndof: 2}
      - name: fig5_correlation
        type: correlation_matrix
        data: samples
        variables: [x, y, s, LogL]
    output:
      dir: ./paper
      formats: [pdf, png]
      dpi: 300
    ```

2. Add the figures `fig3_best_fit` and `fig4_pdf` from the recipes below to `Figures`.
3. Draw all figures:

    ```bash
    jplot scenes/paper.yaml --print
    ```

4. Look at the files:

    ```bash
    ls scenes/paper/
    ```

    ```text
    fig1_posterior.pdf    fig1_posterior.png
    fig2_profile.pdf      fig2_profile.png
    fig3_best_fit.pdf     fig3_best_fit.png
    fig4_pdf.pdf          fig4_pdf.png
    fig5_correlation.pdf  fig5_correlation.png
    ```

- The name of a figure is the name of its files. `formats` makes one file for each format.
- `--print` removes the badge from the final figures.
- If one figure fails, Jarvis-PLOT prints the error, draws the other figures and stops with exit code `1`. Correct the figure and draw again.

!!! tip "TIP"
    Give each figure the name that you use in the LaTeX file, for example `fig3_best_fit`. When you draw again, the files keep their names, and the next build of the paper uses the new figures.

## Mark the best fit and a limit line

A reader wants to see the best point, a known limit, and the points below the limit. Three tools do this:

- An expression can use the functions of NumPy. `LogL >= np.max(LogL)` keeps the row with the highest `LogL`.
- The block `Functions` makes a function from `cut.csv`. `y < f_cut(x)` keeps the points below the line.
- A layer with `legend` makes its own legend entry.

Add this figure:

```yaml
- name: fig3_best_fit
  style: [a4paper_2x1, rectcmap]
  frame:
    ax:
      xlim: [0, 5]
      ylim: [0, 5]
      labels: {x: $x$, y: $y$}
      legend: {loc: lower left, fontsize: 5}
    axc: {label: {ylabel: $\log L$}}
  layers:
    - name: pts
      data: [{source: samples, transform: [{filter: "LogL > -20"}]}]
      axes: ax
      method: scatter
      coordinates: {x: {expr: x}, y: {expr: y}, c: {expr: LogL}}
      style: {s: 2, marker: .}
    - name: below
      data:
        - source: samples
          transform:
            - filter: "y < f_cut(x) && LogL > -2"
      axes: ax
      method: scatter
      coordinates: {x: {expr: x}, y: {expr: y}}
      style: {s: 6, marker: o, facecolor: none, edgecolor: black}
      legend: {object: below, label: below the line, role: marker}
    - name: line
      data: [{source: limit}]
      axes: ax
      method: plot
      coordinates: {x: {expr: x}, y: {expr: y}}
      style: {color: black, linestyle: "--", linewidth: 0.8}
      legend: {object: cut, label: limit, role: line}
    - name: best
      data:
        - source: samples
          transform:
            - filter: "LogL >= np.max(LogL)"
      axes: ax
      method: scatter
      coordinates: {x: {expr: x}, y: {expr: y}}
      style: {s: 60, marker: "*", color: "#cc3311", zorder: 40}
      legend: {object: best, label: best fit, role: marker}
```

- A ring needs `facecolor: none` and `edgecolor`. Do not write `edgecolors`. The style card sets `edgecolor`, and the draw stops with `Got both 'edgecolor' and 'edgecolors'`.
- The layer `best` is the last layer and has a large `zorder`. Thus the other points do not cover the star.
- With `bounds: clamp`, the function gives the value of the first or the last corner outside the table.

!!! note "NOTE"
    In Jarvis-PLOT 2.1.13, `jplot doctor` gives `JP-VIZ-001` and `JP-VIZ-003` for the layer `below`, and the exit code `1`. The check does not load `Functions`. It also gives `JP-VIZ-001` for the contour layers of `posterior_2d` and `profile_2d`. The figures draw correctly. Look at the figures.

## Compare two selections

A referee asks how the distribution of `x` changes for the best points. Use one layer for each cut. Each layer has its own `filter` and its own `PDF1D` step. Give both layers the same `lim` and the same `anchors`, so that the curves have the same support and smoothness.

```yaml
- name: fig4_pdf
  style: [a4paper_2x1, rect]
  frame:
    ax:
      xlim: [0, 5]
      labels: {x: $x$, y: density}
      legend: {loc: upper right}
  layers:
    - name: wide
      data:
        - source: samples
          transform:
            - filter: "LogL > -10"
            - PDF1D:
                coordinates: {x: {expr: x, lim: [0, 5], grid: 300}}
                anchors: {tolerance: 0.03, min_mass: 0.05}
      axes: ax
      method: plot
      coordinates: {x: {expr: x}, y: {expr: pdf}}
      style: {color: "#4477aa", linewidth: 1.4}
      legend: {object: wide, label: "$\\log L > -10$", role: line}
    - name: narrow
      data:
        - source: samples
          transform:
            - filter: "LogL > -3"
            - PDF1D:
                coordinates: {x: {expr: x, lim: [0, 5], grid: 300}}
                anchors: {tolerance: 0.03, min_mass: 0.05}
      axes: ax
      method: plot
      coordinates: {x: {expr: x}, y: {expr: pdf}}
      style: {color: "#cc3311", linewidth: 1.4, linestyle: "--"}
      legend: {object: narrow, label: "$\\log L > -3$", role: line}
```

Each curve has an area of 1 on its own support. The figure compares the shapes, not the numbers of points. To compare the numbers of points, use `bin_stat` with `normalise: none`. See [Transforms](transforms.md#bin_stat).

## Keep the files small

A colour map on a fine grid gives a PDF with one rectangle for each cell. A journal can refuse such a file, and a slide loads slowly.

- For `profile_2d`, add `pcolormesh: {rasterized: true}` to the figure. The map goes into the PDF as one image. The axes, the text and the contours stay as vectors. In a test, the PDF of `fig2_profile` decreased from 6.5 MB to 0.26 MB.
- For `posterior_2d`, use a coarser grid: `density: {grid: 100}`. This type does not read the slot `pcolormesh`.
- For a layer that you write, put `rasterized: true` in its `style`.

`output.dpi` sets the resolution of a PNG, and of the rasterized part of a PDF. Look at each file at the size that it has in the paper.

## Draw again when the scan grows

A scene reads only the files of the scan. `samples.csv` has a fixed format. Thus the same scene works for a scan with 2000 points and for the same scan with 200000 points. Keep the scene in the project, and do these steps after each run:

1. Check the scene and the data:

    ```bash
    jplot doctor scenes/paper.yaml
    ```

2. Read the codes. See [jplot Commands](cli.md#the-diagnostic-codes).
3. Draw the figures with a health report:

    ```bash
    jplot scenes/paper.yaml --print --report
    ```

4. Read `scenes/paper.render-report.json`. A layer with 0 points is the first sign of a wrong cut.
5. Look at the figures. Then delete the report.

Jarvis-PLOT keeps the results of the heavy steps for the next draw. `jplot cache clean` removes old caches. See [jplot Commands](cli.md#the-cache).

## Next steps

- [Figure Types](figure-types.md): the slots of each type.
- [Plot Troubleshooting](faq-troubleshooting.md): when a figure is wrong.
- [Gallery](gallery.md): one example for each method.
