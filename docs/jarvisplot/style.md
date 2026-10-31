---
page_type: reference
applies_to: Jarvis-PLOT 2.1.13
sources:
  - tex: 49-plot-style
  - cmd: jplot cap styles
  - cmd: jplot cap cmaps --json
  - cmd: jplot fonts -h
---

# Style Cards and Fonts

A figure for a paper needs the right size, the right fonts, and the same look as the other figures. A style card is a template for a figure, as a journal gives a template for a paper. You select the look one time, with a name. The `frame` of a figure is a note on the template for this figure only.

Three keys set the look, from the widest to the narrowest:

1. `style` of a figure: the style card.
2. `frame` of a figure: changes to the card for this figure.
3. `style` of a layer: the keyword arguments of one drawing. See [Figures and Layers](figures-layers.md).

## Keys

A `style` has two tokens. The first token is the geometry, the size of the figure. The second token is the family, the set of axes and the look. Ask Jarvis-PLOT for the cards. Do not guess a token:

```bash
jplot cap styles
```

The cards of Jarvis-PLOT 2.1.13:

| `style` | Axes | Use it for |
| --- | --- | --- |
| `[a4paper_2x1, rect]` | `ax` | A plot with one axes |
| `[a4paper_2x1, rectcmap]` | `ax`, `axc` | A plot with a colour bar |
| `[a4paper_2x1, rectMarginal]` | `ax`, `axb`, `axl`, `axc` | A plot with a strip below, a strip on the left and a colour bar |
| `[a4paper_2x1, rectRatio]` | `ax`, `axr` | A plot with a ratio panel below |
| `[a4paper_2x1, rect_5x1]` | `ax0` to `ax4` | Five panels, one above the other |
| `[a4paper_2x1, Ternary]` | `axtri` | Triangle axes. See [Axes](axes-rect-ternary.md) |
| `[a4paper_2x1, TernaryCmap]` | `axtri`, `axc` | Triangle axes with a colour bar |
| `[a4paper_2x1, dynesty_runplot]` | `ax0` to `ax4` | The diagnostics of a nested-sampling run |
| `[a4paper_1x1, Ternary]` | `axtri` | Triangle axes at the full width of the page |
| `[a4paper_4x1, rectcmap]` | `ax`, `axc` | A small plot, a quarter of the page width, with a horizontal colour bar |
| `[gambit_2x1, rectcmap]`, `[gambit_2x1, Ternary]`, `[gambit_2x1, TernaryCmap]`, `[gambit_1x1, Ternary]` | As above | The look of the GAMBIT plots |
| `[corrplot, matrix]`, `[corrplot, diamond]` | `axcorr`, `axccorr` | The correlation matrix. See [Figure Types](figure-types.md) |
| `[forest, swiss_column]` | `ax` | The forest. See [Figure Types](figure-types.md) |

All cards also have `axlogo`, the small badge in the corner.

- Without `style`, a figure with layers uses `[a4paper_2x1, rect]`. A figure type uses `[a4paper_2x1, rectcmap]`.
- A `2x1` card is 3.3 × 2.75 inches. Two figures fit side by side on an A4 page. A `4x1` card fits four. A `1x1` ternary card is 6.7 × 5.6 inches.
- The sizes are fixed. The position of each axes is fixed, as a part of the figure. The correlation matrix and the forest calculate their size from the data.
- The `a4paper` cards have a white plot area and black ticks. The `gambit` cards have a black plot area, white ticks that point inwards, the colour map `gambit_cmap` and a GAMBIT badge.
- Each card draws the Jarvis badge. Only the option `--print` removes it. Use `--print` for the final figures.

## The frame

The block `frame` has one entry for each axes of the card, for example `ax` and `axc`. Jarvis-PLOT merges your entry into the entry of the card.

The common keys of `frame.ax`:

