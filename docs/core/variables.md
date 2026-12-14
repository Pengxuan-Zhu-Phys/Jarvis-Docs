---
page_type: reference
applies_to: Jarvis-HEP 2.1.5
sources:
  - tex: 08-variables
  - cmd: Jarvis man yaml.Sampling.Variables --json
  - cmd: Jarvis man yaml.Sampling --json
  - code: Jarvis-HEP/jarvishep2/sampling/variables.py
  - code: Jarvis-HEP/jarvishep2/cardload/contracts/variables.py
---

# Variables

`Sampling.Variables` defines the space that a scan explores. Each entry names one scan parameter. Its distribution tells Jarvis-HEP how to change a u-space coordinate in [0, 1] into a physical value. `Sampling.Mapper` adds derived parameters when the coordinates that you sample are not the parameters that your programs need.

```yaml
Sampling:
  Variables:
    - name: m0
      description: "unified scalar mass"
      distribution:
        type: Log
        parameters: {min: 100.0, max: 10000.0}
```

## Keys

Each entry of `Variables` has these keys:

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `name` | string | none | Yes | The name of the parameter in expressions, calculators and output columns. It must not be empty |
| `description` | string | none | No | A note for the reader. Jarvis-HEP does not use it |
| `distribution.type` | string | none | Yes | One of the ten types in the table below |
| `distribution.parameters` | mapping | none | Yes | The parameters of the type, and the extra keys of some methods |

`Variables` is required for each method except `CSV`. An empty list is an error. `CSV` reads physical points from a file, and the columns of the file are the parameters.

The scan has one dimension for each entry of `Variables`.

## Distributions

All parameters in the table are required. *u* is the u-space coordinate.

| `type` | Parameters | Value rule | Mapping from *u* to *x* |
| --- | --- | --- | --- |
| `Flat` | `min`, `max` | `min < max` | *x* = min + (max − min) *u* |
| `Log` | `min`, `max` | `0 < min < max` | *x* = exp(ln min + (ln max − ln min) *u*) |
| `Normal` | `mean`, `stddev` | `stddev > 0` | *x* = mean + stddev Φ⁻¹(*u*) |
| `Log-Normal` | `mean`, `stddev` | `stddev > 0` | *x* = exp(mean + stddev Φ⁻¹(*u*)) |
| `Logit` | `location`, `scale` | none | *x* = location + scale ln(*u* / (1 − *u*)) |
| `Beta` | `alpha`, `beta` | both > 0 | the Beta quantile, in [0, 1] |
| `Exponential` | `rate` | `rate > 0` | *x* = −ln(1 − *u*) / rate |
| `Gamma` | `shape`, `scale` | both > 0 | scale times the Gamma quantile |
| `Binomial` | `n`, `p` | `n` is an integer ≥ 0, 0 ≤ `p` ≤ 1 | an integer from 0 to n |
| `Poisson` | `lambda` | `lambda ≥ 0` | an integer ≥ 0 |

Φ⁻¹ is the quantile of the standard normal distribution.

Select the type that you mean:

- `Flat` gives each unit of *x* the same weight.
- `Log` gives each decade the same weight. Use it for masses and couplings over several orders of magnitude.
- `Normal` and `Log-Normal` put points around a known central value, such as a measured nuisance parameter.
- `Logit` covers an unbounded variable, with heavier tails than `Normal`.
- `Beta` is for a fraction in [0, 1]. `Exponential` and `Gamma` are for a positive quantity.
- `Binomial` and `Poisson` are for a whole-number parameter, such as a count.

For `Log`, `min` must be greater than 0. Each other value stops the load with `JV2-VAR-033`.

The type is a scientific statement. With `Log`, the sampler spends its budget evenly over the decades. With `Flat` over the same range, almost all points go into the top decade. Declare `Log` directly. Do not declare `Flat` and add `exp()` in a `Mapper`: the sampler geometry and the prior come from the declared type.

## Method keys in parameters

Two methods read an extra key from `distribution.parameters` of each variable:

| Key | Method | Meaning |
| --- | --- | --- |
| `num` | `Grid` | The number of grid points along this dimension. Required for `Grid` |
| `length` | `Bridson` | The edge of the u-space box for this dimension. Required for `Bridson` |

Each type accepts `num` and `length` in addition to its own parameters.

## Mapper

`Mapper` is an ordered list of derived parameters. Use it when the parameters have a constraint. This card samples the sum and a ratio, so each point has `m_1 + m_2 = m_sum`:

```yaml
Sampling:
  Method: Random
  Variables:
    - name: m_sum
      distribution: {type: Flat, parameters: {min: 200, max: 2000}}
    - name: r
      distribution: {type: Flat, parameters: {min: 0.0, max: 1.0}}
  Mapper:
    - {name: m_1, expression: "m_sum * r"}
    - {name: m_2, expression: "m_sum * (1 - r)"}
```

