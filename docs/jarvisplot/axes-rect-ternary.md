---
page_type: reference
applies_to: Jarvis-PLOT 2.1.17
sources:
  - tex: 46-plot-layers
  - tex: 49-plot-style
  - cmd: jplot cap styles
  - cmd: jplot man style-axes
---

# Axes

The style card gives each figure a set of named axes. `ax` is a plot area, `axc` is a colour bar, and `axtri` is a triangle. A layer draws on one axes. The block `frame` sets the range, the scale, the labels and the text of each axes.

## Keys

`frame` has one entry for each axes of the card. Jarvis-PLOT merges the entry into the settings of the card.

```yaml
frame:
  ax:
    labels: {x: "$x$", y: "$y$"}
    xlim: [0, 5]
    ylim: [0, 5]
    xscale: linear
    yscale: linear
  axc:
    label: {ylabel: "$\\log L$"}
    color: {cmap: jarvis_rainbow2_r, vmin: -12, vmax: 0}
```

| Axes | Card family | Keys |
| --- | --- | --- |
| `ax`, `ax0` to `ax4`, `axb`, `axl`, `axr` | `rect`, `rectcmap`, `rectMarginal`, `rectRatio`, `rect_5x1` | See [Rectangular axes](#rectangular-axes) |
| `axc` | The `cmap` families | See [The colour bar](#the-colour-bar) |
| `axtri` | `Ternary`, `TernaryCmap` | See [Triangle axes](#triangle-axes) |
| `ax_right` | `rect` of a web card | A second vertical axis. See [Web cards](style.md#web-cards) |
| `axlogo` | All cards with a badge | A mapping of settings for the badge. Not `true` or `false` |

`jplot cap styles` lists the axes of each card. `jplot man style-axes` describes the keys. Jarvis-PLOT does not check the keys inside an axes entry. It gives most of them to Matplotlib.

## Rectangular axes

| Key | Example | Meaning |
| --- | --- | --- |
| `xlim`, `ylim` | `[0, 5]` | The range of the axis |
| `xscale`, `yscale` | `log` | `linear` or `log` |
| `labels` | `{x: "$m_A$ [GeV]", y: "$\\tan\\beta$"}` | The labels. Math goes between dollar signs |
| `title` | `"Eggbox"` | A title above the plot, at the left |
| `subtitle` | `"500 points"` | A smaller text above the plot, at the right |
| `title_params`, `subtitle_params` | `{fontsize: 8}` | The Matplotlib text options of the title and the subtitle |
| `ticks` | See below | Tick positions, tick labels and tick look |
| `text` | See below | Text at a position on the axes |
| `legend` | `{loc: upper left, card: paper}` | The legend. See [Figures and Layers](figures-layers.md#legends-from-layers) |

The range, the scale and the label of an axis belong here. In a coordinate of a layer, they have no effect (`JP-OWN-001`).

### Ticks

```yaml
ax:
  ticks:
    x: {positions: [0.01, 0.1, 1], labels: ["0.01", "0.1", "1"]}
    major: {direction: in, length: 4, width: 0.5}
    minor: {direction: in, length: 2}
```

- `ticks.x` and `ticks.y` take `positions` and `labels`.
- `ticks.both`, `ticks.major` and `ticks.minor` take the options of the Matplotlib function `tick_params`, for example `direction` (`in` or `out`), `length`, `width`, `labelsize`.
- A list replaces the list of the card fully. Write each tick that you want.
- Without `positions`, Jarvis-PLOT selects the ticks. A linear axis of an `a4paper` card gets four to six ticks with a label.

### Text

```yaml
ax:
  text:
    - x: 0.95
      y: 0.95
      s: "Demo"
      ha: right
      va: top
      transform: true
```

| Key | Meaning |
| --- | --- |
| `x`, `y` | The position |
| `s` | The text. Math goes between dollar signs |
| `ha`, `va` | The alignment: `left`, `center`, `right`, and `top`, `center`, `bottom` |
| `fontsize`, `fontfamily` | The size and the family of the text |
| `transform` | `true`: `x` and `y` are parts of the axes, from 0 to 1. `(1, 1)` is the upper-right corner. `false`: `x` and `y` are data values |

Use `transform: true` for a label that must stay in the same corner when the data range changes.

### Side panels

The cards `rectMarginal`, `rectRatio` and `rect_5x1` have more than one rectangular axes. Each axes has its own entry in `frame`, with the keys above. A layer draws on a panel when its `axes` names that panel. See [Style Cards and Fonts](style.md#side-panels).

## The colour bar

The `cmap` cards have the colour bar `axc`. A layer feeds `axc` by default. The key `colorbar` of a layer names another colour bar axes.

```yaml
axc:
  label: {ylabel: "posterior density"}
  color:
    cmap: jarvis_rainbow2_r
    scale: linear
    vmin: auto
    vmax: 0
```

| Key | Meaning |
| --- | --- |
| `label.ylabel` | The label of a vertical colour bar |
| `label.xlabel` | The label of a horizontal colour bar, for example in `[a4paper_4x1, rectcmap]` |
| `color.cmap` | The colour map. `jplot cap cmaps` lists the names |
| `color.scale` | `linear` or `log` |
| `color.vmin`, `color.vmax` | The range of the colours. `auto` takes the limit from the data |
| `ticks` | As for `ax` |

!!! warning "CAUTION"
    The colour bar owns the range of the colours. A `vmin` or `vmax` in the `style` of a layer that feeds the colour bar has no effect. `frame.axc.color.cmap` replaces the `cmap` of the layer.

## Triangle axes

Some figures show three parts that add up to one, for example three fractions of a mixture. The cards `Ternary` and `TernaryCmap` give a triangle: the axes `axtri`.

```yaml
Figures:
  - name: tern_demo
    style: [a4paper_2x1, TernaryCmap]
    frame:
      axtri: {labels: {left: A, bottom: B, right: C}}
      axc: {label: {ylabel: $a$}}
    layers:
      - name: pts
        data: [{source: mix}]
        axes: axtri
        method: scatter
        coordinates:
          left: {expr: a}
          right: {expr: b}
          bottom: {expr: c}
          c: {expr: a}
        style: {s: 20}
```

- On `axtri`, seven methods take the coordinates `left`, `right` and `bottom`: `scatter`, `plot`, `tricontour`, `tricontourf`, `jpcontour`, `jpcontourf` and `jpfield`.
- Jarvis-PLOT divides the three values by their sum. Thus they do not have to add up to one.
- `frame.axtri.labels` names the three corners. It must have the three keys `left`, `bottom` and `right`.
- `[a4paper_1x1, Ternary]` and `[gambit_1x1, Ternary]` are ternary figures at the full width of the page.

## Failure modes

| Symptom | Cause | Remedy |
| --- | --- | --- |
| `Failed to configure figure '<name>': 'bottom'` | `frame.axtri.labels` has no `bottom` key | Give `left`, `bottom` and `right` |
| `JP-VIZ-000`, or `asks for axes '<name>', which this style card does not provide` | The layer names an axes that the card does not have | Use a name from `jplot cap styles` |
| `JP-OWN-001` `'lim' is accepted here but never read` | `lim`, `scale` or `label` in a coordinate | Move the setting to `frame.<axes>` |
| The data is outside the figure | No `xlim` and `ylim` for a field method | Set the range in `frame` |
| `JP-VIZ-005` | A log scale with values ≤ 0 | Remove the rows, or use a linear scale |
| The colour range does not change | `vmin` or `vmax` in the `style` of the layer | Write the range in `frame.axc.color` |
| A text label moves when the data changes | `transform: false` | Use `transform: true` and parts of the axes |
