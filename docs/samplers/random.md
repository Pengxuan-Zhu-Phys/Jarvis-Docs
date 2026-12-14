---
page_type: sampler
applies_to: Jarvis-HEP 2.1.5
sources:
  - tex: 17-random
  - cmd: Jarvis man sampler.Random --json
  - code: Jarvis-HEP/jarvishep2/sampling/randoms.py
---

# Random

`Random` draws independent points with the distribution of each variable. You set the number of points. Use it first on each new card: it runs the full workflow and adds no behavior of its own. It also gives an unbiased reference map to compare with other methods.

## How it works

1. Jarvis-HEP seeds the random stream one time from `Bounds.seed`.
2. For each point, the sampler draws one u-space vector, uniform in [0, 1] in each dimension.
3. The distribution of each variable changes the vector into physical values. See [Variables](../core/variables.md).
4. If `selection` rejects the point, the sampler drops it. The point still counts in `point_number`.
5. The sampler sends the points to Redis in groups of `EnvReqs.V2.batch_size`.

`Random` does not read the results. Independent draws make clumps and holes. This is normal. For an even cover with the same budget, use [Bridson](bridson.md).

## Minimal card

```yaml
Scan: {name: rnd}
EnvReqs: {}
Sampling:
  Method: Random
  Bounds:
    point_number: 20
    seed: 11
  Variables:
    - name: x
      distribution: {type: Flat, parameters: {min: 0.0, max: 5.0}}
    - name: y
      distribution: {type: Flat, parameters: {min: 0.0, max: 5.0}}
  LogLikelihood:
    - {name: LogL_Z, expression: z}
Operas:
  Modules:
    - name: Eggbox
      operator: jarvishep2.testing.eggbox.eggbox2d_numpy
      input:  [{name: x, expression: x}, {name: y, expression: y}]
      output: [{name: z, entry: z}]
```

## Keys

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `Bounds.point_number` | integer ≥ 1 | none | Yes | The number of draws. A point that `selection` rejects uses one draw |
| `Bounds.seed` | integer | `0` | No | The seed of the random stream. `0` is a real seed |

`Random` accepts only these two keys in `Bounds`. Another key stops the load. A missing `point_number` gives `JV2-MTH-020`.

Without `seed`, each run draws the same points. For independent runs, give each run a different seed.

!!! tip "TIP"
    Two cards with the same seed draw the same u-space points, also when their `selection` or workflow is different. Use this to compare two likelihoods on the same points.

## Checkpoint and resume

The checkpoint is `checkpoints/<scan>/Random/runtime.pickle`. It holds the number of draws, the state of the random generator and the unfinished points. A resumed run continues the same stream. The points after a resume are the same points that a run without a stop gives.

The UUID of each point comes from the seed and the point index. See [Checkpoint and Resume](../running/checkpoint.md).

## Reading the log

The sampler writes to `logs/<scan>/sampler.log`. At the start, it prints its settings:

```text
Random Sampler Settings ->
Field        | Value
------------ | ------------------
method       | Random
seed         | 11
variables    | 2 (x, y)
workers      | 2
resume       | no
point number | 20
```

During the draw, it prints the progress in parts per thousand:

```text
950‰ of 19/20 random candidates sampled in 00:00:00.005
```

At the end, it prints a summary:

```text
Random Sampler Summary ->
Field            | Value
---------------- | -----------------------
stop reason      | all samples evaluated
submitted        | 20
completed        | 20
failed           | 0
elapsed          | 00:00:02.157
points generated | 20
completed        | 20
failed           | 0
unfinished       | 0
```

- `points generated` is the number of points that passed `selection`. Without `selection`, it is equal to `point_number`.
- The first `completed` and `failed` rows count the points after the workflow. The second pair comes from the sampler and has the same meaning.
- `unfinished` is the number of points that did not complete. It is not 0 only after a stop.

## Summary

`Random` is the baseline method. It has one budget key and no geometry to set. A resume continues its random stream exactly.

| Field | Random |
| --- | --- |
| Proposes | Independent uniform draws in u-space |
| Uses feedback | No |
| Deterministic | Yes, for a given `seed` |
| Checkpoint | The number of draws, the random generator state and the unfinished points |
| Budget keys | `Bounds.point_number` |
| Related pages | [Bridson](bridson.md), [Grid](grid.md), [The Sampling Block](../core/samplers.md) |
