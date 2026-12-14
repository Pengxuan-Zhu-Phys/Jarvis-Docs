---
page_type: sampler
applies_to: Jarvis-HEP 2.1.5
sources:
  - tex: 21-adaptive-levelset
  - cmd: Jarvis man sampler.AdaptiveBridson --json
  - code: Jarvis-HEP/jarvishep2/sampling/adaptive_bridson.py
---

# AdaptiveBridson

`AdaptiveBridson` traces one contour: the surface where a target expression of your observables is equal to a value. Examples are a 95% CL contour, an exclusion edge and a relic-density band. It reads its own results and puts more points near the contour in each generation. Use it when you need the boundary, not the full space. It is not a posterior sampler and gives no evidence.

## How it works

All geometry is in u-space. The physical values are used only to run the workflow.

1. **Generation 0.** A [Bridson](bridson.md) fill with spacing `initial_radius` covers the unit cube. In 5 dimensions, a Sobol fill replaces it.
2. **Classify.** For each evaluated point, *f* is the value of `target_expression` and *T* is `target_value`. A point is *core* if |*f* − *T*| ≤ `core_half_width`. A point is *frontier* if it is not core and |*f* − *T*| ≤ `outer_half_width`.
3. **Fill at the same scale.** The sampler adds points at the current spacing *r*. It puts points on the edges that cross *T* and grows the open ends of the contour. It also connects cores and fills around them. It repeats this fill while the trace improves.
4. **Stop or refine.** When the fill stops improving for `quiet_fill_passes` passes, the sampler checks the cores. If the band near the best point is thin enough, the trace is converged. If not, *r* becomes *r* × `refinement_factor` and step 3 repeats.

Each fill pass sends a group of points and waits for all their results. A slow calculator makes each pass slow.

A failed point gives no value of *f*. A region where the calculator always fails looks like empty space to the sampler.

`AdaptiveBridson` accepts 2 to 5 variables.

## Minimal card

```yaml
Scan: {name: abr}
EnvReqs: {}
Sampling:
  Method: AdaptiveBridson
  Variables:
    - name: x
      distribution: {type: Flat, parameters: {min: 0.0, max: 1.0}}
    - name: y
      distribution: {type: Flat, parameters: {min: 0.0, max: 1.0}}
  LogLikelihood:
    - {name: LogL_Z, expression: z}
  Bounds:
    target_expression: "x**2 + y**2"
    target_value: 0.25
    min_radius: 0.02
    seed: 7
Operas:
  Modules:
    - name: Eggbox
      operator: jarvishep2.testing.eggbox.eggbox2d_numpy
      input:  [{name: x, expression: x}, {name: y, expression: y}]
      output: [{name: z, entry: z}]
```

## Keys

All keys are directly under `Bounds`. Start with the first four keys. The defaults of the other keys are correct for most cards.

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `target_expression` | expression | none | Yes | *f*. An expression over the observables, including the likelihood terms |
| `target_value` | number | none | Yes | *T*, the level of the contour |
| `outer_half_width` | number | `0.02` | No | The discovery band: \|*f* − *T*\| ≤ this value |
| `min_radius` | number | `0.005` | No | The smallest spacing in u-space. It cannot be larger than `initial_radius` |
| `initial_radius` | number | `0.10` | No | The spacing of generation 0, and the first *r* |
| `refinement_factor` | number | `0.5` | No | The factor that makes *r* smaller after each generation |
| `max_generations` | integer | `16` | No | The maximum number of refinements |
| `max_points` | integer | `50000` | No | The maximum number of points |
| `max_new_per_generation` | integer | `4000` | No | The maximum number of new points in one fill pass |
| `k_ref` | integer | `30` | No | The candidates around each fill center |
| `bridge_gaps` | boolean | `true` | No | Connects cores with gaps between them |
| `bridge_span_factor` | number | `2.5` | No | The longest connection, as a multiple of *r* |
| `neighbor_graph` | string | `auto` | No | `delaunay`, `knn` or `auto` (Delaunay for 2 or 3 variables) |
| `knn_k` | integer | 4 × dimension | No | The number of neighbors for `knn` |
| `seed` | integer | `0` | No | The seed of all draws. `0` is a real seed |
| `max_worker` | integer | `EnvReqs.V2.workers` | No | The maximum number of points in the queue |

Advanced keys:

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `core_half_width` | number | `outer_half_width` / 8 | No | The core band |
| `threshold` | number | `core_half_width` | No | The band width near the best point that stops the trace |
| `final_half_width` | number | off | No | A narrower band. At least one point must be in it to stop |
| `radius_shrink_mode` | string | `on_coverage` | No | `on_coverage` or `every_generation` |
| `outer_shrink_factor` | number | `0.7` | No | Makes the discovery band smaller when the contour is well sampled |
| `core_spacing_factor` | number | `2.0` | No | The largest gap between cores, as a multiple of *r* |
| `min_cores_for_coverage` | integer | `4` | No | The minimum number of cores before *r* gets smaller |
| `quiet_fill_passes` | integer | `3` | No | The passes without progress before a scale is complete |
| `max_fill_passes` | integer | `max(64, 4 × max_generations)` | No | The maximum passes at one scale |
| `endpoint_stall_passes` | integer | `12` | No | The passes before an open end of the contour stops |
| `endpoint_omni_probes` | integer | `max(16, 4 × dimension)` | No | The directions tried around each open end |
| `slice_pairs` | list | all pairs | No | For 4 or more variables: the 2-D projections in `levelset.json` |

