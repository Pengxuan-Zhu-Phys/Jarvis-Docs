---
page_type: sampler
applies_to: Jarvis-HEP 2.1.5
sources:
  - code: Jarvis-HEP/jarvishep2/sampling/mcmc_sampler.py
  - tex: 28-ptmcmc
  - cmd: Jarvis man sampler.PTMCMC --json
  - code: Jarvis-HEP/jarvishep2/sampling/ptmcmc.py
---

# PTMCMC

`PTMCMC` is parallel-tempering MCMC. It runs one random-walk chain at each temperature of a ladder. A hot chain sees a flatter likelihood and crosses easily between peaks. The chains swap their positions, so the cold chain also gets to the other peaks. Use it for a posterior with separate peaks, where one random-walk chain stays at its first peak.

## How it works

The chains are the replicas. `num_chains` is the number of replicas, and each replica has one temperature *T* from `temperature_ladder`.

1. Each replica starts at a uniform random point in u-space.
2. Each replica makes a random-walk step, as in [ToyMCMC](toymcmc.md#how-it-works). It accepts with the Metropolis rule on log *L* / *T*.
3. After each `exchange_interval` rounds, the sampler tries to swap the positions of neighbor replicas on the ladder. One round tries the pairs (0, 1), (2, 3) and so on. The next round tries the pairs (1, 2), (3, 4) and so on.
4. The swap probability of replicas *i* and *j* is:

    min(1, exp((1/*T*ᵢ − 1/*T*ⱼ)(log *L*ⱼ − log *L*ᵢ)))

Replica 0 has *T* = 1. It is the cold chain, and it samples the posterior. The hot replicas are only there to help it move. Replica 0 keeps *T* = 1 during the full scan: a swap exchanges positions, not temperatures.

All replicas wait at a barrier for each round. One slow evaluation makes all replicas wait.

## Minimal card

```yaml
Scan: {name: pt}
EnvReqs: {}
Sampling:
  Method: PTMCMC
  Bounds:
    num_chains: 4
    num_iters: 200
    proposal_scale: 0.05
    temperature_ladder: [1.0, 2.0, 4.0, 8.0]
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
| `Bounds.num_chains` | integer ≥ 2 | none | Yes | The number of replicas |
| `Bounds.num_iters` | integer ≥ 1 | none | Yes | The number of steps of each replica |
| `Bounds.proposal_scale` | number > 0, or list | none | Yes | The step width in u-space. One value, or one value for each replica |
| `Bounds.temperature_ladder` | list of numbers | none | Yes | The temperatures. The first value is `1.0`, the values increase, and the length is `num_chains` |
| `Bounds.exchange_interval` | integer ≥ 1 | `1` | No | The number of rounds between two swap attempts |
| `Bounds.seed` | integer ≥ 0 | `0` | No | The master seed. It seeds the replicas and the swaps. `0` is a real seed |
| `Bounds.on_failure` | `reject` or `halt` | `reject` | No | What a failed evaluation does |

A key that is missing or not valid gives `JV2-SCH-001` and a code from `JV2-MTH-060` to `JV2-MTH-071`. The ladder codes:

- A missing `temperature_ladder`: `JV2-MTH-064`.
- A ladder with a length that is not `num_chains`: `JV2-MTH-067`.
- A first value that is not `1.0`: `JV2-MTH-068`.

Set the ladder so that each neighbor pair swaps often. A geometric ladder, such as 1, 2, 4, 8, is a good start. The highest temperature must be hot enough to cross between the peaks. A larger hot temperature needs more replicas between it and 1.

A larger `proposal_scale` for the hot replicas often helps, for example `proposal_scale: [0.05, 0.08, 0.12, 0.2]`.

## Outputs

Use the cold chain for the posterior. Select `temperature` equal to `1.0` in `chain_history.csv`. In `samples.csv`, `chain_id` equal to `0` selects the cold replica's evaluations. These include rejected proposals.

Account for rejected steps and swaps when you trace the cold chain. See [ToyMCMC outputs](toymcmc.md#outputs). The summary diagnostics combine chains at different temperatures. Check the cold chain separately.

## Checkpoint and resume

The checkpoint is `checkpoints/<scan>/PTMCMC/runtime.pickle`. It also holds the swap counters and the random state of the swaps. The sampler saves it at the end of a round. The other rules are the rules of [ToyMCMC](toymcmc.md#checkpoint-and-resume).

## Reading the log

The settings name the replicas and the ladder:

```text
replicas             | 4
iterations per chain | 200
total transitions    | 800
proposal scale       | 0.05
on failure           | reject
temperature ladder   | [1.0, 2.0, 4.0, 8.0]
exchange interval    | 1
```

The progress lines add the swap count:

```text
1000‰ of 800/800 PTMCMC transitions completed in 00:00:01.814 (replicas=4 iterations=200/200 swaps=162/300 accept_rate=0.4462)
```

The line for each replica at the end:

```text
PTMCMC Chains -> steps -> 200..200 / 200 | accept rate -> 0: 0.36, 1: 0.44, 2: 0.47, 3: 0.52 | swaps accepted -> 162 / 300
```

The summary adds `swaps accepted`:

```text
proposed                    | 800
accepted                    | 357
acceptance rate             | 0.4462
rejected outside the prior  | 95
failed evaluations          | 0
swaps accepted              | 162 / 300
R-hat (logL)                | 1.7250
mean ESS (logL)             | 23.3
```

- If `swaps accepted` is near 0, the temperatures are too far apart. Add replicas, or make the steps of the ladder smaller.
- The hot replicas have a higher acceptance rate. This is normal.
- R-hat compares replicas at different temperatures. For `PTMCMC`, it is not a convergence test of the cold chain.

## Summary

`PTMCMC` lets the cold chain reach separate peaks through swaps with hot replicas. Each extra replica costs one evaluation for each step.

| Field | PTMCMC |
| --- | --- |
| Proposes | A Gaussian step for each replica, and swaps between neighbor temperatures |
| Uses feedback | Yes, the log L of each proposal and of each replica |
| Deterministic | Yes, for a given `seed` |
| Checkpoint | The state of each replica and the swap counters, saved at a barrier |
| Budget keys | `Bounds.num_chains`, `Bounds.num_iters` |
| Related pages | [PTEnsemble](ptensemble.md), [ToyMCMC](toymcmc.md), [MultiNest](multinest.md) |
