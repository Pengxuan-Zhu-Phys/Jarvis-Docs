---
page_type: sampler
applies_to: Jarvis-HEP 2.1.5
sources:
  - tex: 24-ammcmc
  - cmd: Jarvis man sampler.AMMCMC --json
  - code: Jarvis-HEP/jarvishep2/sampling/ammcmc.py
  - code: Jarvis-HEP/jarvishep2/sampling/Source/MCMC/ammcmc_chain.py
---

# AMMCMC

`AMMCMC` runs independent Adaptive Metropolis chains. Each chain learns the shape of the posterior from its own history and changes its proposal to match. Use it when the parameters are correlated, for example along a narrow diagonal valley. A random walk with the same step in each direction moves slowly in such a valley.

## How it works

`AMMCMC` uses the runtime of [ToyMCMC](toymcmc.md#how-it-works): independent chains, one proposal in the queue for each chain, and the Metropolis rule. Only the proposal is different.

1. Before step `adapt_start_iter`, the proposal is a Gaussian step with the width `proposal_scale` in each dimension.
2. From step `adapt_start_iter`, the chain uses the covariance of its recent states. The recent states are the last max(256, 8 × `adapt_window`) states, rejected steps included.
3. The proposal covariance is this covariance × `adapt_scale`² / *d*, plus `adapt_eps` on the diagonal. *d* is the number of variables.
4. The chain calculates the covariance again after each `adapt_window` accepted steps.

The value 2.38² / *d* is the optimal scale for a Gaussian posterior. Keep the default `adapt_scale` unless the acceptance rate is far from 0.2 to 0.3.

Each chain adapts on its own. The chains do not share their covariance.

## Minimal card

```yaml
Scan: {name: am}
EnvReqs: {}
Sampling:
  Method: AMMCMC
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

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `Bounds.num_chains` | integer ≥ 1 | none | Yes | The number of independent chains |
| `Bounds.num_iters` | integer ≥ 1 | none | Yes | The number of steps in each chain |
| `Bounds.proposal_scale` | number > 0, or list | none | Yes | The step width before the adaptation starts. One value, or one value for each chain |
| `Bounds.adapt_enabled` | boolean | `true` | No | Turns the adaptation on or off. With `false`, `AMMCMC` is a random walk |
| `Bounds.adapt_start_iter` | integer ≥ 1 | `100` | No | The first step that can use the learned covariance |
| `Bounds.adapt_window` | integer ≥ 1 | `25` | No | The number of accepted steps between two covariance updates |
| `Bounds.adapt_eps` | number ≥ 0 | `1e-6` | No | The value added to the diagonal. It keeps the covariance positive |
| `Bounds.adapt_scale` | number > 0 | `2.38` | No | The overall scale of the adapted proposal |
| `Bounds.seed` | integer ≥ 0 | `0` | No | The master seed. `0` is a real seed |
| `Bounds.on_failure` | `reject` or `halt` | `reject` | No | What a failed evaluation does |

A key that is missing or not valid gives `JV2-SCH-001` and a code from `JV2-MTH-090` to `JV2-MTH-098`. Use `Jarvis man --code <code>` to read the explanation.

Write `adapt_scale` and `adapt_eps` as decimal numbers, for example `2.0`, not `2`.

!!! tip "TIP"
    Set `adapt_start_iter` to about 10% of `num_iters`. If adaptation starts too early, the chain learns the covariance of its burn-in path, not of the posterior.

## Checkpoint and resume

The checkpoint is `checkpoints/<scan>/AMMCMC/runtime.pickle`. It holds the state of each chain, its recent history and its current covariance. A resume continues with the learned covariance. The rules are the rules of [ToyMCMC](toymcmc.md#checkpoint-and-resume).

## Reading the log

The settings add three rows to the [ToyMCMC](toymcmc.md#reading-the-log) settings:

```text
adaptation                | on
adaptation starts at step | 100
adaptation window         | 25
```

The line for each chain at the end adds the number of covariance updates:

```text
AMMCMC Chains -> steps -> 300..300 / 300 | accept rate -> 0: 0.24, 1: 0.23, 2: 0.06, 3: 0.11 | covariance updates -> 5
```

The summary adds the same field:

```text
AMMCMC Sampler Summary ->
Field                       | Value
--------------------------- | -------------------
stop reason                 | all chains finished
submitted                   | 883
completed                   | 883
failed                      | 0
elapsed                     | 00:00:03.505
proposed                    | 1200
accepted                    | 192
acceptance rate             | 0.1600
rejected outside the prior  | 317
failed evaluations          | 0
covariance updates          | 5
R-hat (logL)                | 1.6148
mean ESS (logL)             | 10.5
```

If `covariance updates` is 0, the chains did not adapt. Then make `adapt_start_iter` smaller or `num_iters` larger. The outputs and the diagnostic files are the files of [ToyMCMC](toymcmc.md#outputs).

## Summary

`AMMCMC` is a random walk that learns the covariance of the posterior. It helps with correlated parameters. It does not help with separate peaks.

| Field | AMMCMC |
| --- | --- |
| Proposes | A Gaussian step with the learned covariance of each chain, in u-space |
| Uses feedback | Yes, the log L of each proposal and the chain history |
| Deterministic | Yes, for a given `seed`. Each chain has its own random stream |
| Checkpoint | The state, recent history and covariance of each chain |
| Budget keys | `Bounds.num_chains`, `Bounds.num_iters` |
| Related pages | [ToyMCMC](toymcmc.md), [DRAM](dram.md), [EnsembleMCMC](ensemblemcmc.md) |
