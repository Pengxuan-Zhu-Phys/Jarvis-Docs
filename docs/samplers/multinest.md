---
page_type: sampler
applies_to: Jarvis-HEP 2.1.5
sources:
  - tex: 30-multinest
  - cmd: Jarvis man sampler.MultiNest --json
  - code: Jarvis-HEP/jarvishep2/sampling/multinest_sampler.py
  - code: Jarvis-HEP/jarvishep2/sampling/dynesty_sampler.py
---

# MultiNest

`MultiNest` is static nested sampling. It gives the Bayesian evidence log *Z* and a weighted posterior in one run. Use it when you need the evidence, for example to compare two models, or when the posterior has separate peaks. This page also gives the runtime that `MultiNest` and [Dynesty](dynesty.md) share.

!!! note "NOTE"
    `MultiNest` in Jarvis-HEP is not the Fortran MultiNest library and not `pymultinest`. It is the static `NestedSampler` of the `dynesty` package, with the ellipsoid bound of Feroz and Hobson. `dynesty` is installed with Jarvis-HEP. You do not need another library.

## How it works

1. The engine draws `nlive` live points from the prior, in u-space.
2. It removes the live point with the lowest likelihood. This point is now a dead point.
3. It draws a new point from the prior, with a likelihood higher than the dead point. The bound decides where it draws. The default bound is a union of ellipsoids around the live points.
4. Each dead point adds its likelihood × its prior volume to the evidence.
5. The engine stops when the evidence that is still missing is less than `dlogz`, in log *Z*. The remaining live points then go into the evidence and the posterior.

The engine runs in the control process. It decides which point to remove and where to draw next. Only the likelihood evaluations go to the workers. The engine waits for each group of results before its next decision. More workers make each group faster, but the number of decisions stays the same.

A point with no likelihood value is a failed point: the database records it as `Failed`. The engine uses log *L* = −10³⁰⁰ for it, and the scan continues.

## Minimal card

```yaml
Scan: {name: mn}
EnvReqs: {}
Sampling:
  Method: MultiNest
  Bounds:
    nlive: 100
    dlogz: 0.5
    seed: 7
  Variables:
    - name: x
      distribution: {type: Flat, parameters: {min: 0.0, max: 5.0}}
    - name: y
      distribution: {type: Flat, parameters: {min: 0.0, max: 5.0}}
  LogLikelihood:
    - {name: LogL_Z, expression: "LogGauss(z, 100, 10)"}
Operas:
  Modules:
    - name: Eggbox
      operator: jarvishep2.testing.eggbox.eggbox2d_numpy
      input:  [{name: x, expression: x}, {name: y, expression: y}]
      output: [{name: z, entry: z}]
```

## Keys

Set these three keys on each nested card:

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `Bounds.nlive` | integer ≥ 2 | `100` | No | The number of live points. This is the main control of cost and resolution |
| `Bounds.dlogz` | number | `0.5` | No | The stop: the evidence that can still be missing, in log *Z* |
| `Bounds.seed` | integer ≥ 0 | `0` | No | The seed of the engine. `0` is a real seed |

Start with `nlive` from 100 to 500. Use 500 to 2000 for a production evidence. The `dlogz` values:

| `dlogz` | Use for |
| --- | --- |
| `1.0` | A quick look: the posterior shape and a rough evidence |
| `0.5` | The default. Exploratory work |
| `0.1` | An evidence for publication |
| `0.01` | A close comparison of two models |

### Engine keys

All other keys are arguments of `dynesty`, with their official names. Put the constructor arguments in `Bounds.sampler`. Put the arguments of `run_nested` in `Bounds.run_nested`:

```yaml
Bounds:
  nlive: 400
  dlogz: 0.1
  sampler:
    bound: multi       # none | single | multi | balls | cubes
    sample: auto       # auto | unif | rwalk | slice | rslice | hslice
  run_nested:
    maxcall: 100000    # cap on the evaluations
    maxiter: 50000     # cap on the iterations
```

- `bound` is the region for new points. `multi`, the default, is the correct first choice. `single` is one ellipsoid, for a simple posterior with one peak.
- `sample` is how the engine draws in the region. `rwalk` and the `slice` methods are better in many dimensions.
- `maxcall` and `maxiter` are caps on the budget, in addition to the `dlogz` stop.

You can also write the constructor keys directly under `Bounds`, for example `Bounds.bound: multi`. These keys are `bound`, `sample`, `enlarge`, `bootstrap`, `walks`, `facc`, `slices`, `update_interval`, `queue_size`, `periodic`, `reflective`, `ncdim`, `blob`, `save_evaluation_history` and `history_filename`. Their meaning is in the `dynesty` documentation. For the full list, run `Jarvis man sampler.MultiNest`.

!!! warning "CAUTION"
    Jarvis-HEP does not check the keys in `sampler` and `run_nested`. It drops a misspelled key, and the scan runs without that setting. The only sign is a line at the start of `sampler.log`, for example `nested sampler: ignoring unknown constructor key 'foo_bar'`. Read the first screen of each nested run.

### Validation codes

