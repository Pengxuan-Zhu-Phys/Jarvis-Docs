---
page_type: reference
applies_to: Jarvis-HEP 2.1.2
sources:
  - tex: 07-sampling-block
  - tex: 30-multinest
  - cmd: Jarvis man yaml.Sampling --json
  - cmd: Jarvis man yaml.Sampling.Nuisance --json
  - cmd: Jarvis man sampler --json
  - code: Jarvis-HEP/jarvishep2/feedback_return.py
  - code: Jarvis-HEP/jarvishep2/sampling/mcmc_sampler.py
---

# The Sampling Block

The `Sampling` block describes the scientific question of a scan. It tells Jarvis-HEP where to look (`Variables`), how to move (`Method`), how to score a point (`LogLikelihood`) and which points to skip (`selection`, `on_failure`). The settings of the method go in a separate block, `Bounds`.

```yaml
Sampling:
  Method: Bridson                     # how to move
  Variables:                          # where to look
    - name: mh
      distribution:
        type: Flat
        parameters: {min: 110.0, max: 140.0, length: 1.0}
    - name: tanb
      distribution:
        type: Log
        parameters: {min: 1.0, max: 60.0, length: 1.0}
  LogLikelihood:                      # how to score a point
    - {name: LogL_mh, expression: "LogGauss(mh, 125.25, 0.17)"}
  selection: "tanb > 2.0"             # which points to skip
  Bounds:                             # the settings of Bridson
    radius: 0.35
    max_attempt: 30
    seed: 42
```

## Keys

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `Method` | string | none | Yes | The sampling method. The spelling is exact |
| `Variables` | list | none | Yes, except for `CSV` | The scan parameters and their distributions. See [Variables](variables.md) |
| `Bounds` | mapping | none | Yes for most methods | The settings of the method |
| `LogLikelihood` | list | none | No | The likelihood terms. See [LogLikelihood](likelihood.md) |
| `selection` | expression | none | No | A cut over the parameters. A point that fails the cut is not evaluated |
| `on_failure` | string | `reject` | No | `reject` or `halt`: the action for a point without a likelihood value |
| `Mapper` | list | none | No | Derived parameters from the variables. See [Variables](variables.md) |
| `Nuisance` | mapping | none | No | Profiles one nuisance parameter inside each point |
| `FeedbackReturn` | mapping | `{mode: minimal, include_logl: true}` | No | The record that a Worker sends back to the sampler |

All keys are checked. A misspelled key, or a lower-case `method`, stops the load. A method setting such as `seed` is not a key of `Sampling`. Write it under `Bounds`.

The block keeps the question apart from the technique. To change the method, change `Method` and the `Bounds` block under it. The variables, the likelihood and the cut stay the same, so you can compare the results.

## Method

`Method` names one of the 15 built-in methods:

| Group | Methods | Behavior |
| --- | --- | --- |
| Fixed set | `Random`, `Grid`, `CSV`, `Bridson` | Makes the complete point set at the start |
| Level set | `AdaptiveBridson` | Refines around a contour, one generation at a time |
| Independent chains | `ToyMCMC`, `MCMC`, `AMMCMC`, `DRAM` | Each chain steps when its result returns |
| Coupled chains | `EnsembleMCMC`, `DEMCMC`, `PTMCMC`, `PTEnsemble` | All chains step together after each generation |
| Nested sampling | `MultiNest`, `Dynesty` | Gives the evidence and the posterior |

A sampler that you load with `Jarvis sampler load` is also a valid `Method`. `Jarvis sampler list` shows the loaded samplers. [External Samplers](../samplers/external.md) explains them. [Choosing a Sampler](../samplers/index.md) helps you select a method.

`Jarvis check` is the one command that accepts a card without `Method`. It then takes its points from the check CSV file or from uniform draws. See [Check a Calculator Module](../running/check.md).

