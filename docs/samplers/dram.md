---
page_type: sampler
applies_to: Jarvis-HEP 2.1.5
sources:
  - tex: 25-dram
  - cmd: Jarvis man sampler.DRAM --json
  - code: Jarvis-HEP/jarvishep2/sampling/dram.py
  - code: Jarvis-HEP/jarvishep2/sampling/Source/MCMC/dram_chain.py
---

# DRAM

`DRAM` is Delayed Rejection Adaptive Metropolis. It is [AMMCMC](ammcmc.md) with a second try. When the chain rejects a proposal, it does not stay at once. It proposes a second, smaller step from the same point. Use `DRAM` when the acceptance rate of `AMMCMC` is low, for example at the start of a scan or near sharp edges of the posterior.

## How it works

1. **Stage 1.** The chain proposes a step with the adapted proposal of `AMMCMC`, scaled by the first value of `dr_scale_factors`. The chain accepts or rejects it with the Metropolis rule.
2. **Stage 2.** If the chain rejects the stage 1 proposal, it proposes again from the same current point. The step is scaled by the second value of `dr_scale_factors`, 0.5 by default.
3. The chain accepts the stage 2 proposal with the delayed-rejection probability. This probability keeps the chain correct.
4. If the chain also rejects stage 2, it stays at its current point. The step counts one time in `num_iters`.

Each stage 2 proposal is one more evaluation. A `DRAM` scan makes more evaluations than an `AMMCMC` scan with the same `num_iters`.

The adaptation is the adaptation of [AMMCMC](ammcmc.md#how-it-works).

## Minimal card

```yaml
Scan: {name: dr}
EnvReqs: {}
Sampling:
  Method: DRAM
  Bounds:
    num_chains: 4
    num_iters: 300
    proposal_scale: 0.05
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

`DRAM` accepts all [AMMCMC keys](ammcmc.md#keys) and two more:

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `Bounds.dr_steps` | `1` or `2` | `2` | No | The number of stages, the first proposal included. With `1`, `DRAM` is `AMMCMC` |
| `Bounds.dr_scale_factors` | list of numbers > 0 | `[1.0, 0.5]` | No | The scale factor of the proposal at each stage |

The AMMCMC keys:

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `Bounds.num_chains` | integer ≥ 1 | none | Yes | The number of independent chains |
| `Bounds.num_iters` | integer ≥ 1 | none | Yes | The number of steps in each chain |
| `Bounds.proposal_scale` | number > 0, or list | none | Yes | The step width before the adaptation starts |
| `Bounds.adapt_enabled` | boolean | `true` | No | Turns the adaptation on or off |
| `Bounds.adapt_start_iter` | integer ≥ 1 | `100` | No | The first step that can use the learned covariance |
| `Bounds.adapt_window` | integer ≥ 1 | `25` | No | The number of accepted steps between two covariance updates |
| `Bounds.adapt_eps` | number ≥ 0 | `1e-6` | No | The value added to the diagonal |
| `Bounds.adapt_scale` | number > 0 | `2.38` | No | The overall scale of the adapted proposal |
| `Bounds.seed` | integer ≥ 0 | `0` | No | The master seed. `0` is a real seed |
| `Bounds.on_failure` | `reject` or `halt` | `reject` | No | What a failed evaluation does |

A key that is missing or not valid gives `JV2-SCH-001` and a code from `JV2-MTH-100` to `JV2-MTH-108`. A `dr_steps` of 3 or more stops the load: `DRAM` has only two stages.

## Checkpoint and resume

The checkpoint is `checkpoints/<scan>/DRAM/runtime.pickle`. It holds the state of each chain, its covariance and the stage of the proposal in the queue. A resume continues at the same stage. The rules are the rules of [ToyMCMC](toymcmc.md#checkpoint-and-resume).

## Reading the log

The settings add one row to the [AMMCMC](ammcmc.md#reading-the-log) settings:

```text
delayed-rejection stages  | 2
```

The summary adds the stage 2 count:

```text
DRAM Sampler Summary ->
Field                       | Value
--------------------------- | -------------------
stop reason                 | all chains finished
submitted                   | 1649
completed                   | 1649
failed                      | 0
elapsed                     | 00:00:04.576
proposed                    | 2214
accepted                    | 384
acceptance rate             | 0.1734
rejected outside the prior  | 565
failed evaluations          | 0
stage-2 accepted            | 198 / 1014
covariance updates          | 10
R-hat (logL)                | 4.1738
mean ESS (logL)             | 17.4
```

- `proposed` counts the proposals of both stages. In this example, 1200 are stage 1 and 1014 are stage 2.
- `stage-2 accepted` is the number of stage 2 proposals that the chains accepted, out of all stage 2 proposals.

If `stage-2 accepted` is near 0, the second stage costs evaluations and gives nothing. Then use [AMMCMC](ammcmc.md), or set a smaller second value in `dr_scale_factors`.

## Summary

`DRAM` adds a second, smaller try to each rejected `AMMCMC` step. This increases the acceptance rate, and each second try costs one evaluation.

| Field | DRAM |
| --- | --- |
| Proposes | An adapted Gaussian step, then a smaller step after a rejection |
| Uses feedback | Yes, the log L of each proposal and the chain history |
| Deterministic | Yes, for a given `seed`. Each chain has its own random stream |
| Checkpoint | The state, covariance and current stage of each chain |
| Budget keys | `Bounds.num_chains`, `Bounds.num_iters`, `Bounds.dr_steps` |
| Related pages | [AMMCMC](ammcmc.md), [ToyMCMC](toymcmc.md), [EnsembleMCMC](ensemblemcmc.md) |
