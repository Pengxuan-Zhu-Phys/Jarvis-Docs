---
page_type: sampler
applies_to: Jarvis-HEP 2.1.5
sources:
  - tex: 27-demcmc
  - cmd: Jarvis man sampler.DEMCMC --json
  - code: Jarvis-HEP/jarvishep2/sampling/demcmc.py
  - code: Jarvis-HEP/jarvishep2/sampling/Source/MCMC/engine_demcmc.py
---

# DEMCMC

`DEMCMC` is Differential Evolution MCMC. Each walker steps along the difference between two other walkers. When the walkers spread along a correlated direction, their differences point along that direction too. The proposal then learns the shape of the posterior with no covariance to estimate. Use it for a correlated posterior, also in more dimensions than [EnsembleMCMC](ensemblemcmc.md) handles well.

## How it works

The walkers are the chains. `num_chains` is the number of walkers. The walkers move in two halves, as in [EnsembleMCMC](ensemblemcmc.md#how-it-works).

1. Each walker starts at a uniform random point in u-space.
2. A walker *x* takes two different walkers *a* and *b* from the other half.
3. The proposal is *x* + γ (*a* − *b*) + a Gaussian noise of width `de_noise`.
4. If `de_crossover` is less than 1, each coordinate changes only with this probability. The other coordinates keep the value of *x*.
5. The walker accepts the proposal with the Metropolis rule.

With `de_gamma: 0`, γ is 2.38 / √(2*d*). *d* is the number of variables. This is the optimal value for a Gaussian posterior.

A proposal outside [0, 1], or a proposal that `selection` rejects, is rejected without an evaluation. When fewer than two partners are available, the walker makes a Gaussian step with the width `proposal_scale`.

Each half waits at a barrier for all its results. One slow evaluation makes the full half wait.

## Minimal card

```yaml
Scan: {name: de}
EnvReqs: {}
Sampling:
  Method: DEMCMC
  Bounds:
    num_chains: 8
    num_iters: 100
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
| `Bounds.num_chains` | integer ≥ 2 | none | Yes | The number of walkers. Each half needs at least two walkers for a difference |
| `Bounds.num_iters` | integer ≥ 1 | none | Yes | The number of steps of each walker |
| `Bounds.proposal_scale` | number > 0, or list | none | Yes | The Gaussian step width when fewer than two partners are available |
| `Bounds.de_gamma` | number ≥ 0 | `0` | No | The jump scale γ. `0` selects 2.38 / √(2*d*) |
| `Bounds.de_noise` | number ≥ 0 | `1e-3` | No | The width of the Gaussian noise in u-space |
| `Bounds.de_crossover` | number in [0, 1] | `1.0` | No | The probability that a coordinate changes |
| `Bounds.seed` | integer ≥ 0 | `0` | No | The master seed. `0` is a real seed |
| `Bounds.on_failure` | `reject` or `halt` | `reject` | No | What a failed evaluation does |

A key that is missing or not valid gives `JV2-SCH-001` and a code from `JV2-MTH-120` to `JV2-MTH-126`.

!!! tip "TIP"
    Use at least 2*d* walkers, and more for a difficult posterior. With too few walkers, the differences cover only a part of the directions.

## Checkpoint and resume

The checkpoint is `checkpoints/<scan>/DEMCMC/runtime.pickle`. The sampler saves it at the end of a round, when all walkers moved one time. A resume continues with the next round. The rules are the rules of [ToyMCMC](toymcmc.md#checkpoint-and-resume).

## Reading the log

The settings add three rows to the [ToyMCMC](toymcmc.md#reading-the-log) settings:

```text
DE gamma             | 0.0
DE noise             | 0.001
DE crossover         | 1.0
```

The line for each walker at the end:

```text
DEMCMC Chains -> steps -> 100..100 / 100 | accept rate -> 0: 0.17, 1: 0.22, 2: 0.14, 3: 0.21, 4: 0.07, 5: 0.08, 6: 0.07, 7: 0.03
```

The summary has the fields of [ToyMCMC](toymcmc.md#reading-the-log):

```text
proposed                    | 800
accepted                    | 99
acceptance rate             | 0.1237
rejected outside the prior  | 487
failed evaluations          | 0
R-hat (logL)                | 6.1273
mean ESS (logL)             | 6.1
```

A high count of `rejected outside the prior` means that the jumps leave the unit cube. On a posterior with many separate peaks, the differences between walkers on different peaks are large. This example shows the effect. For such a posterior, use [PTMCMC](ptmcmc.md) or a nested sampler. The outputs and the diagnostic files are the files of [ToyMCMC](toymcmc.md#outputs).

## Summary

`DEMCMC` takes its step directions from the differences between walkers. It learns correlations with no covariance matrix. Large jumps between separate peaks are often rejected.

| Field | DEMCMC |
| --- | --- |
| Proposes | A step along the difference of two walkers of the other half, plus noise |
| Uses feedback | Yes, the log L of each proposal and the positions of the other walkers |
| Deterministic | Yes, for a given `seed` |
| Checkpoint | The state of each walker, saved at a barrier |
| Budget keys | `Bounds.num_chains`, `Bounds.num_iters` |
| Related pages | [EnsembleMCMC](ensemblemcmc.md), [AMMCMC](ammcmc.md), [PTMCMC](ptmcmc.md) |
