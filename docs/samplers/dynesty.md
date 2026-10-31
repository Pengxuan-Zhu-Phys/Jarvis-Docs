---
page_type: sampler
applies_to: Jarvis-HEP 2.1.2
sources:
  - tex: 31-dynesty
  - cmd: Jarvis man sampler.Dynesty --json
  - code: Jarvis-HEP/jarvishep2/sampling/dynesty_sampler.py
---

# Dynesty

`Dynesty` is dynamic nested sampling with the `DynamicNestedSampler` of the `dynesty` package. It first does a static run, then adds batches of live points where they help the posterior most. Use it when you need a well-resolved posterior and the evidence, and you can pay for more evaluations than [MultiNest](multinest.md).

`Dynesty` shares its runtime with `MultiNest`: the engine keys, the validation, the log format, the outputs and the resume. This page gives only the differences.

## How it works

The run has two phases:

1. **Initial phase.** A static run with `nlive_init` live points, as in [MultiNest](multinest.md#how-it-works). It stops at `dlogz_init`.
2. **Batch phase.** An importance function selects the likelihood range where more live points help most. A batch of `nlive_batch` new live points runs in this range only. Jarvis-HEP merges the batch into the run.
3. The batches continue until the stopping rule is met, or until a cap stops the run.

By default, the importance function gives 80% weight to the posterior and 20% to the evidence. The default stop is when the posterior holds max(*d*², 10000) effective samples. *d* is the number of variables.

!!! danger "WARNING"
    With the defaults, `Dynesty` adds batches until the posterior has 10000 effective samples. On the 2-variable eggbox, it was still adding batches after ten minutes. With an expensive likelihood, always set a cap: `maxbatch`, a smaller `n_effective`, or `maxcall`.

## Minimal card

```yaml
Scan: {name: dy}
EnvReqs: {}
Sampling:
  Method: Dynesty
  Bounds:
    nlive: 100
    dlogz_init: 0.5
    seed: 7
    run_nested:
      maxbatch: 2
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

The keys of [MultiNest](multinest.md#keys) apply: `nlive`, `seed`, the constructor keys and the maps `sampler` and `run_nested`. The stop of the initial phase is different:

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `Bounds.dlogz_init` | number | `Bounds.dlogz` | No | The stop of the initial phase |
| `Bounds.dlogz` | number | `0.5` | No | Used as `dlogz_init` when `dlogz_init` is not set |

A `dlogz` in `run_nested` also becomes `dlogz_init`. The log then gives `nested sampler: mapped run_nested.dlogz → dlogz_init (Dynamic)`. Thus `dlogz: 0.5` has the same meaning for both methods.

The keys of the two phases go in `Bounds.run_nested`. They are `dynesty` keys:

| Key | Default | Meaning |
| --- | --- | --- |
| `nlive_init` | `Bounds.nlive` | The live points of the initial phase |
| `maxiter_init`, `maxcall_init` | no limit | Caps on the initial phase only |
| `nlive_batch` | `Bounds.nlive` | The live points of each batch |
| `wt_kwargs` | `{pfrac: 0.8}` | The weight of the batches. `pfrac: 1.0` is posterior only. `0.0` is evidence only |
| `maxbatch` | no limit | The maximum number of batches |
| `n_effective` | max(*d*², 10000) | The effective posterior samples that stop the run |
| `use_stop` | `true` | Applies the stopping rule after each batch |
| `stop_kwargs` | `{pfrac: 1.0}` | The stopping rule |
| `maxcall`, `maxiter` | no limit | Caps on the full run |

`Method` alone selects the engine. To change between the static and the dynamic engine, change `Method`.

## Outputs

The outputs are the outputs of [MultiNest](multinest.md#outputs). The result file is `DATABASE/dynesty_result.csv`, with the same columns as `multinest_result.csv`.

## Checkpoint and resume

The checkpoint directory is `checkpoints/<scan>/Dynesty/`, with `nested_engine.pkl` and `state.pkl`. A resume continues in the same phase and batch. The rules are the rules of [MultiNest](multinest.md#checkpoint-and-resume).

## Reading the log

The log is the log of [MultiNest](multinest.md#reading-the-log), with `Dynesty` in place of `MultiNest`. The settings give `dynamic | yes`, and the engine line names the dynamic engine:

```text
Dynesty engine started fresh -> DynamicNestedSampler | nlive -> 100 | ndim -> 2 | bound -> multi | sample -> auto
```

The progress blocks of the batch phase add a `batch` line. The `loglstar` line gives the likelihood range of the batch:

```text
Dynesty Progress ->
	iter       -> 803
	batch      -> 2
	bound      -> 1
	nc         -> 1
	ncall      -> 7143
	eff(%)     ->  9.609
	loglstar   -> -1.544 < -0.001 < -1.037
	logz       -> -3.083 +/-  0.206
	dlogz      ->    nan >  0.010
```

The summary names a cap that you set:

```text
stop reason                 | engine returned (termination criterion not reported; configured budgets: maxbatch)
nlive                       | 100
iterations                  | 803
ncall                       | 5698
efficiency                  | 9.61 %
logZ                        | -3.0573 ± 0.1890
```

The true value for this eggbox is −3.055.

## Summary

`Dynesty` adds batches of live points after a static run. It puts the extra effort where the posterior is. Always cap the batch phase.

| Field | Dynesty |
| --- | --- |
| Proposes | A static run, then batches of live points in a selected likelihood range |
| Uses feedback | Yes, the log L of each point |
| Deterministic | Yes, for a given `seed` and number of workers |
| Checkpoint | The engine state in `nested_engine.pkl` and the sampler state in `state.pkl` |
| Budget keys | `Bounds.nlive`, `run_nested.maxbatch`, `run_nested.n_effective`, `run_nested.maxcall` |
| Related pages | [MultiNest](multinest.md), [Checkpoint and Resume](../running/checkpoint.md) |
