---
page_type: sampler
applies_to: Jarvis-HEP 2.1.5
sources:
  - code: Jarvis-HEP/jarvishep2/sampling/mcmc_sampler.py
  - tex: 23-mcmc
  - cmd: Jarvis man sampler.MCMC --json
  - code: Jarvis-HEP/jarvishep2/sampling/mcmc.py
---

# MCMC

`MCMC` runs independent random-walk Metropolis chains. It uses the same algorithm and the same runtime as [ToyMCMC](toymcmc.md). Use `MCMC` in production cards, and use `ToyMCMC` to learn and test. The name in the card then tells the reader what the scan is for.

## How it works

The algorithm is the algorithm of [ToyMCMC](toymcmc.md#how-it-works):

1. Each chain starts at a uniform random point in u-space.
2. Each step proposes a Gaussian step with the width `proposal_scale`.
3. A proposal outside [0, 1], or a proposal that `selection` rejects, is rejected without an evaluation.
4. The chain accepts an evaluated proposal with the Metropolis probability.

With the same card and the same `seed`, `MCMC` and `ToyMCMC` give the same chains. Only these items are different:

- The method name in the log.
- The checkpoint directory, `checkpoints/<scan>/MCMC/`.
- The UUIDs of the points. The method name is part of each UUID.
- The validation codes.

## Minimal card

```yaml
Scan: {name: mc}
EnvReqs: {}
Sampling:
  Method: MCMC
  Bounds:
    num_chains: 4
    num_iters: 200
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

The keys are the keys of [ToyMCMC](toymcmc.md#keys).

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `Bounds.num_chains` | integer ≥ 1 | none | Yes | The number of independent chains |
| `Bounds.num_iters` | integer ≥ 1 | none | Yes | The number of steps in each chain |
| `Bounds.proposal_scale` | number > 0, or list | none | Yes | The step width in u-space. One value, or one value for each chain |
| `Bounds.seed` | integer ≥ 0 | `0` | No | The master seed. `0` is a real seed |
| `Bounds.on_failure` | `reject` or `halt` | `reject` | No | What a failed evaluation does |

A key that is missing or not valid gives `JV2-SCH-001` and also a code for the key:

- A missing `Bounds` block: `JV2-MTH-080`.
- `num_chains`: `JV2-MTH-081`. `num_iters`: `JV2-MTH-082`.
- `proposal_scale`: `JV2-MTH-083`, or `JV2-MTH-085` for a list of the wrong length.
- A negative `seed`: `JV2-MTH-086`.

## Checkpoint and resume

The checkpoint is `checkpoints/<scan>/MCMC/runtime.pickle`. The rules are the rules of [ToyMCMC](toymcmc.md#checkpoint-and-resume). A `ToyMCMC` checkpoint does not resume an `MCMC` scan.

## Reading the log

The log fields are the fields of [ToyMCMC](toymcmc.md#reading-the-log), with the label `MCMC`. The minimal card gives this summary:

```text
MCMC Sampler Summary ->
Field                       | Value
--------------------------- | -------------------
stop reason                 | all chains finished
submitted                   | 656
completed                   | 656
failed                      | 0
elapsed                     | 00:00:03.187
proposed                    | 800
accepted                    | 209
acceptance rate             | 0.2612
rejected outside the prior  | 144
failed evaluations          | 0
R-hat (logL)                | 3.1653
mean ESS (logL)             | 20.5
```

The diagnostic files are `DATABASE/sampler_summary.json` and `DATABASE/chain_history.csv`, as for [ToyMCMC](toymcmc.md#outputs). See [Reading the log](toymcmc.md#reading-the-log) for the 256-event limit on R-hat and ESS.

## Summary

`MCMC` is `ToyMCMC` with a production name. For a posterior with correlated parameters, use [AMMCMC](ammcmc.md) or [EnsembleMCMC](ensemblemcmc.md). For a posterior with separate peaks, use [PTMCMC](ptmcmc.md) or a nested sampler.

| Field | MCMC |
| --- | --- |
| Proposes | A Gaussian step from the current point of each chain, in u-space |
| Uses feedback | Yes, the log L of each proposal |
| Deterministic | Yes, for a given `seed`. Each chain has its own random stream |
| Checkpoint | The position, counters and random state of each chain, and the proposals in progress |
| Budget keys | `Bounds.num_chains`, `Bounds.num_iters` |
| Related pages | [ToyMCMC](toymcmc.md), [AMMCMC](ammcmc.md), [DRAM](dram.md) |
