---
page_type: reference
applies_to: Jarvis-HEP 2.1.5
sources:
  - tex: 09-loglikelihood
  - cmd: Jarvis man yaml.Sampling.LogLikelihood --json
  - cmd: jopera list
  - cmd: jopera info stat.chi2_cov
  - code: Jarvis-HEP/jarvishep2/likelihood.py
---

# LogLikelihood

`Sampling.LogLikelihood` gives each point one score: the total log-likelihood `LogL`. It is an ordered list of named expressions. Each expression is one constraint. Jarvis-HEP evaluates the terms after the calculators and operas, adds them and writes each term and the total as output columns.

```yaml
Sampling:
  LogLikelihood:
    - name: LogL_mh
      expression: "LogGauss(mh, 125.25, 0.17)"
    - name: LogL_relic
      expression: "LogGauss(Omega_h2, 0.120, 0.001)"
```

## Keys

Each entry of the list has these keys:

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `name` | string | `LogL` | No | The observable name of the term. It becomes an output column |
| `expression` | expression | none | Yes | The term, evaluated over the observables. See [Expressions and Tokens](symbol.md) |

The block is optional. Without it, the scan has no likelihood step and the output has no `LogL` column. This is correct for a scan that only maps observables with a fixed-set method. The MCMC and nested methods need a likelihood to steer.

Give each term the name of its constraint, for example `LogL_mh` or `LogL_relic`. The term columns in `samples.csv` show which constraint excludes a region.

## How LogL is formed

Jarvis-HEP evaluates the terms in the order of the list. It adds the result of each term to the observables before the next term runs. A later term can use an earlier term by its name.

- If no term has the name `LogL`, the total is the sum of all terms.
- If a term has the name `LogL`, that term is the total. Jarvis-HEP adds nothing.

Use an explicit `LogL` term when the total is not a sum. This card keeps the better of two alternative channels:

```yaml
Sampling:
  LogLikelihood:
    - {name: LogL_a, expression: "LogGauss(obs_a, 5.1, 0.4)"}
    - {name: LogL_b, expression: "LogGauss(obs_b, 0.7, 0.05)"}
    - {name: LogL, expression: "Max(LogL_a, LogL_b)"}
```

All values are natural logarithms. `LogGauss(x, mu, sigma)` is −½((x − mu)/sigma)² without the constant term.

!!! danger "WARNING"
    Each term must be a log-likelihood. If you add a χ² as a term, the sign is wrong and the sampler moves into the excluded region. Jarvis-HEP cannot find this error. Write a χ² as `-0.5 * chi2`.

## Write the constraint

Most constraints have one of these shapes.

**A measurement with a symmetric error.** Use the total uncertainty: add the experimental and the theory error in quadrature.

```yaml
- {name: LogL_mh, expression: "LogGauss(mh, 125.25, 0.17)"}
```

**An asymmetric error.** The language has no conditional operator. Use `Heaviside` to select the error on each side of the central value:

```yaml
- {name: d_bsg, expression: "BR_bsg - 3.32e-4"}
- name: LogL_bsg
  expression: "-0.5 * d_bsg**2 / (Heaviside(d_bsg) * 0.25e-4**2 + Heaviside(-d_bsg) * 0.33e-4**2)"
```

**An upper limit at one value.** A limit is not a measurement. Use a step that is flat where the model is allowed:

```yaml
- {name: LogL_limit, expression: "-1e6 * Heaviside(sigma_SI - 1.2e-46)"}
```

**A limit curve or correlated measurements.** Use a Jarvis-Operas function in the expression. A published exclusion curve is a function of the mass. A set of correlated measurements is one χ² term with the covariance matrix, not one term for each measurement:

```yaml
- name: LogL_dd
  expression: "-1e6 * Heaviside(sigma_SI - dmddxn.LZSI2024(m_chi))"
- name: LogL_ew
  expression: "-0.5 * stat.chi2_cov(residual, cov)"
```

`Jarvis operas list` shows the installed functions. `Jarvis operas info <name>` shows the arguments and the units of one function. A task card does not convert units: in this example, `sigma_SI` must be in cm², because the curve gives cm². [Function Catalog](../package/functions.md) lists the functions.

To fit a theory error, not to fix it, use `Sampling.Nuisance`. See [The Sampling Block](samplers.md#nuisance).

## Points without a value

A term can give a value that is not a finite number. The expression can return `nan` or +∞, or it can use an input that is null or not a number. The result depends on the method:

- **`Random`, `Grid`, `Bridson`, `CSV`, `AdaptiveBridson` and independent loaded samplers.** The term becomes −∞. Jarvis-HEP keeps the point and records `LogL = -inf`. The point does not fail.
- **The MCMC methods, the nested methods and generational loaded samplers.** The point fails with `invalid log density: nan; expected a real number or -inf`. The output row has the terms that Jarvis-HEP evaluated before the error.

An expression that gives −∞ is a valid result for all methods. It means that the point has zero likelihood. The point does not fail.

!!! tip "TIP"
    To exclude a region in an MCMC or a nested scan, write a large negative value, for example `-1e6 * Heaviside(...)`. Do not use an expression that gives `nan` there. A scan with failed points ends with exit code 1.

To make a term optional, make the module that produces its input write an explicit default value. A missing output entry becomes a null value, and a null value has the same effect as `nan`.

The samplers use `LogL` in different ways:

- `Random`, `Grid`, `Bridson` and `CSV` only record it.
- `AdaptiveBridson` evaluates its `target_expression` over the observables, which include the terms.
- The MCMC methods compare `LogL` with the current state of the chain to accept or reject a step.
- `MultiNest` and `Dynesty` integrate it to get the evidence.

## Failure modes

- **An expression does not compile.** `JV2-EXP-001` at `Sampling.LogLikelihood[<n>].expression`. See [Expressions and Tokens](symbol.md#failure-modes).
- **A term uses an observable that does not exist.** `Jarvis validate` cannot find this error. Each point fails with `LogLikelihood expression '<name>' misses observables: ['<symbol>']` in the Worker log `logs/<scan>/worker-NN.log`. The output row has `status` `Failed` and `LogL` `-inf`. The run ends with `RunOutcome status=failed` and exit code 1. Check the spelling of the name and the `output` list of the module that produces it.
- **A method needs `LogL`, but the card turns it off.** `JV2-MTH-004` at `Sampling.FeedbackReturn.include_logl`, for example `ToyMCMC needs the total LogL in Worker feedback.` Remove `include_logl: false`.
- **All points have `LogL = -inf`.** A term gets a value that is not a number at each point. Look at the term columns in `samples.csv` to find the term. Then look at the `Evaluating` lines in the Sample log `Sample_running.log` of one point. They show the expression, its inputs and its result.

## Not in this block

- **`Likelihood`** is not a key. The key is `LogLikelihood`, under `Sampling`.
- **A weight or a prior term for each variable** is not a key. The prior comes from the distribution of each variable. See [Variables](variables.md).
- **Unit conversion** is not done in this block. Use the units of the Operas function. See [Units](../package/units.md).