A missing `target_expression` gives `JV2-MTH-041`. A missing `target_value` gives `JV2-MTH-042`. A misspelled key stops the load.

!!! tip "TIP"
    `min_radius` is a limit, not a target. The trace also stops when `max_generations` or `max_points` is reached. A smaller `min_radius` does not always give a thinner contour.

One scan traces one contour. For a second level, run a second scan. You can give the first results to it with [CSV](csv.md).

## Checkpoint and resume

The checkpoint is `checkpoints/<scan>/AdaptiveBridson/runtime.pickle`. The sampler saves it at the end of a fill pass. It holds each evaluated point and its *f*, the cores, *r*, the generation, the fill pass and the pending UUIDs. A resume continues at the same scale and the same pass. The draws are fixed for each generation and pass, so a resumed scan proposes the same points. See [Checkpoint and Resume](../running/checkpoint.md).

## Reading the log

The sampler writes a large log to `logs/<scan>/sampler.log`. At the start, it prints the settings:

```text
AdaptiveBridson Sampler Settings ->
Field                   | Value
----------------------- | ------------------
method                  | AdaptiveBridson
seed                    | 7
variables               | 2 (x, y)
workers                 | 4
resume                  | no
target                  | x**2 + y**2 = 0.25
initial radius          | 0.1
min radius              | 0.02
outer / core half-width | 0.02 / 0.0025
radius shrink           | on_coverage
max generations         | 16
max points              | 50000
```

After each fill pass, it prints a band check. These lines are the most useful:

```text
AdaptiveBridson band check gen=0 fill_pass=0  (gen = r_g shrink count; fill_pass = same-r_g densify)
    best index / f         -> 35 / 0.243153
    t_min / t_max / Δ      -> 0.113212 / 0.434879 / 0.321667  (threshold=0.0025, band_ok=no)
    cores / frontier / all -> 0 / 4 / 92
    coverage OK            -> no  (components=0, NN gap n/a / limit 0.2, min_cores=4)
    points / r_g / refines -> 92 / 0.1 / 0
```

- `best index / f`: the point with *f* nearest to *T*.
- `t_min / t_max / Δ`: the range of *f* near the best point. The trace converges when Δ is less than `threshold`.
- `cores / frontier / all`: the number of points in each band.
- `points / r_g / refines`: the total points, the current spacing *r* and the number of refinements.

The summary at the end:

```text
AdaptiveBridson Sampler Summary ->
Field                   | Value
----------------------- | --------------------------------
stop reason             | no refinement candidates
submitted               | 307
completed               | 307
failed                  | 0
elapsed                 | 00:00:48.451
converged               | no
generations             | 3
unique points evaluated | 307
control points          | 5
final radius            | 0.02
cores                   | 5
final points            | 5
final half-width        | 0.0025 (= core)
band                    | 0.216914 .. 0.27226 (Δ = 0.0553463)
```

Read `converged` and `stop reason` first. `converged: no` means that the trace stopped before the band was thin enough. The stop reasons:

- `converged`: the band near the best point is thinner than `threshold`.
- `max_generations`: the trace reached `max_generations`.
- `max_points`: the trace reached `max_points`.
- `no_refinement_candidates`: no new point fits at the current spacing. In this example, `min_radius` stops the refinement. Make `min_radius` smaller, or make `outer_half_width` larger.

## Outputs

The scan writes the normal database and also `outputs/<scan>/levelset.json`. This file holds:

- The algorithm name `outer_core_root_correction_bridson`, the dimension, the target and the bands.
- The final *r*, `t_min`, `t_max`, `converged`, `contour_status` and `stop_reason`.
- The points of the trace in u-space and in physical values, with their *f*.
- For 2 variables, the contour as lines. For 4 or more variables, a point cloud with 2-D projections.

For 2 variables, Jarvis-HEP draws the contour over the points in `images/<scan>/`.

## Summary

`AdaptiveBridson` is the one method that reacts to its results in each generation. It spends its budget on one contour, not on the full space.

| Field | AdaptiveBridson |
| --- | --- |
| Proposes | A Bridson fill, then points near the contour at a spacing that gets smaller |
| Uses feedback | Yes, the value of `target_expression` for each point |
| Deterministic | Yes, for a given `seed` |
| Checkpoint | All evaluated points, the cores, the spacing and the generation |
| Budget keys | `max_points`, `max_generations`, `min_radius` |
| Related pages | [Bridson](bridson.md), [CSV](csv.md), [Expressions and Tokens](../core/symbol.md) |
