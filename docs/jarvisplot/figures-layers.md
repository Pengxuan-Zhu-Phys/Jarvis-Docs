---
page_type: reference
applies_to: Jarvis-PLOT 2.1.17
sources:
  - tex: 46-plot-layers
  - cmd: jplot man scatter
  - cmd: jplot cap styles
  - code: Jarvis-PLOT/jarvisplot/schema/core/figure.json
---

# Figures and Layers

A figure is a stack of layers. Each layer draws one part: the points, a curve, a band, a colour map. You can add, remove or move one layer, and the other layers stay the same. Jarvis-PLOT draws the layers in the order of the list. A later layer is on top of an earlier layer.

## Keys

The keys of a figure that you write by hand:

| Key | Required | Meaning |
| --- | --- | --- |
| `name` | yes | The name of the figure and of its output file |
| `enable` | no | `false` skips the figure. The default is `true` |
| `style` | no | The style cards, for example `[a4paper_2x1, rectcmap]`. The default is `[a4paper_2x1, rect]`. See [Style Cards and Fonts](style.md) |
| `frame` | no | The settings of each axes: limits, scales, labels, legend. See [Axes](axes-rect-ternary.md) |
| `layers` | yes | The list of layers |
| `type` | no | A figure type in place of `layers`. See [Figure Types](figure-types.md) |
| `debug` | no | `true` draws the design overlay. See [Style Cards and Fonts](style.md#the-design-overlay) |
| `web_grid`, `web_layout`, `web_vertical_fit`, `web_preset` | no | Settings of the web cards. `jplot cap styles --json` gives the values for each card. See [Web cards](style.md#web-cards) |
| `agent_output` | no | Writes a short JSON digest of the figure for a program. See [jplot Commands](cli.md#a-digest-for-an-agent) |

The keys of a layer. The block is closed. An unknown key stops the check with `JP-SCH-001`.

| Key | Required | Meaning |
| --- | --- | --- |
| `name` | no | The name of the layer. The tools use it as an address |
| `data` | no | A list of data blocks. A layer with literal coordinates has none |
| `share_data` | no | A name. Later layers can read the table of this layer with this name |
| `combine` | no | `concat` (default) or `separate`: how more than one data block joins |
| `axes` | yes | The axes to draw on, for example `ax`. The style card gives the names |
| `method` | yes | The drawing method. See [Plot Methods](methods.md) |
| `coordinates` | yes | The value for each input of the method. See [Coordinates and Expressions](coordinates-expressions.md) |
| `legend` | no | The entry of this layer in the legend |
| `colorbar` | no | The colour bar that this layer uses. The default is `axc` |
| `style` | no | Keyword arguments for the Matplotlib function, for example `s`, `color`, `alpha`, `zorder` |
| `enable` | no | Only on a web card: `false` hides the layer |
| `interaction` | no | Only on a web card: the units and the accessible titles for `output.interaction` |

## Stack layers

This figure has three layers: all points in grey, the good points in red, and a reference line.

```yaml
Figures:
  - name: layers_demo
    style: [a4paper_2x1, rect]
    frame:
      ax:
        xlim: [0, 5]
        ylim: [0, 5]
        labels: {x: $x$, y: $y$}
        legend: {loc: upper left, fontsize: 6, markerscale: 3}
    layers:
      - name: all_points
        data: [{source: samples}]
        axes: ax
        method: scatter
        coordinates: {x: {expr: x}, y: {expr: y}}
        style: {s: 2, marker: ., color: "#bbbbbb"}
        legend: {object: all, label: All points, role: marker}
      - name: good_points
        data:
          - source: samples
            transform:
              - filter: "LogL > -2"
        axes: ax
        method: scatter
        coordinates: {x: {expr: x}, y: {expr: y}}
        style: {s: 4, marker: ., color: "#cc3311"}
        legend: {object: good, label: "$\\log L > -2$", role: marker}
      - name: guide
        axes: ax
        method: plot
        coordinates: {x: [0, 5], y: [2.5, 2.5]}
        style: {color: black, linestyle: "--", linewidth: 0.8}
        legend: {object: guide, label: "$y = 2.5$"}
```

- The `filter` of the second layer changes only the data of that layer.
- To change the order of drawing, set `zorder` in the `style` of a layer. A layer with a larger `zorder` is on top.
- The style card sets the names of the axes. `rect` has `ax`. `rectcmap` has `ax` and the colour bar `axc`. `jplot cap styles` lists the axes of each card. A layer on an axes that the card does not have stops the draw.
- `style` goes to the Matplotlib function with no change. Jarvis-PLOT does not examine these keys.

## More than one table in a layer

`data` is a list of data blocks:

| Key | Required | Meaning |
| --- | --- | --- |
| `source` | one of two | A `DataSet` name, a list of names, or a name from `share_data` |
| `generate` | one of two | A recipe for a table that only this layer uses. See [DataSet](dataset.md#generated-data) |
| `transform` | no | Steps that change this block only. See [Transforms](transforms.md) |
| `label` | no | The name of this block as a series |
| `style` | no | The style of this block. It works with `combine: separate` |

`combine` sets what Jarvis-PLOT does with more than one block:

- `concat`: the rows of all blocks go into one table. The layer draws one series.
- `separate`: each block is its own series, with its own `label` and `style`. The `style` of the layer is the base.

```yaml
layers:
  - name: halves
    combine: separate
    data:
      - source: samples
        label: left
        transform: [{filter: "x < 2.5 && LogL > -8"}]
        style: {color: "#4477aa"}
      - source: samples
        label: right
        transform: [{filter: "x >= 2.5 && LogL > -8"}]
        style: {color: "#cc3311"}
    axes: ax
    method: scatter
    coordinates: {x: {expr: x}, y: {expr: y}}
    style: {s: 3, marker: .}
  - name: pick
    share_data: kept
    data:
      - source: samples
        transform: [{filter: "LogL > -1"}]
    axes: ax
    method: scatter
    coordinates: {x: {expr: x}, y: {expr: y}}
    style: {s: 1, marker: ., color: "#228833"}
  - name: edge
    data: [{source: kept}]
    axes: ax
    method: scatter
    coordinates: {x: {expr: x}, y: {expr: y}}
    style: {s: 0.4, marker: ., color: black}
  - name: diagonal
    data:
      - generate:
          columns:
            t: {linspace: [0, 5, 20]}
            u: {expr: "t"}
    axes: ax
    method: plot
    coordinates: {x: {expr: t}, y: {expr: u}}
    style: {color: black, linewidth: 1, linestyle: "--"}
```

- The layer `pick` publishes its table, after the filter, as `kept`. The layer `edge` reads `kept` and does not filter again.
- The layer `diagonal` makes its own table. Jarvis-PLOT releases the table after the layer is drawn.

!!! warning "CAUTION"
    Do not put `share_data` on a layer with `combine: separate`. That layer publishes no table, and a later layer that reads the name stops with `has no data source`.

## Legends from layers

Each layer tells how it shows in the legend. Jarvis-PLOT makes the legend. A layer without `legend` makes no entry.

| Key | Required | Meaning |
| --- | --- | --- |
| `object` | yes | The name of the entry. All layers with the same `object` on one axes make one entry |
| `label` | yes | The text of the entry. All layers of one entry must give the same text |
| `role` | for an entry with more than one layer | The part of the entry that this layer draws |

The roles: `line`, `marker`, `band`, `errorbar`, `upper` and `lower`.

- One entry can have these sets of roles: `band` + `line`, `line` + `errorbar`, `upper` + `line` + `lower`, or one role alone.
- A `scatter` layer needs `role: marker`. Without it, the entry shows the text and no marker.

This model with a band, and data with error bars, gives two entries. `band` and `line` make the entry `Model`:

```yaml
layers:
  - name: band
    data: [{source: theory}]
    axes: ax
    method: fill_between
    coordinates: {x: {expr: x}, y1: {expr: lo}, y2: {expr: hi}}
    style: {color: "#4477aa", alpha: 0.25, linewidth: 0}
    legend: {object: model, label: Model, role: band}
  - name: line
    data: [{source: theory}]
    axes: ax
    method: plot
    coordinates: {x: {expr: x}, y: {expr: y}}
    style: {color: "#4477aa", linewidth: 1.4}
    legend: {object: model, label: Model, role: line}
  - name: points
    data: [{source: measured}]
    axes: ax
    method: errorbar
    coordinates: {x: {expr: x}, y: {expr: y}, yerr: {expr: err}}
    style: {fmt: o, color: "#cc3311", markersize: 3, capsize: 2, elinewidth: 0.8}
    legend: {object: data, label: Data, role: errorbar}
```

The look of the legend belongs to the axes, in `frame.<axes>.legend`:

- `loc`: the position, for example `upper left`.
- `card`: `default`, `compact`, `paper` or `presentation`.
- `order`: a list of object names. Objects that are not in the list follow in the order in which they first occur.
- `ncols`, `fontsize`, `markerscale`.

Only `legend` of a layer makes an entry. A `label` in a data block or in `style` makes none.

## Failure modes

| Symptom | Cause | Remedy |
| --- | --- | --- |
| `JP-SCH-001` `unknown key` | A key that is not in the tables above, for example `colour` | Correct the key |
| `JP-LAY-001` `has no axes` | The layer has no `axes` | Add `axes: ax` |
| `JP-LAY-002` | Expression coordinates and no `data` | Add a data block, or use literal lists |
| `JP-MTH-002` `requires coordinates.x` | An input that the method needs is empty | Run `jplot man <method>` and add the input |
| `JP-MTH-004` | No `method`. The draw uses `scatter` | Add `method` |
| `JP-VIZ-000`, or the draw stops and lists the axes of the card | `axes` names an axes that the style card does not have | Use a name from `jplot cap styles` |
| `has no data source` | `share_data` on a `combine: separate` layer | Move `share_data` to a layer with one table |
| `JP-LEG-005` | An error in the objects, the roles or the order of the legend | Give each object the same `label`, and a known set of roles |
| `JP-LEG-003` | An unknown legend card or template | Use a card from the list above |