| Code | Cause | Correction |
| --- | --- | --- |
| `JV2-BND-001` | An unknown key at the top of `Bounds`. It comes with `JV2-SCH-001` | Correct the key, or move it into `sampler` or `run_nested` |
| `JV2-BND-010` | `nlive` is not an integer ≥ 2 | Set an integer ≥ 2 |
| `JV2-BND-013` | `dlogz` or `dlogz_init` is not a number | Correct the value |
| `JV2-BND-020` | `run_nested` is not a mapping | Write it as a mapping |
| `JV2-BND-021` | `checkpoint_file`, `checkpoint_every` or `resume` in `run_nested` | Remove it. Jarvis-HEP controls the checkpoint |
| `JV2-BND-030` | `sampler` is not a mapping | Write it as a mapping |
| `JV2-BND-031` | `loglikelihood`, `prior_transform`, `ndim`, `pool` or `rstate` in `sampler` | Remove it. Jarvis-HEP supplies these |

## Outputs

A nested run writes these files in addition to the normal database:

- `DATABASE/samples.csv`: each likelihood evaluation, one row for each point, with the physical values.
- `DATABASE/multinest_result.csv`: the weighted posterior. One row for each dead point, and one row for each live point at the end.
- `DATABASE/sampler_summary.json`: `logz`, `logzerr`, `ncall`, `niter`, `eff`, `nlive` and the path of the result file.

To use the posterior, read `multinest_result.csv` and weight each row by exp(`log_weight`). The parameter columns of this file hold u-space values. For the physical values, join the rows on `uuid` with `samples.csv`. Jarvis-PLOT draws the diagnostic figure `dynesty_runplot` from the result file.

## Checkpoint and resume

The checkpoint directory is `checkpoints/<scan>/MultiNest/`. It holds two files:

- `runtime.pickle`: the state of the engine and of the Jarvis-HEP sampler. A resume reads this file. Jarvis-HEP saves it at each `EnvReqs.V2.checkpoint.heartbeat`, by default each 30 seconds, and at the end.
- `nested_engine.pkl`: a copy of the engine for other programs. A resume does not read it.

A stop with **Ctrl+C** keeps the last save. The summary gives `stop reason | interrupted (continue with --resume)`, and the command exits with code 130. Continue with:

```bash
Jarvis run scan.yaml --resume
```

The engine continues from the last save with the same live points, bound and random stream. The points after that save run again with the same UUIDs. See [Checkpoint and Resume](../running/checkpoint.md).

## Reading the log

At the start, `logs/<scan>/sampler.log` gives the settings and the engine:

```text
MultiNest Sampler Settings ->
Field             | Value
----------------- | ---------------------------------------------------
method            | MultiNest
seed              | 7
variables         | 2 (x, y)
workers           | 2
resume            | no
nlive             | 100
dlogz             | 0.5
dynamic           | no
engine checkpoint | /home/you/project/checkpoints/mn/MultiNest/nested_engine.pkl
```

```text
MultiNest engine started fresh -> NestedSampler | nlive -> 100 | ndim -> 2 | bound -> multi | sample -> auto
```

During the run, the engine writes a progress block. Each 100th block also goes to the screen:

```text
MultiNest Progress ->
	iter       -> 401
	add_live   -> +100
	bound      -> 6
	nc         -> 1
	ncall      -> 4331
	eff(%)     -> 11.841
	loglstar   ->   -inf < -0.000 <    inf
	logz       -> -3.074 +/-  0.136
	dlogz      ->  0.004 >  0.500
```

- `iter`: the number of dead points.
- `bound`: the number of times the engine built the bound again.
- `ncall`: the number of likelihood evaluations.
- `eff(%)`: `iter` / `ncall`, in percent.
- `logz`: the current evidence and its uncertainty.
- `dlogz`: the evidence that can still be missing, and your stop value.
- `add_live`: only at the end. The engine adds the remaining live points.

If `eff(%)` falls to a few percent while `bound` increases, the ellipsoids do not fit the likelihood. Try `sample: rwalk` or `sample: rslice`, or use more live points.

The summary at the end:

```text
MultiNest Sampler Summary ->
Field                       | Value
--------------------------- | ---------------------------------------------
stop reason                 | engine returned (termination criterion not reported)
elapsed                     | 00:00:22.816
nlive                       | 100
iterations                  | 401
ncall                       | 4231
efficiency                  | 11.84 %
logZ                        | -3.0743 ± 0.2633
```

`logZ` is the evidence with its uncertainty. The true value for this eggbox is −3.055. `stop reason` is `engine returned` when the run ends normally. The engine does not tell if `dlogz` or a cap stopped it. Read the `dlogz` of the last progress block before the `add_live` blocks. At or below your value, the `dlogz` stop fired. Above it, a cap fired.

## Summary

`MultiNest` is the static nested sampler. A fixed set of live points climbs the likelihood until the missing evidence is less than `dlogz`. It is the method that gives log *Z* together with the posterior.

| Field | MultiNest |
| --- | --- |
| Proposes | New live points inside a bound around the current live points |
| Uses feedback | Yes, the log L of each point |
| Deterministic | Yes, for a given `seed` and number of workers |
| Checkpoint | The engine state and the sampler state in `runtime.pickle` |
| Budget keys | `Bounds.nlive`, `Bounds.dlogz`, `run_nested.maxcall`, `run_nested.maxiter` |
| Related pages | [Dynesty](dynesty.md), [PTMCMC](ptmcmc.md), [Checkpoint and Resume](../running/checkpoint.md) |
