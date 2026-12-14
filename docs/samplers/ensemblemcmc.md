---
page_type: sampler
applies_to: Jarvis-HEP 2.1.5
sources:
  - tex: 26-ensemble-mcmc
  - cmd: Jarvis man sampler.EnsembleMCMC --json
  - code: Jarvis-HEP/jarvishep2/sampling/ensemble_mcmc.py
  - code: Jarvis-HEP/jarvishep2/sampling/Source/MCMC/engine_ensemble.py
---

# EnsembleMCMC

`EnsembleMCMC` moves a group of walkers together with the stretch move of Goodman and Weare. This is the algorithm of the `emcee` package. Each walker uses the positions of the other walkers to make its step. The method is affine invariant: a correlated or stretched posterior is as easy as a round one, and you do not set a step width. Use it for a smooth posterior with correlated parameters and no separate peaks.

## How it works

The walkers are the chains. `num_chains` is the number of walkers.

1. Each walker starts at a uniform random point in u-space.
2. The walkers are in two halves. The first half moves while the second half stays. Then the second half moves.
3. A walker *x* takes a random partner *y* from the other half. It draws a stretch factor *z* between 1/*a* and *a*, with *a* = `stretch_a`. The proposal is *y* + *z* (*x* − *y*).
4. The walker accepts the proposal with the probability min(1, *z*^(*d*−1) × *L*′ / *L*). Here *d* is the number of variables.

A proposal outside [0, 1], or a proposal that `selection` rejects, is rejected without an evaluation.

The methods with coupled chains wait at a barrier. All proposals of one half go to the queue together. The next half starts only when all their results return. One slow evaluation makes the full half wait. Use a number of walkers that is a multiple of the number of workers.

`proposal_scale` is used only when no partner is available. Then the walker makes a Gaussian step with this width.

## Minimal card

```yaml
Scan: {name: ens}
EnvReqs: {}
Sampling:
  Method: EnsembleMCMC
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
| `Bounds.num_chains` | integer ≥ 2 | none | Yes | The number of walkers. Use an even number |
| `Bounds.num_iters` | integer ≥ 1 | none | Yes | The number of steps of each walker |
| `Bounds.proposal_scale` | number > 0, or list | none | Yes | The Gaussian step width when no partner is available |
| `Bounds.stretch_a` | number > 1 | `2.0` | No | The stretch scale *a*. A larger value gives longer steps and a lower acceptance rate |
| `Bounds.seed` | integer ≥ 0 | `0` | No | The master seed. `0` is a real seed |
| `Bounds.on_failure` | `reject` or `halt` | `reject` | No | What a failed evaluation does |

A key that is missing or not valid gives `JV2-SCH-001` and a code from `JV2-MTH-110` to `JV2-MTH-116`. A `num_chains` of 1 gives `JV2-MTH-111`.

!!! tip "TIP"
    Use at least two walkers for each variable, and more for a difficult posterior. Few walkers in many dimensions move slowly.

## Checkpoint and resume

The checkpoint is `checkpoints/<scan>/EnsembleMCMC/runtime.pickle`. The sampler saves it at the end of a round, when all walkers moved one time. A resume continues with the next round. The rules are the rules of [ToyMCMC](toymcmc.md#checkpoint-and-resume).

## Reading the log

The settings add one row to the [ToyMCMC](toymcmc.md#reading-the-log) settings:

```text
stretch a            | 2.0
```

The line for each walker at the end:

```text
EnsembleMCMC Chains -> steps -> 100..100 / 100 | accept rate -> 0: 0.25, 1: 0.22, 2: 0.03, 3: 0.02, 4: 0.20, 5: 0.16, 6: 0.03, 7: 0.28
```

The summary has the fields of [ToyMCMC](toymcmc.md#reading-the-log):

```text
proposed                    | 800
accepted                    | 119
acceptance rate             | 0.1487
rejected outside the prior  | 291
failed evaluations          | 0
R-hat (logL)                | 1.1973
mean ESS (logL)             | 9.1
```

A walker with an acceptance rate near 0 is caught at a low peak or near an edge. In this example, the eggbox has many peaks, and some walkers stay at one peak. The outputs and the diagnostic files are the files of [ToyMCMC](toymcmc.md#outputs).

## Summary

`EnsembleMCMC` needs no step width. It adapts to correlations through the positions of the walkers. It does not help with separate peaks, and each half waits for its slowest point.

| Field | EnsembleMCMC |
| --- | --- |
| Proposes | A stretch move toward or away from a walker of the other half |
| Uses feedback | Yes, the log L of each proposal and the positions of the other walkers |
| Deterministic | Yes, for a given `seed` |
| Checkpoint | The state of each walker, saved at a barrier |
| Budget keys | `Bounds.num_chains`, `Bounds.num_iters` |
| Related pages | [DEMCMC](demcmc.md), [PTEnsemble](ptensemble.md), [AMMCMC](ammcmc.md) |
