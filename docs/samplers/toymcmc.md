---
page_type: sampler
applies_to: Jarvis-HEP 2.1.5
sources:
  - code: Jarvis-HEP/jarvishep2/sampling/Source/MCMC/chain_history.py
  - tex: 22-toymcmc
  - cmd: Jarvis man sampler.ToyMCMC --json
  - cmd: Jarvis man sampler.mcmc-runtime
  - code: Jarvis-HEP/jarvishep2/sampling/mcmc_sampler.py
  - code: Jarvis-HEP/jarvishep2/sampling/toymcmc.py
---

# ToyMCMC

`ToyMCMC` runs independent random-walk Metropolis chains. It is the simplest method of the MCMC family. Use it to learn the MCMC runtime, to test a likelihood, and as a reference for the other chain methods. This page also gives the runtime that all MCMC methods share: the outputs, the checkpoint, the log and the diagnostics.

## How it works

All moves are in u-space, the unit cube of the variables.

1. Each chain starts at a uniform random point in u-space.
2. The chain proposes a new point: the current point plus a Gaussian step with the width `proposal_scale` in each dimension.
3. If the proposal is outside [0, 1] in one dimension, the chain rejects it without an evaluation. The same applies when `selection` rejects the proposal.
4. Otherwise, a worker evaluates the proposal. The chain accepts it with the Metropolis probability min(1, exp(Δ log L)).
5. A rejected proposal keeps the chain at its current point. The step counts in `num_iters`.

Each chain has one proposal in the queue at a time. A chain proposes again as soon as its own result returns. It does not wait for the other chains. Use at least as many chains as workers. With fewer chains, some workers have no work, and the log gives a warning.

An evaluation that gives log L = −∞ is valid, and the chain rejects the proposal. A failed evaluation gives no log L: for example, a calculator stops, or a likelihood term is `nan`. With `on_failure: reject`, the chain rejects the proposal and continues. With `on_failure: halt`, the scan stops.

## Minimal card

