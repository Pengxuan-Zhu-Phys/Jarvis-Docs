---
page_type: sampler
applies_to: Jarvis-HEP 2.1.5
sources:
  - code: Jarvis-HEP/jarvishep2/sampling/mcmc_sampler.py
  - tex: 29-ptensemble
  - cmd: Jarvis man sampler.PTEnsemble --json
  - code: Jarvis-HEP/jarvishep2/sampling/ptensemble.py
---

# PTEnsemble

`PTEnsemble` is [PTMCMC](ptmcmc.md) with the stretch move of [EnsembleMCMC](ensemblemcmc.md) in place of the random walk. It has the temperature ladder and the swaps of `PTMCMC`. Each replica moves with a stretch move, so it needs no step width.

## How it works

The chains are the replicas. `num_chains` is the number of replicas, and each replica has one temperature from `temperature_ladder`.

1. Each replica starts at a uniform random point in u-space.
2. The replicas are in two halves by their position on the ladder. The colder half moves first, then the hotter half.
3. A replica takes a partner from the other half and makes a stretch move with the scale `stretch_a`. It accepts with the rule of `EnsembleMCMC` on log *L* / *T*.
4. After each `exchange_interval` rounds, neighbor replicas try to swap their positions, as in [PTMCMC](ptmcmc.md#how-it-works).

The partner of a stretch move is at a different temperature. Replica 0 is the cold chain with *T* = 1, and it samples the posterior.

## Minimal card

```yaml
Scan: {name: pte}
EnvReqs: {}
Sampling:
  Method: PTEnsemble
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
| `Bounds.proposal_scale` | number > 0, or list | none | Yes | The Gaussian step width when no partner is available |
| `Bounds.temperature_ladder` | list of numbers | none | Yes | The temperatures. The first value is `1.0`, the values increase, and the length is `num_chains` |
| `Bounds.exchange_interval` | integer ≥ 1 | `1` | No | The number of rounds between two swap attempts |
| `Bounds.stretch_a` | number > 1 | `2.0` | No | The stretch scale *a* |
| `Bounds.seed` | integer ≥ 0 | `0` | No | The master seed. `0` is a real seed |
| `Bounds.on_failure` | `reject` or `halt` | `reject` | No | What a failed evaluation does |

The ladder codes are the codes of [PTMCMC](ptmcmc.md#keys). A `stretch_a` of 1 or less gives `JV2-SCH-001` and `JV2-MTH-072`.

## Outputs

The outputs are the outputs of [PTMCMC](ptmcmc.md#outputs). For the posterior, follow the cold chain at `temperature` equal to `1.0` in `chain_history.csv`. Filtering `samples.csv` by `chain_id` alone also keeps rejected proposals.

## Checkpoint and resume

The checkpoint is `checkpoints/<scan>/PTEnsemble/runtime.pickle`. The rules are the rules of [PTMCMC](ptmcmc.md#checkpoint-and-resume).

## Reading the log

The settings are the settings of [PTMCMC](ptmcmc.md#reading-the-log), with one more row:

```text
stretch a            | 2.0
```

The line for each replica and the summary have the fields of `PTMCMC`:

```text
PTEnsemble Chains -> steps -> 200..200 / 200 | accept rate -> 0: 0.23, 1: 0.37, 2: 0.55, 3: 0.28 | swaps accepted -> 157 / 300
```

```text
proposed                    | 800
accepted                    | 286
acceptance rate             | 0.3575
rejected outside the prior  | 238
failed evaluations          | 0
swaps accepted              | 157 / 300
R-hat (logL)                | 1.8114
mean ESS (logL)             | 20.9
```

Read `swaps accepted` as for `PTMCMC`.

## Summary

`PTEnsemble` joins the swaps of parallel tempering with the stretch move. Use it for separate peaks when you do not want to set a step width.

| Field | PTEnsemble |
| --- | --- |
| Proposes | A stretch move for each replica, and swaps between neighbor temperatures |
| Uses feedback | Yes, the log L of each proposal and the positions of the other replicas |
| Deterministic | Yes, for a given `seed` |
| Checkpoint | The state of each replica and the swap counters, saved at a barrier |
| Budget keys | `Bounds.num_chains`, `Bounds.num_iters` |
| Related pages | [PTMCMC](ptmcmc.md), [EnsembleMCMC](ensemblemcmc.md), [Dynesty](dynesty.md) |