!!! tip "TIP"
    Start each new card with `Random`, a small `point_number` and your real workflow. The execution path is the same for all methods. Change `Method` when the physics is correct.

## Bounds

`Bounds` holds the settings of the method that `Method` names. Each method page lists its keys. Each built-in method checks its `Bounds` against a closed list, so a misspelled key stops the load. The maps of `dynesty` arguments under the `Bounds` of `MultiNest` and `Dynesty` are the exception. [The Task Card](yaml_overview.md#checked-keys-and-passed-on-keys) lists them.

`Bounds` is required for `Random`, `CSV`, `Bridson`, `AdaptiveBridson` and the eight MCMC methods. It is optional for `Grid`, `MultiNest` and `Dynesty`, because all their settings have defaults.

| `Bounds` key | Required | Method | Meaning |
| --- | --- | --- | --- |
| `point_number` | Yes | `Random` | The number of points |
| `path` | Yes | `CSV` | The file of points to replay |
| `radius` | Yes | `Bridson` | The minimum distance between points, in u-space |
| `max_attempt` | Yes | `Bridson` | The number of candidates for each active point |
| `target_expression` | Yes | `AdaptiveBridson` | The value to trace |
| `target_value` | Yes | `AdaptiveBridson` | The level of the contour |
| `num_chains` | Yes | MCMC methods | The number of chains or walkers |
| `num_iters` | Yes | MCMC methods | The number of iterations for each chain |
| `proposal_scale` | Yes | MCMC methods | The step size: one value, or one value for each chain |
| `temperature_ladder` | Yes | `PTMCMC`, `PTEnsemble` | One temperature for each chain, from 1.0 |
| `seed` | No | All methods | The seed of the random stream |

Two method settings belong to the variables, not to `Bounds`. `Grid` reads `parameters.num` of each variable. `Bridson` reads `parameters.length` of each variable.

`Bounds.seed` is an integer. The default is `0`, and `0` is a real seed. Two runs of the same card give the same points. Jarvis-HEP also makes the UUID of each point from the seed and the point index. [Reproducibility](../advanced/reproducibility.md) explains the consequences.

## selection

`selection` is an expression over the physical parameters. The control process evaluates it for each candidate point before it queues the point. A point that fails the cut costs no Worker, no calculator and no disk space.

```yaml
Sampling:
  Method: Random
  selection: "x + y < 1.5"
  Bounds:
    point_number: 500
```

`selection` cannot use an observable, because no observable exists yet.

!!! warning "CAUTION"
    A fixed-set method makes its point set one time. A rejected point uses its slot, and the method does not draw a new point. A cut that keeps the fraction ε of the space gives about ε × `point_number` points. To get N points, set the budget to N / ε.

`AdaptiveBridson` applies the cut to each proposal in the same way. It does not count a dropped proposal as a failure.

## on_failure

`on_failure` tells a method what to do with a point that has no likelihood value. This occurs when a calculator crashes, a calculator times out or an expression gets a value that it cannot use.

- `reject`: the default. The method treats the point as infinitely bad and continues. The log records the failure.
- `halt`: the method stops the scan at the first such point.

Use `halt` while you test a new workflow. In this phase, a failure almost always shows a setup error. Use `reject` for production runs.

Only the methods that use feedback read `on_failure`: `AdaptiveBridson`, the MCMC methods and the nested methods. A fixed-set method ignores it. `Bounds.on_failure` overrides `Sampling.on_failure`.

!!! warning "CAUTION"
    `Jarvis validate` does not check the value of `Sampling.on_failure`. Each value other than `halt` acts as `reject`. Write `halt` exactly when you want the scan to stop.

## Nuisance

`Nuisance` finds the best value of one extra parameter for each point. Use it for a parameter that you do not want to scan, such as a luminosity scale or a theory error. The parameter gets no dimension in u-space.

```yaml
Sampling:
  Nuisance:
    method: Profile1D
    variables:
      - name: z
        distribution:
          type: Flat
          parameters: {min: -3.0, max: 3.0}
    log_likelihood:
      - {name: nuis_pull, expression: "-0.5*z**2"}
    target_mode: max
    max_attempt: 50
    rerun_physics: true
```

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `method` | string | `Profile1D` | No | The search method. `Profile1D` is a golden-section search over one parameter |
| `variables` | list | none | Yes | Jarvis-HEP reads only the first entry: its `name` and its `parameters.min` and `max` |
| `log_likelihood` | list | none | No | Named expressions that Jarvis-HEP adds to the score that it optimizes |
| `pass_condition` | list | none | No | Named true or false expressions. The result is in the observable `nuisance_pass`. They do not change the best value |
| `target_mode` | string | `min` | No | `min` or `max`: the search direction. Use `max` for log-likelihood terms |
| `max_attempt` | integer | `50` | No | The number of trial values for each point |
| `rerun_physics` | boolean | `true` | No | `true` runs the calculators and operas again for each trial value |

!!! warning "CAUTION"
    With `rerun_physics: true`, each point runs its complete workflow one time for each trial value. A scan of N points with `max_attempt: 50` can start 50 × N calculator runs. Set `rerun_physics: false` when no calculator reads the nuisance parameter.

[Nuisance Parameters](../samplers/nuisance.md) gives the search, the outputs and the failure modes.

## FeedbackReturn

`FeedbackReturn` sets the record that a Worker sends back to the sampler for each point. The default sends the total log-likelihood. All built-in methods use the default, so you do not write this block for them.

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `mode` | string | `minimal` | No | `minimal` sends the log-likelihood only. `fields` also sends the observables in `fields`. `all_flat` sends all scalar observables |
| `fields` | list | `[]` | No | The observables to send with `mode: fields` |
| `include_logl` | boolean | `true` | No | Sends the total log-likelihood |

A point without a likelihood value goes back with log-likelihood −∞. `AdaptiveBridson` asks for the observables of its `target_expression` without this block. An external sampler of the `generational` type needs `include_logl: true`.

## Failure modes

- **No `Method`.** `JV2-SCH-001` at `$.Sampling` and `JV2-MTH-002` at `Sampling.Method`. The message lists the valid names.
- **An unknown method.** `JV2-MTH-003` with the message `'<name>' is not implemented in Jarvis-HEP V2`. The message lists the available methods and tells you how to load your own sampler.
- **A method setting outside `Bounds`.** `JV2-SCH-001` and `JV2-MTH-001`, for example `Sampling.seed is not a V2 setting; place it under Sampling.Bounds.seed`.
- **No `Bounds` for a method that needs it.** `JV2-SCH-001` at `$.Sampling` and a code of the method, for example `JV2-MTH-020` for `Random`.
- **A required `Bounds` key is missing or has the wrong type.** Each method has its own codes:
    - `Bridson`: `JV2-MTH-010` to `JV2-MTH-013`.
    - `Random`: `JV2-MTH-020` and `JV2-MTH-021`.
    - `CSV`: `JV2-MTH-030` and `JV2-MTH-031`.
    - `AdaptiveBridson`: `JV2-MTH-040` to `JV2-MTH-042`.
    - The MCMC methods: one block of codes for each method, from `JV2-MTH-050` to `JV2-MTH-126`.
- **`Bounds` is not a mapping.** `JV2-BND-000`.
- **An unknown `FeedbackReturn.mode`.** The run stops with `FeedbackReturn.mode must be minimal|fields|all_flat`.
- **Fewer points than `point_number`.** This is not an error. `selection` rejected the missing points.

## Not in this block

- **`seed`, `point_number`, `radius` and all other method settings** are keys of `Bounds`, not of `Sampling`.
- **`Likelihood`** is not a key. The key is `LogLikelihood`.
- **The number of Workers and the queue batch size** are in [EnvReqs](environment.md): `EnvReqs.V2.workers` and `EnvReqs.V2.batch_size`.
