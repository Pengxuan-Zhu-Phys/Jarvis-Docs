---
page_type: sampler
applies_to: Jarvis-HEP 2.1.5
sources:
  - tex: 20-bridson
  - cmd: Jarvis man sampler.Bridson --json
  - code: Jarvis-HEP/jarvishep2/sampling/bridson.py
---

# Bridson

`Bridson` fills u-space with points that are never closer than a radius that you set. This is Poisson-disk sampling with the algorithm of Bridson. The cover is as even as a grid, but has no rows. It is as irregular as random draws, but has no clumps and no holes. Use it to map a space that you will interpolate, plot or use to train a surrogate model.

## How it works

1. At the start, the control process packs points in a u-space box until no more points fit. No two points are closer than `radius`.
2. For each active point, the algorithm tries `max_attempt` candidates in the ring around it. When no candidate fits, the point retires.
3. The number of points comes from the packing. You cannot set it directly. The log gives it before the scan sends one point.
4. The distribution of each variable changes the u-values into physical values.
5. `selection` applies after the packing. A rejected point uses its slot. The remaining points keep their good spacing.

The packing takes seconds for up to about one million points.

## Minimal card

```yaml
Scan: {name: brd}
EnvReqs: {}
Sampling:
  Method: Bridson
  Bounds:
    radius: 0.3
    max_attempt: 30
    seed: 42
  Variables:
    - name: x
      distribution: {type: Flat, parameters: {min: 0.0, max: 5.0, length: 1.0}}
    - name: y
      distribution: {type: Flat, parameters: {min: 0.0, max: 5.0, length: 1.0}}
  LogLikelihood:
    - {name: LogL_Z, expression: z}
Operas:
  Modules:
    - name: Eggbox
      operator: jarvishep2.testing.eggbox.eggbox2d_numpy
      input:  [{name: x, expression: x}, {name: y, expression: y}]
      output: [{name: z, entry: z}]
```

This card gives 11 points.

## Keys

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `Bounds.radius` | number > 0 | none | Yes | The minimum distance between two points, in u-space |
| `Bounds.max_attempt` | integer ≥ 1 | none | Yes | The number of candidates around each active point. 30 is the usual value |
| `Bounds.max_worker` | integer ≥ 1 | `EnvReqs.V2.workers` | No | The maximum number of points in the queue at one time |
| `Bounds.seed` | integer | `0` | No | The seed of the packing. `0` is a real seed |
| `parameters.length` | number > 0 | none | Yes, for each variable | The edge of the u-space box for this variable. Write it in `distribution.parameters` |

`Bridson` accepts only these four keys in `Bounds`. The codes:

- A missing `radius`: `JV2-MTH-010`. A missing `max_attempt`: `JV2-MTH-012`.
- A `radius` of 0 or less: `JV2-SCH-001` at `$.Sampling.Bounds.radius`.
- A missing `length`: `JV2-VAR-031` for each variable.

With `length: 1.0` on each variable, the box is the unit cube. A larger `length` on one variable gives more points along that axis.

!!! danger "WARNING"
    `radius` and `length` are u-space values, not physical values. Do not read `radius` as GeV. A `Log` variable gets more physical resolution near its lower limit for the same `radius`.

The number of points grows as (`length` / `radius`) to the power of the dimension. These are approximate counts on the unit cube:

| `radius` | 2 dimensions | 3 dimensions | 4 dimensions |
| --- | --- | --- | --- |
| 0.35 | 10 | 30 | 80 |
| 0.10 | 130 | 1,500 | 18,000 |
| 0.05 | 520 | 12,000 | 290,000 |
| 0.02 | 3,200 | 190,000 | 10 million |

`Bridson` works with 2 to 4 variables. With each other number, the run stops with `Bridson supports 2d to 4d parameter spaces only`. For more dimensions, use [Random](random.md).

!!! tip "TIP"
    Map in two steps. First, do a coarse `Bridson` scan with `radius` about 0.1. Then run the interesting points again with [CSV](csv.md), or do a finer `Bridson` scan in smaller limits.

## Checkpoint and resume

The checkpoint directory is `checkpoints/<scan>/Bridson/`. `all.pickle` holds the packed points and their UUIDs. Jarvis-HEP writes it one time, at the start. `runtime.pickle` holds the position in the set and the unfinished points. A resume reads the points from `all.pickle` and does not pack again. If `all.pickle` is missing or belongs to a different scan, the scan starts again from the first point. See [Checkpoint and Resume](../running/checkpoint.md).

## Reading the log

The settings at the start of `logs/<scan>/sampler.log`:

```text
Bridson Sampler Settings ->
Field                  | Value
---------------------- | ---------
method                 | Bridson
seed                   | 42
variables              | 2 (x, y)
workers                | 2
resume                 | no
radius                 | 0.3
max attempts per point | 30
```

The number of points, before the scan sends one point:

```text
Bridson Grid -> points -> 11 | radius -> 0.3 | built in -> 00:00:00.002
```

Read this line first. If the number is too large, stop the scan with **Ctrl+C** and increase `radius`.

During the scan, it prints the progress in parts per thousand:

```text
909‰ of 10/11 samples submitted in 00:00:00.934
```

The summary at the end:

```text
Bridson Sampler Summary ->
Field            | Value
---------------- | ---------------------
stop reason      | all samples evaluated
submitted        | 11
completed        | 11
failed           | 0
elapsed          | 00:00:02.417
radius           | 0.3
grid points      | 11
points generated | 11
completed        | 11
failed           | 0
unfinished       | 0
```

`grid points` is the size of the packed set. `points generated` is the number that passed `selection`.

## Summary

`Bridson` is the default method after the workflow works. It gives an even cover with no axis pattern. The cost is a point count that comes from `radius`, and a limit of 4 dimensions.

| Field | Bridson |
| --- | --- |
| Proposes | A Poisson-disk set in u-space, packed one time at the start |
| Uses feedback | No |
| Deterministic | Yes, for a given `seed` |
| Checkpoint | The packed point set in `all.pickle`, the position in it and the unfinished points |
| Budget keys | `Bounds.radius`, `parameters.length` of each variable |
| Related pages | [AdaptiveBridson](adaptivebridson.md), [Random](random.md), [Grid](grid.md) |
