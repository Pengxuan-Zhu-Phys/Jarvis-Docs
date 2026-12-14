---
page_type: reference
applies_to: Jarvis-PLOT 2.1.17
sources:
  - tex: 45-plot-scene
  - tex: 46-plot-layers
  - cmd: jplot man scatter
  - cmd: jplot cap funcs
---

# Coordinates and Expressions

Each drawing method takes inputs with names. `scatter` takes the inputs `x`, `y`, `c` (colour) and `s` (size). The block `coordinates` gives a value to each input. Most values are expressions over the columns of the table. Thus a derived quantity needs no new column in the file.

## Keys

A coordinate has one of three forms:

| Form | Example | Meaning |
| --- | --- | --- |
| `{expr: <expression>}` | `x: {expr: x}`, `c: {expr: -LogL}` | An expression over the columns of the data of the layer |
| A literal list | `x: [0, 5]` | The numbers that you write. The layer needs no data |
| A column name | `label: name` | Only for the method `pie`: the name of a column, with no calculation |

Use a literal list for a reference line:

```yaml
- name: guide
  axes: ax
  method: plot
  coordinates: {x: [0, 5], y: [2.5, 2.5]}
```

Do not guess the inputs of a method. Ask Jarvis-PLOT:

```bash
jplot man scatter
```

```text
method: scatter
2D point cloud; optional colour (c) and size (s).
Contract
  matplotlib: scatter
  axes_types: any, rect
  coordinates.required: x, y
  coordinates.optional: c, s, marker
```

`jplot cap methods --json` gives the inputs of all methods in one document. See also [Plot Methods](methods.md).

The range, the scale and the label of an axis belong to the `frame` of the figure, not to a coordinate. `lim`, `scale`, `label` and `name` in a coordinate have no effect. The check gives `JP-OWN-001`.

## Expressions

Each `expr`, each `filter` and each `add_column` takes a Python expression. Jarvis-PLOT calculates it on full columns at one time. The names in the expression are the column names.

These operators act on each row:

- `and`, `or`, `not`, and their forms `&&` and `||`. They bind less tightly than a comparison. Thus `x > 1 && y > 1` needs no brackets.
- A chained comparison, for example `0 < x < 2`.

!!! warning "CAUTION"
    `&`, `|` and `~` keep their Python meaning. They bind more tightly than a comparison. `x > 1 & y > 1` fails with `JP-EXP-001`. Write `&&`, or `(x > 1) & (y > 1)`.

The functions and constants:

| Group | Names |
| --- | --- |
| Powers and logarithms | `exp`, `log`, `ln`, `log10`, `sqrt`, `abs`, `Abs`, `root` |
| Trigonometric | `sin`, `cos`, `tan`, `cot`, `sec`, `csc`, `asin`, `acos`, `atan`, `atan2`, `sinc`, and the others in `jplot cap funcs` |
| Hyperbolic | `sinh`, `cosh`, `tanh`, `asinh`, `acosh`, `atanh`, and the others |
| Peaks and steps | `Gauss`, `Normal`, `LogGauss`, `Heaviside` |
| Smallest and largest | `Min`, `Max`, `min`, `max` |
| Constants | `Pi`, `pi`, `E`, `Inf` |
| NumPy | `np.<name>`, for example `np.maximum` |
| Jarvis-Operas | The functions of the registry, with brackets, for example `pdg.mh()` and `helper.eggbox(x, y)`. See [Jarvis-Operas Registry](../package/jarvis-operas.md) |
| Your own | The functions of the block `Functions`. See [Functions and Interpolators](functions-interpolators.md) |

!!! danger "WARNING"
    `Min`, `Max`, `min` and `max` with two or more arguments act on each row: `Max(x, 2)` is a column. With one column, they give one number: `Max(x)` is the largest value of `x`. A lower-case `e` is a column name, not a constant. Write `E` for Euler's number.

Test each expression on the real data before you put it in a scene:

```bash
jplot data eval 'exp(LogL)' --data outputs/scan-01/DATABASE/samples.csv
```

A name that is not a column and not a function gives `JP-EXP-002`, for example `Symbol 'e' is not a column of this dataset and not a known function.`

!!! note "NOTE"
    An expression can give `nan`, for example `log(x - 1)` for `x < 1`. Jarvis-PLOT does not draw these rows. In a test with Jarvis-PLOT 2.1.17, the key `fillna` next to `expr` did not replace the `nan` values. To replace them, make the column with the transform `add_column` and its key `fillna`. See [Transforms](transforms.md).

## Failure modes

| Symptom | Cause | Remedy |
| --- | --- | --- |
| `JP-MTH-002` `requires coordinates.x` | An input that the method needs is empty | Run `jplot man <method>` and add the input |
| `JP-OWN-001` `'lim' is accepted here but never read` | `lim`, `scale`, `label` or `name` in a coordinate | Move the setting to `frame` |
| `JP-EXP-001` `expression failed` | The expression cannot be calculated, for example `x > 1 & y > 1` | Test it with `jplot data eval`. Use `&&` |
| `JP-EXP-002` `is not a column of this dataset` | A wrong column name, or `e` for Euler's number | Run `jplot data describe`. Write `E` |
| `JP-LAY-002` | `expr` coordinates in a layer with no `data` | Add a data block, or use literal lists |
