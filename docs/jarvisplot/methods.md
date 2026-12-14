---
page_type: catalog
applies_to: Jarvis-PLOT 2.1.17
sources:
  - cmd: jplot cap methods --json
  - cmd: jplot man scatter
  - tex: 46-plot-layers
---

# Plot Methods

The key `method` of a layer selects how the layer draws its data. Jarvis-PLOT 2.1.17 has 31 methods. Each method has its own page with a tested example.

## How a method gets its data

- Each entry of `coordinates` becomes one named input, for example `x`, `y` or `z`. You do not give positional arguments.
- The method `pie` takes the names of two columns, not expressions. See [pie](methods/pie.md).
- `style` goes to the drawing function as keyword arguments. Most methods use the Matplotlib function of the same name. Each keyword of that function works.
- Seven methods are Jarvis-PLOT helpers: `jpfield`, `jpcontour`, `jpcontourf`, `voronoi`, `voronoif`, `corrplot`, `dynesty_runplot`.
- Do not put `lim` or `scale` in `coordinates`. The check gives `JP-OWN-001`. Set the range in `frame`.
- `jpfield`, `jpcontour`, `jpcontourf`, `contour`, `contourf`, `voronoi` and `voronoif` do not set the range of the axes. Set `xlim` and `ylim` in `frame`.
- On the triangle axes `axtri`, seven methods take `left`, `right` and `bottom`: `scatter`, `plot`, `tricontour`, `tricontourf`, `jpcontour`, `jpcontourf`, `jpfield`. See [Axes](axes-rect-ternary.md#triangle-axes).

To read the contract of one method, and to list all methods:

```bash
jplot man scatter
jplot cap methods
```

Each example reads `data/points.csv` of the [Plot Quick Start](quickstart.md), with the columns `x`, `y` and `LogL`. Its `DataSet` entry is `{name: samples, path: data/points.csv, type: csv}`.

## Points and lines

| Method | Required | Optional | Draws |
| --- | --- | --- | --- |
| [scatter](methods/scatter.md) | `x`, `y` | `c`, `s`, `marker` | Draws one marker for each row |
| [plot](methods/plot.md) | `x`, `y` | none | Draws a line through the points, in the order of the rows |
| [step](methods/step.md) | `x`, `y` | none | Draws a line in steps |
| [errorbar](methods/errorbar.md) | `x`, `y` | `xerr`, `yerr` | Draws points with error bars |
| [quiver](methods/quiver.md) | `x`, `y`, `u`, `v` | `C` | Draws an arrow at each point |
| [fill](methods/fill.md) | `x`, `y` | none | Fills the polygon that the points make, in the order of the rows |
| [fill_between](methods/fill_between.md) | `x`, `y1`, `y2` | none | Fills the band between the curves `y1` and `y2` along `x` |
| [fill_betweenx](methods/fill_betweenx.md) | `y`, `x1`, `x2` | none | Fills the band between the curves `x1` and `x2` along `y` |

## Bars and histograms

| Method | Required | Optional | Draws |
| --- | --- | --- | --- |
| [bar](methods/bar.md) | `x`, `height` | `bottom` | Draws vertical bars of the height `height` at the positions `x` |
| [barh](methods/barh.md) | `y`, `width` | `left` | Draws horizontal bars of the width `width` at the positions `y` |
| [hist](methods/hist.md) | `x` | `weights` | Draws the histogram of one column |
| [hist2d](methods/hist2d.md) | `x`, `y` | `weights` | Draws the histogram of two columns as a colour map |
| [stairs](methods/stairs.md) | `x_lo`, `x_hi`, `y` | none | Draws one step for each bin, from the bin edges `x_lo` and `x_hi` |
| [pie](methods/pie.md) | `label`, `value` | `id`, `color` | Draws the shares of a total as a pie or a donut |

## Maps and contours

| Method | Required | Optional | Draws |
| --- | --- | --- | --- |
| [jpfield](methods/jpfield.md) | `x`, `y`, `z` | none | Draws a colour map of scattered points |
| [jpcontour](methods/jpcontour.md) | `x`, `y`, `z` | none | Draws the contour lines of scattered points |
| [jpcontourf](methods/jpcontourf.md) | `x`, `y`, `z` | none | Draws the filled contours of scattered points |
| [contour](methods/contour.md) | `x`, `y`, `z` | none | Draws contour lines |
| [contourf](methods/contourf.md) | `x`, `y`, `z` | none | Draws filled contours |
| [voronoi](methods/voronoi.md) | `x`, `y` | `z` | Draws the Voronoi cell of each point |
| [voronoif](methods/voronoif.md) | `x`, `y` | `where` | Fills the Voronoi cells at the edge of a region |
| [pcolormesh](methods/pcolormesh.md) | `x`, `y`, `z` | none | Draws a colour map on a regular grid |
| [pcolor](methods/pcolor.md) | `x`, `y`, `z` | none | Draws a colour map on a regular grid, as `pcolormesh` does, with a different Matplotlib function |
| [imshow](methods/imshow.md) | `z` | none | Draws a matrix as an image |

## Triangle meshes

| Method | Required | Optional | Draws |
| --- | --- | --- | --- |
| [tricontour](methods/tricontour.md) | `x`, `y`, `z` | none | Joins the points into a mesh of triangles, and draws contour lines on the mesh |
| [tricontourf](methods/tricontourf.md) | `x`, `y`, `z` | none | Joins the points into a mesh of triangles, and draws filled contours on the mesh |
| [tripcolor](methods/tripcolor.md) | `x`, `y`, `z` | none | Joins the points into a mesh of triangles, and gives each triangle a colour from `z` |
| [tripcolor_axes](methods/tripcolor_axes.md) | `x`, `y`, `z` | none | Gives each triangle of the mesh a colour, as `tripcolor` does, with smooth shading by default |
| [triplot](methods/triplot.md) | `x`, `y` | none | Draws the edges of the mesh of triangles that joins the points |

## Methods of a figure type

| Method | Required | Optional | Draws |
| --- | --- | --- | --- |
| [corrplot](methods/corrplot.md) | none | `x`, `y`, `c` | Draws a correlation matrix with glyphs |
| [dynesty_runplot](methods/dynesty_runplot.md) | none | none | Draws the five diagnostic panels of a nested-sampling run |

## Next steps

- [Figures and Layers](figures-layers.md): the keys of a layer.
- [Transforms](transforms.md): the steps that make the table for a method.
- [Gallery](gallery.md): the example figure of each method.