| Key | Meaning |
| --- | --- |
| `xlim`, `ylim` | The range of the axis, a pair |
| `xscale`, `yscale` | `linear` or `log` |
| `labels` | The labels of the axes: `{x: $x$, y: $y$}`. Math goes between dollar signs |
| `title` | A title above the plot |
| `ticks` | `ticks.x` and `ticks.y` take `positions` and `labels`. `ticks.both`, `ticks.major` and `ticks.minor` take the options of the Matplotlib function `tick_params`, for example `direction`, `length`, `labelsize` |
| `legend` | The legend of this axes. See [Legend cards](#legend-cards) |

The keys of a colour bar entry, for example `frame.axc`:

| Key | Meaning |
| --- | --- |
| `label` | `{ylabel: ...}`. For a horizontal colour bar, `{xlabel: ...}` |
| `color` | `cmap`, `scale` (`linear` or `log`), `vmin`, `vmax`. See [Colour maps](#colour-maps-and-the-colour-bar) |
| `ticks` | As for `ax` |

This frame has a log scale and ticks that you select:

```yaml
frame:
  ax:
    xscale: log
    xlim: [0.01, 5]
    ylim: [0, 5]
    labels: {x: $x$, y: $y$}
    ticks:
      x:
        positions: [0.01, 0.1, 1]
        labels: ["0.01", "0.1", "1"]
```

- Jarvis-PLOT does not check the keys in an axes entry. It gives most of them to Matplotlib. `jplot man style-axes` tells more.
- A mapping merges key by key. A list replaces the list of the card fully. Write each entry of a list that you want to keep.
- `frame.axlogo` takes a mapping of settings, not `true` or `false`.

To move an axes, give its `rect`: the left edge, the bottom edge, the width and the height, each as a part of the figure. Write all four numbers:

```yaml
frame:
  axes:
    ax: {rect: [0.2, 0.168, 0.6, 0.775]}
  ax:
    ticks: {both: {labelsize: 9}}
```

### Side panels

`rectMarginal`, `rectRatio` and `rect_5x1` have more axes than the plot area. Each axes has its own entry in `frame`. A layer draws on a side panel when its `axes` names that panel. These layers draw the histograms of `x` below and of `y` on the left:

```yaml
- name: hx
  data: [{source: samples}]
  axes: axb
  method: hist
  coordinates: {x: {expr: x}}
  style: {bins: 30, range: [0, 5]}
- name: hy
  data: [{source: samples}]
  axes: axl
  method: hist
  coordinates: {x: {expr: y}}
  style: {bins: 30, range: [0, 5], orientation: horizontal}
```

!!! warning "CAUTION"
    A layer on an axes that the card does not have stops the figure: `layer 'pts' asks for axes 'axc', which this style card does not provide`. The other figures of the scene draw. In Jarvis-PLOT 2.1.13, `jplot doctor` gives the status `ok` for this scene. Read the axes of the card with `jplot cap styles`.

## Colour maps and the colour bar

A colour map changes a number into a colour. The wrong map hides the structure. Jarvis-PLOT has all colour maps of Matplotlib, and ten of its own:

`Jpurples`, `RdBuB`, `SpectralB`, `chrisB`, `gambit_cmap`, `jarvis_rainbow`, `jarvis_rainbow2`, `jdistri`, `qual22`, `tab5`.

Each map has a reverse with the suffix `_r`, for example `jarvis_rainbow2_r`. `jplot cap cmaps` lists all maps.

Three places can set the colour map of a layer that feeds a colour bar. A later item in this list replaces an earlier item:

1. The card, for example `jarvis_rainbow2`.
2. `cmap` in the `style` of the layer.
3. `frame.axc.color.cmap`.

```yaml
frame:
  axc:
    label: {ylabel: $-\log L$}
    color:
      cmap: Jpurples
      scale: log
      vmin: 0.01
      vmax: 12
```

- The colour bar owns the range. A `vmin` or `vmax` in the `style` of the layer has no effect.
- A layer feeds the colour bar `axc` by default. The key `colorbar` of a layer names another colour bar axes.
- A colour bar needs a card of a `cmap` family.
- `[a4paper_4x1, rectcmap]` has a horizontal colour bar above the plot. Write its label as `xlabel`.

!!! tip "TIP"
    For a quantity with one direction, such as a likelihood, use a map with one clear lightness order, for example `viridis` or `Jpurples`. For a quantity with a sign, such as a correlation, use a map with a light middle, for example `RdBuB` or `coolwarm`. Use `qual22` or `tab5` for classes, not for numbers.

## Legend cards

A layer declares its legend entry. See [Figures and Layers](figures-layers.md#legends-from-layers). The legend card sets how the legend looks: the frame, the size of the text and the spacing of the entries. Jarvis-PLOT has four cards: `default`, `compact`, `paper` and `presentation`.

```yaml
frame:
  ax:
    legend: {loc: upper right, card: paper}
```

- A card is a JSON file. To use your own card, give its path to `card`. The path starts from the folder of the scene.
- Your card can name a base card in `extends` and change some values.
- `ncols`, `loc`, `bbox_to_anchor` and `fontsize` change the card for one figure.
- `legend.prop.math_fontfamily` selects the math font of the legend: `stix` (default, serif) or `dejavusans`. `prop.family` and `prop.size` set the ordinary text.

## Fonts

Jarvis-PLOT uses one typography card for all figures. The card contains seven roles: `title`, `axis_label`, `tick`, `legend`, `text`, `annotation` and `caption`. Each role has a family, a size, a weight and a style.

- The words use Helvetica (sans serif) or STIXGeneral (serif).
- A formula between dollar signs uses the math mode of Matplotlib, with the font set `stix`. This is not LaTeX.
- If Helvetica is not installed, Jarvis-PLOT uses the first of Arial, Liberation Sans, Nimbus Sans and DejaVu Sans, and tells you. Each other missing family is an error.
- A value in the scene replaces the value of your font card. Your font card replaces the recommended card. The recommended card replaces the style card.

`jplot fonts` shows and changes the card:

| Command | What it does |
| --- | --- |
| `jplot fonts show [ROLE]` | The card in use, or one role. `--recommended` shows the bundled card |
| `jplot fonts list` | The fonts that Matplotlib knows, with their paths. `--filter TEXT` limits the list |
| `jplot fonts resolve FAMILY` | The font file that a family gives |
| `jplot fonts check` | Checks the fonts of the card and tells each Helvetica replacement |
| `jplot fonts set PATH VALUE` | Changes one value of your card |
| `jplot fonts reset [PATH]` | Restores one value, or the full card, to the recommended card |

Your changes go into `~/.jarvis/plot-fonts.json`. They apply to all scenes on this computer.

## The design overlay

A figure for a journal must fit a column. The key `debug` of a figure draws dimension lines and a panel with the size and the position of each axes on the finished figure:

```yaml
- name: layout_reference
  debug: true
  style: [a4paper_2x1, rectcmap]
  layers: []
```

A figure with `layers: []` has no data. It is a layout reference. For `[a4paper_2x1, rectcmap]`, the panel shows 8.38 × 6.99 cm.

- A mapping in place of `true` changes the overlay for one figure. `show: false` on a group removes that group. For example, `debug: {panel: {show: false}}` keeps the dimension lines and removes the panel.
- The groups are `primary_order`, `units`, `overlay`, `figure`, `axes`, `dimension`, `margins`, `colorbar_gap`, `colorbar_preview`, `numbered_axes`, `panel` and `ternary`.
- The block `Debug` of the style card sets how the overlay looks.

!!! warning "CAUTION"
    The option `--debug` of the command does not draw the overlay. It only adds messages to the log. The overlay is the key `debug` in the scene.

## Failure modes

| Symptom | Cause | Remedy |
| --- | --- | --- |
| `asks for axes 'axc', which this style card does not provide` | The layer names an axes that the card does not have | Use a name from `jplot cap styles`, or a card with that axes |
| The colour range does not change | `vmin` or `vmax` in the `style` of the layer | Write the range in `frame.axc.color` |
| The colour map does not change | `frame.axc.color.cmap` replaces the `cmap` of the layer | Set the map in `frame.axc.color` |
| An axes moves to an unexpected position | `rect` with fewer than four numbers | Write all four numbers |
| Tick positions of the card are lost | A list in `frame` replaces the list of the card | Write each entry that you want |
| The badge is on the final figure | No `--print` | Draw the final figures with `--print` |
| No dimension lines with `--debug` | `--debug` changes only the log | Add `debug: true` to the figure |
| A message about a missing font | The family of a role is not installed | Run `jplot fonts check`. Install the font, or change the role with `jplot fonts set` |