Each entry has exactly two keys:

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `name` | string | none | Yes | The name of the derived parameter |
| `expression` | expression | none | Yes | The formula. See [Expressions and Tokens](symbol.md) |

The scan above has two dimensions. `Mapper` adds parameters, not dimensions.

For each point, Jarvis-HEP does two steps in this order:

1. It changes each u-coordinate to a physical value with the distribution of the variable.
2. It evaluates each `Mapper` expression and adds the result to the parameters.

After these steps, the variables and the derived names are the same kind of value. `selection`, the calculators, the operas and the likelihood can use both. Both go into the output records. Jarvis-PLOT prefers `Mapper` names for the default plot axes.

If you only read a derived value, for example a ratio for a plot, use an opera or a likelihood term. Use `Mapper` when the geometry of the scan depends on it.

## Mapper rules

- **The order of the list does not matter.** Jarvis-HEP finds the order from the dependencies between entries. A cycle is an error.
- **The names are closed.** A `Mapper` expression can use the variables and other `Mapper` names only. It cannot use calculator or opera outputs, `LogL` or `uuid`, because the mapping runs before them.
- **A derived name must be new.** It cannot repeat a variable name or an earlier `Mapper` name.
- **Some names are reserved.** The constants `Pi`, `pi`, `PI`, `E` and `Inf` and the output columns `uuid`, `sample_index`, `status` and `LogL` are not valid names.
- **`CSV` does not accept a `Mapper`.** Put the derived values in extra columns of the CSV file.

!!! warning "CAUTION"
    A `Mapper` name that is also the output name of an opera or a calculator gives only the warning `JV2-MAP-052`. The scan runs. The later value replaces the observable, but the recorded parameter keeps the mapped value. Rename one of them.

## Mapper and statistical methods

For `Random`, `Grid`, `Bridson` and `AdaptiveBridson`, the rules above are complete. For `Dynesty`, `MultiNest` and the MCMC methods, the prior comes from `Variables`, not from the derived parameters. `Jarvis validate` gives two warnings:

- `JV2-MAP-050`: more `Mapper` parameters than variables. The points lie on a surface of lower dimension.
- `JV2-MAP-051`: a nonlinear `Mapper` expression. A flat prior on the variables is not flat on the derived parameters.

If the derived parameters are your inference coordinates, add the logarithm of the absolute Jacobian of the transform as a term in [LogLikelihood](likelihood.md).

A change to `Mapper` or to a distribution stops `--resume`. The checkpoint stores a fingerprint of the `Sampling` block. With a changed mapping, the same UUID names a different point, so Jarvis-HEP refuses the resume. A new order of the `Mapper` list is also a change. See [Checkpoint and Resume](../running/checkpoint.md#when-jarvis-hep-rejects-the-checkpoint).

## Failure modes

Each error stops the load and names the variable or the `Mapper` entry.

- **`JV2-VAR-012`**: a variable has no `name`, or the name is empty.
- **`JV2-VAR-002`**: a variable has no `distribution.type`.
- **`JV2-VAR-031`**: a required parameter of the type is missing.
- **`JV2-VAR-032`**: a parameter that the type does not accept.
- **`JV2-VAR-033`**: the `min` of a `Log` distribution is not greater than 0, for example `Log requires a finite minimum > 0, got 0.0`.
- **`JV2-VAR-034`**: `min` is not less than `max`.
- **`JV2-MAP-001`**: `Mapper` is not a list of `name` and `expression` entries.
- **`JV2-MAP-002`**: a `Mapper` expression uses an unknown name. The message lists the available names.
- **`JV2-MAP-003`**: a derived name repeats a variable or an earlier `Mapper` name.
- **`JV2-MAP-004`**: a dependency cycle between `Mapper` entries.
- **`JV2-MAP-005`**, **`JV2-MAP-006`**: a derived name is a reserved constant or a reserved column.
- **`JV2-MAP-007`**: a `Mapper` expression does not parse.
- **`JV2-MAP-010`**: a `Mapper` on a `CSV` card.
- **`JV2-MAP-050`**, **`JV2-MAP-051`**, **`JV2-MAP-052`**: warnings. The scan runs. With `Jarvis validate --strict`, each warning is an error.

## Not in this block

- **A `prior` key** does not exist. The distribution of each variable is the prior.
- **`num` and `length` in `Bounds`** are not valid. Write them in `distribution.parameters` of each variable.
- **The variables of a `Nuisance` search** are under `Sampling.Nuisance.variables`. See [The Sampling Block](samplers.md#nuisance).