```yaml
Scan: {name: toy}
EnvReqs: {}
Sampling:
  Method: ToyMCMC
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

This card makes 4 × 200 = 800 proposals.

## Keys

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `Bounds.num_chains` | integer ≥ 1 | none | Yes | The number of independent chains |
| `Bounds.num_iters` | integer ≥ 1 | none | Yes | The number of steps in each chain |
| `Bounds.proposal_scale` | number > 0, or list | none | Yes | The step width in u-space. One value for all chains, or a list with one value for each chain |
| `Bounds.seed` | integer ≥ 0 | `0` | No | The master seed. Each chain gets its own stream from it. `0` is a real seed |
| `Bounds.on_failure` | `reject` or `halt` | `reject` | No | What a failed evaluation does |

`ToyMCMC` accepts only these five keys in `Bounds`. A key that is missing or not valid gives `JV2-SCH-001` and also a code for the key:

- A missing `Bounds` block: `JV2-MTH-050`.
- `num_chains`: `JV2-MTH-051`. `num_iters`: `JV2-MTH-052`.
- `proposal_scale`: `JV2-MTH-053`. A list with a length that is not 1 and not `num_chains` gives `JV2-MTH-055`.
- A negative `seed`: `JV2-MTH-056`.

`proposal_scale` is a u-space value. A value of 0.05 is 5% of the range of each variable. Set it so that the acceptance rate is between 0.2 and 0.5. A low rate means that the steps are too large. A high rate means that the steps are too small.

!!! tip "TIP"
    Give each chain a different scale to find a good value in one run, for example `proposal_scale: [0.02, 0.05, 0.1, 0.2]`. Then read the acceptance rate of each chain in the log.

## Outputs

The points go to the normal database in `outputs/<scan>/DATABASE/`. Each row has the `chain_id` and the `step` of the point. The database holds evaluated proposals, accepted or not. A proposal that the chain rejected without an evaluation is not in it.

The sampler also writes two diagnostic files in the same directory:

- `sampler_summary.json`: the totals, the acceptance rate, R-hat and ESS, and one record for each chain.
- `chain_history.csv`: one row for each step, with the columns `chain_id`, `step`, `accepted`, `weight`, `logl`, `temperature` and `state`.

!!! danger "WARNING"
    Do not use all evaluated proposals as posterior samples. A rejected proposal leaves the chain at its current position. Count that position again for the rejected step.

Use `chain_history.csv` to check the sequence of steps. The `state` column holds an event label. The parameter coordinates are in the database. In the history, `weight` is 1 for an acceptance and 0 for a rejection. It does not count how long the chain stayed at a position.

## Checkpoint and resume

The checkpoint is `checkpoints/<scan>/ToyMCMC/runtime.pickle`. The sampler saves it at each heartbeat and at the end. It holds the position, the counters and the random state of each chain, and the proposals in progress. A stop with **Ctrl+C** exits with code 130 and keeps the last save. A resume continues each chain from the saved step. It evaluates the saved proposals again with the same UUIDs.

The sampler appends rows to `chain_history.csv`. Steps after the last checkpoint can appear twice after a resume. Check each pair of `chain_id` and `step` before you analyse the chain. Keep repeated positions at different steps.

A change to the `Sampling` block makes the checkpoint incompatible. Jarvis-HEP then stops and does not start a new chain. A change of the constants in Jarvis-Operas has the same effect. See [Checkpoint and Resume](../running/checkpoint.md).

## Reading the log

The settings at the start of `logs/<scan>/sampler.log`:

```text
ToyMCMC Sampler Settings ->
Field                | Value
-------------------- | -------
method               | ToyMCMC
seed                 | 7
variables            | 2 (x, y)
workers              | 2
resume               | no
chains               | 4
iterations per chain | 200
total transitions    | 800
proposal scale       | 0.05
on failure           | reject
```

The progress lines give the acceptance rate of all chains together:

```text
998‰ of 799/800 ToyMCMC transitions completed in 00:00:00.966 (chains=4 iterations=200/200 accept_rate=0.2603)
```

At the end, one line gives the acceptance rate of each chain:

```text
ToyMCMC Chains -> steps -> 200..200 / 200 | accept rate -> 0: 0.36, 1: 0.34, 2: 0.10, 3: 0.24
```

Then the summary:

```text
ToyMCMC Sampler Summary ->
Field                       | Value
--------------------------- | -------------------
stop reason                 | all chains finished
submitted                   | 656
completed                   | 656
failed                      | 0
elapsed                     | 00:00:03.109
proposed                    | 800
accepted                    | 209
acceptance rate             | 0.2612
rejected outside the prior  | 144
failed evaluations          | 0
R-hat (logL)                | 3.1653
mean ESS (logL)             | 20.5
```

- `proposed` minus `rejected outside the prior` is `submitted`. These proposals did not go to a worker.
- `R-hat (logL)` compares the variation within and between chains.
- `mean ESS (logL)` estimates the mean effective sample size of the log L series across chains.

!!! warning "CAUTION"
    Both diagnostics use only accepted steps from the last 256 events of each chain. A long sequence of rejections can leave both numbers unchanged.
    Inspect the full history, including rejected steps. Check the parameters separately before you conclude that the chains agree.

## Summary

`ToyMCMC` is the reference chain method: a Gaussian random walk in u-space, with independent chains and no adaptation. All MCMC methods use the same outputs, checkpoint and log fields.

| Field | ToyMCMC |
| --- | --- |
| Proposes | A Gaussian step from the current point of each chain, in u-space |
| Uses feedback | Yes, the log L of each proposal |
| Deterministic | Yes, for a given `seed`. Each chain has its own random stream |
| Checkpoint | The position, counters and random state of each chain, and the proposals in progress |
| Budget keys | `Bounds.num_chains`, `Bounds.num_iters` |
| Related pages | [MCMC](mcmc.md), [AMMCMC](ammcmc.md), [EnsembleMCMC](ensemblemcmc.md) |
