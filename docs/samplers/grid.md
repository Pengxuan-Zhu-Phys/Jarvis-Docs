---
page_type: sampler
applies_to: Jarvis-HEP 2.1.5
sources:
  - code: Jarvis-HEP/jarvishep2/runtime/_resume_service.py
  - tex: 18-grid
  - cmd: Jarvis man sampler.Grid --json
  - code: Jarvis-HEP/jarvishep2/sampling/grid.py
---

# Grid

`Grid` evaluates each combination of a fixed set of values on each axis. The result is a regular rectangular array with no randomness. Use it for a small space with few dimensions. Use it also when a later tool needs a rectangular array, for example to draw contours.

## How it works

1. For each variable, the sampler makes `num` values, evenly spaced in u-space from 0 to 1.
2. It makes all combinations of these values one time, at the start.
3. The distribution of each variable changes the u-values into physical values. A `Log` variable gets a grid that is even on a log axis.
4. The sampler sends the points in a fixed order. `selection` drops a point, and the point still uses its slot.

The end values of each axis move a small step (about 1e-15) into [0, 1]. A `Log` variable or a `Normal` variable then never gets an infinite value at an edge.

!!! danger "WARNING"
    The number of points is the product of all `num` values. Five variables with `num: 20` give 3.2 million points. For more than three dimensions, use [Bridson](bridson.md), or [AdaptiveBridson](adaptivebridson.md) for the resolution near a contour.

## Minimal card

```yaml
Scan: {name: grd}
EnvReqs: {}
Sampling:
  Method: Grid
  Variables:
    - name: x
      distribution: {type: Flat, parameters: {min: 0.0, max: 5.0, num: 3}}
    - name: y
      distribution: {type: Flat, parameters: {min: 0.0, max: 5.0, num: 3}}
  LogLikelihood:
    - {name: LogL_Z, expression: z}
Operas:
  Modules:
    - name: Eggbox
      operator: jarvishep2.testing.eggbox.eggbox2d_numpy
      input:  [{name: x, expression: x}, {name: y, expression: y}]
      output: [{name: z, entry: z}]
```

This card gives 3 × 3 = 9 points, with `x` and `y` in {0, 2.5, 5}.

## Keys

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `parameters.num` | integer ≥ 1 | none | Yes, for each variable | The number of values on this axis. Write it in `distribution.parameters` of the variable |
| `Bounds.seed` | integer | `0` | No | Used only for the point UUIDs. The point set does not depend on it |

`Grid` is the one method that needs no `Bounds` block. A missing `num` gives `JV2-VAR-031` at `Sampling.Variables[<n>].distribution.parameters`.

Declare the distribution that you want on each axis. Do not space the physical values by hand with a `Mapper`.

## Checkpoint and resume

The checkpoint directory is `checkpoints/<scan>/Grid/`. `all.pickle` holds the points of the grid and their UUIDs. Jarvis-HEP writes it one time, at the start. `runtime.pickle` holds the position in the grid and the unfinished points. Keep both files together. If `all.pickle` is missing, even `--resume` can delete the checkpoint and start the grid again. See [Checkpoint and Resume](../running/checkpoint.md).

## Reading the log

The settings at the start of `logs/<scan>/sampler.log` give the grid shape:

```text
Grid Sampler Settings ->
Field      | Value
---------- | -------------
method     | Grid
seed       | 0
variables  | 2 (x, y)
workers    | 2
resume     | no
grid shape | 3 × 3 (x, y)
```

The sampler then prints the number of points before it sends one point:

```text
Grid -> points -> 9 | shape -> 3 × 3 | built in -> 00:00:00.000
```

Read this line first. If the number is too large, stop the scan with **Ctrl+C** and reduce `num`.

The summary at the end has the same fields as [Random](random.md#reading-the-log). `points generated` is the number of grid points that passed `selection`.

## Summary

`Grid` gives up flexibility for a guarantee: each combination of the declared values, with no randomness. Use it only when this guarantee is the purpose.

| Field | Grid |
| --- | --- |
| Proposes | The Cartesian product of `num` values on each axis in u-space |
| Uses feedback | No |
| Deterministic | Yes. The point set does not depend on a seed |
| Checkpoint | The grid in `all.pickle`, the position in it and the unfinished points |
| Budget keys | `parameters.num` of each variable |
| Related pages | [Random](random.md), [Bridson](bridson.md), [Variables](../core/variables.md) |
