---
page_type: reference
applies_to: Jarvis-HEP 2.1.5
sources:
  - tex: 07-sampling-block
  - cmd: Jarvis man yaml.Sampling.Nuisance --json
  - code: Jarvis-HEP/jarvishep2/calculators/profile1d.py
  - code: Jarvis-HEP/jarvishep2/calculators/nuisance.py
  - code: Jarvis-HEP/jarvishep2/runtime/sample_executor.py
---

# Nuisance Parameters

`Sampling.Nuisance` finds the best value of one extra parameter inside each point. The sampler does not move this parameter. It gets no dimension in u-space. Use it for a parameter that you want to profile, not to scan, for example a signal scale, a luminosity or a theory error.

The method is `Profile1D`, a golden-section search on one parameter. It works with each `Sampling.Method`, because it runs inside the workflow of each point.

## Keys

This task card calculates `z` once per point. Only the fit expression uses the scaled value `z*s`.

```yaml
Scan: {name: profile}
EnvReqs: {}
Sampling:
  Method: Random
  Bounds: {point_number: 4, seed: 3}
  Variables:
    - name: x
      distribution: {type: Flat, parameters: {min: 0.0, max: 5.0}}
    - name: y
      distribution: {type: Flat, parameters: {min: 0.0, max: 5.0}}
  LogLikelihood:
    - {name: LogL_N, expression: NuisanceLogL}
  Nuisance:
    method: Profile1D
    variables:
      - name: s
        distribution: {type: Flat, parameters: {min: 0.5, max: 1.5}}
    log_likelihood:
      - {name: pull_s, expression: "-0.5*((s-1.0)/0.1)**2"}
      - {name: fit_z, expression: "LogGauss(z*s, 100, 10)"}
    pass_condition:
      - {name: s_ok, expression: "s > 0.6"}
    target_mode: max
    max_attempt: 20
    rerun_physics: false
Operas:
  Modules:
    - name: Eggbox
      operator: jarvishep2.testing.eggbox.eggbox2d_numpy
      input: [{name: x, expression: x}, {name: y, expression: y}]
      output: [{name: z, entry: z}]
```

In this card, `z` comes from an opera. The nuisance parameter `s` scales `z`, and `pull_s` keeps `s` near 1.

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `method` | string | `Profile1D` | No | The search method. `Profile1D` is the only method |
| `variables` | list | none | Yes | The nuisance parameter. Jarvis-HEP reads only the first entry: its `name` and `distribution.parameters.min` and `max` |
| `log_likelihood` | list | none | No | Named expressions. Their sum is the score of a trial value |
| `pass_condition` | list | none | No | Named true or false expressions. They can use the names of the `log_likelihood` terms |
| `target_mode` | `max` or `min` | `min` | No | `max` finds the highest score. `min` finds the lowest score. The long forms `maximize` and `minimize` also work |
| `max_attempt` | integer | `50` | No | The trial budget. Jarvis-HEP 2.1.5 tries two initial values even with `max_attempt: 1` |
| `rerun_physics` | boolean | `true` | No | `true` runs the calculators and the operas again for each trial value |

All keys are in lower case. A key with capitals, for example `TargetMode`, gives `JV2-SCH-001` at `$.Sampling.Nuisance`.

!!! warning "CAUTION"
    The default `target_mode` is `min`. The `log_likelihood` terms are log-likelihoods, and a better fit gives a higher value. Set `target_mode: max` for them. With `min`, the search goes to the worst value, often an edge of the range.

## How the search works

For each point, Jarvis-HEP does these steps after the operas and before the `LogLikelihood` of the scan:

1. It sets the search range to [`min`, `max`] of the nuisance parameter.
2. It tries two values inside the range, at 38.2% and 61.8% of the range.
3. For each trial value, it calculates each `log_likelihood` term and the `pass_condition` expressions. The score is the sum of the terms.
4. It keeps the part of the range on the side of the better value. It tries one new value in that part.
5. The search stops when it reaches the budget or the interval becomes too small.
6. The best value is the trial value with the best score of all trials.

The search is linear in the parameter. Jarvis-HEP does not use `distribution.type`, so a `Log` distribution is also searched on a linear scale.

The search finds the best value only if the score has one peak in the range. If the score has two peaks, the search can stop at the lower peak. Make the range small enough to hold one peak.

### rerun_physics

!!! danger "WARNING"
    With `rerun_physics: true`, Jarvis-HEP 2.1.5 can keep calculator or opera outputs from the last trial alongside the best parameter.
    A later likelihood term can then read inconsistent values.

For example, let `prediction = 10*t` and minimize `(t - 0.4)**2` on [0, 1]. With two trials the best `t` is about 0.382. The stored prediction can be 6.18 although the best trial gives 3.82.

- Use `rerun_physics: false` when only the nuisance expressions need the parameter. Each trial uses the same calculator and opera outputs.
- If the physics depends on the parameter, `true` runs the calculators and operas again for each trial. Recalculate the affected outputs at the best value before you use them.

## Outputs

The nuisance step writes these values into the observables of each point. They go into `samples.csv`:

- The best value of the nuisance parameter, with its own name.
- The value of each `log_likelihood` term at the best value, with the name of the term.
- `NuisanceLogL`: the score at the best value.
- `nuisance_pass`: `True` if the best value meets all `pass_condition` expressions.

Example rows for the EggBox fit with `rerun_physics: false` follow.

```text
         z         s    pull_s      fit_z  NuisanceLogL  nuisance_pass       LogL
 12.294455  1.106238 -0.564322 -37.324290    -37.888613           True -37.888613
 54.152228  1.192009 -1.843369  -6.283536     -8.126905           True  -8.126905
  2.223220  1.021719 -0.023586 -47.754293    -47.777879           True -47.777879
 64.266109  1.162526 -1.320732  -3.197664     -4.518397           True  -4.518397
```

`NuisanceLogL` is not added to the log L of the scan automatically. To use it, name it in `Sampling.LogLikelihood`, as the card does with `LogL_N`. You can also name each term instead.

## pass_condition

Jarvis-HEP selects the best value by the score only. A `pass_condition` decides only between two trial values with the same score. Thus a best value can fail a `pass_condition`. In that case:

- `nuisance_pass` is `False`.
- The point has the status `Failed`. An MCMC method, a nested method or a generational loaded sampler treats it as a failed evaluation.

The row of the point keeps its values. To keep the search away from a region, make the range of the nuisance parameter smaller.

## Failure modes

- **A key with capitals.** `JV2-SCH-001` at `$.Sampling.Nuisance`. Write the keys in lower case.
- **Each point has the nuisance parameter at an edge of its range.** The `target_mode` is wrong, or the best value is outside the range. Set `target_mode: max` for log-likelihood terms, or make the range larger.
- **An unknown `method` or `target_mode`.** `JV2-SCH-001`, for example `'best' is not one of ['min', 'minimize', 'max', 'maximize']`.
- **Many failed points, but no calculator error.** The best values fail a `pass_condition`. Look at the column `nuisance_pass`.
- **More variables than one.** Jarvis-HEP uses the first entry and ignores the others. There is no message.
- **`min` equal to `max`.** The range becomes [`min`, `min` + 1].
- **A scan that is much slower than without `Nuisance`.** `rerun_physics` is `true`. Set it to `false`, or make `max_attempt` smaller.

## Not in this block

- **The main parameters of the scan** are in `Sampling.Variables`. The sampler moves them.
- **The log L of the scan** is `Sampling.LogLikelihood`. It reads `NuisanceLogL` and the terms only if you name them.
- **The other keys of `Sampling`** are in [The Sampling Block](../core/samplers.md).
