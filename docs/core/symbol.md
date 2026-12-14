---
page_type: reference
applies_to: Jarvis-HEP 2.1.5
sources:
  - tex: 06-expressions
  - tex: 11-command-system
  - cmd: Jarvis man tokens --json
  - cmd: Jarvis man calculator.execution.input --type JSON --json
  - code: Jarvis-HEP/jarvishep2/inner_func.py
  - code: Jarvis-HEP/jarvishep2/command_parser.py
---

# Expressions and Tokens

A task card uses two small languages. An *expression* is a formula, such as a likelihood term or a derived input value. A *token* is a placeholder in a path or a command, such as the project root or the directory of a point. This page lists the fields that use them, the functions and constants of expressions, and the two phases of tokens.

```yaml
LogLikelihood:
  - {name: LogL_mh, expression: "LogGauss(mh, 125.09, 3.0)"}
commands:
  - cmd: "${LibDeps:SPheno}/bin/SPheno @Sdir/LesHouches.in"
    cwd: "@Sdir"
```

## Keys

These fields take an expression. The list follows the order in which one point meets them:

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `Sampling.selection` | expression | none | No | Keeps or rejects a point before Jarvis-HEP queues it. Runs in the control process over the parameters only |
| `Calculators.Modules[].selection`, `Operas.Modules[].selection` | expression | none | No | A gate for one module. A false value skips the module for this point. Runs in the Worker |
| `Operas.Modules[].input[].expression` | expression | none | One of `expression` and `entry` | The value that an opera receives. Runs in the Worker. `entry` copies one observable without a formula |
| `Calculators.Modules[].execution.input[].actions[].variables[].expression` | expression | none | No | The value that a `Dump` action writes into an input file. Without it, `Dump` writes the observable with the same name. Runs in the Worker |
| `Sampling.LogLikelihood[].expression` | expression | none | Yes | One likelihood term. Runs in the Worker over all observables |
| `Sampling.Bounds.target_expression` | expression | none | `AdaptiveBridson` only | The value that `AdaptiveBridson` refines on. Runs in the control process over the returned observables |

Path and command fields take tokens: `path`, `source`, `cmd`, `cwd`, `Sampling.Bounds.path` and others. Phase-1 tokens are valid in each string of the card.

## Expressions

An expression is a text string in standard math notation. Use `**` for a power and parentheses for a function call. The names in an expression are observables: parameters, calculator and opera outputs, and earlier likelihood terms. The result must be a number.

```yaml
expression: "sqrt(x**2 + y**2) * exp(-0.5 * z)"
```

Jarvis-HEP compiles each expression one time in each process, with SymPy, into a fast numerical function. Each point then makes only numerical calls.

The set of names grows from the first field to the last. `selection` sees only the parameters. A likelihood term sees all observables and the terms above it. The most frequent expression error is a name that does not exist yet when the expression runs.

`Jarvis validate` compiles each expression in the card. It does not evaluate them. A syntax error or an unknown `namespace.function` stops the load with `JV2-EXP-001`.

## Constants

| Name | Value |
| --- | --- |
| `Pi`, `pi`, `PI` | π |
| `E` | Euler's number e |
| `Inf` | positive infinity |

The constants come before the observables. An observable named `E` or `pi` is not visible in an expression.

## Built-in functions

The language has 38 built-in functions.

Elementary functions:

| Call | Value | Note |
| --- | --- | --- |
| `sqrt(x)` | √x | |
| `root(x, n)` | the n-th root of x | An optional third argument selects a complex branch. The default is the principal root |
| `Abs(x)` | \|x\| | |
| `Min(x, y, ...)`, `Max(x, y, ...)` | minimum, maximum | Any number of arguments |
| `log(x)`, `ln(x)` | natural logarithm | `log(x, b)` is the logarithm to base b |
| `exp(x)` | eˣ | |

Trigonometric and hyperbolic functions:

| Group | Calls |
| --- | --- |
| Trigonometric | `sin`, `cos`, `tan`, `sec`, `csc`, `cot`, `sinc` |
| Inverse trigonometric | `asin`, `acos`, `atan`, `asec`, `acsc`, `acot`, `atan2(y, x)` |
| Hyperbolic | `sinh`, `cosh`, `tanh`, `sech`, `csch`, `coth` |
| Inverse hyperbolic | `asinh`, `acosh`, `atanh`, `asech`, `acsch`, `acoth` |

`atan2(y, x)` gives the angle in the range (−π, π].

Probability and shape functions:

| Call | Value | Note |
| --- | --- | --- |
| `Gauss(x, mu, sigma)` | exp(−(x − mu)² / (2 sigma²)) | Not normalized. Not a logarithm |
| `Normal(x, mu, sigma)` | the normal density | Normalized |
| `LogGauss(x, mu, sigma)` | −(x − mu)² / (2 sigma²) | The logarithm of `Gauss`. Use it for likelihood terms |
| `Heaviside(x)` | the step function | `Heaviside(0)` is 0.5. An optional second argument sets the value at 0 |

!!! note "NOTE"
    `log(x)` with one argument is the natural logarithm. For a decimal logarithm, write `log(x, 10)`. `sinc(x)` is sin(x)/x, not sin(πx)/(πx).

!!! danger "WARNING"
    A value outside the domain of a function does not stop the scan. `sqrt(-1)` gives `nan`, and `log(0)` gives −∞. In a `LogLikelihood` term, a `nan` becomes −∞, or it makes the point fail. This depends on the method. See [LogLikelihood](likelihood.md#points-without-a-value). In other fields, the `nan` goes on as the value. Protect the argument, for example `sqrt(Max(x, 0))`.

## Operas functions

Physics functions come from Jarvis-Operas. Write an Operas function as `namespace.function(...)` and an Operas constant as `namespace.constant`:

```yaml
expression: "math.add(x, y) + 2 * dmddxn.LZSI2024(m_chi) + pdg.alphaEM"
```

The card needs no registration block. Each Worker finds the installed Operas packages and the functions that you load with `Jarvis operas load`. `Jarvis operas list` shows each namespace, function and constant. [Jarvis-Operas](../package/jarvis-operas.md) explains the package.

## Names to avoid

Do not give an observable a name that is also a mathematical symbol. The constants `Pi`, `pi`, `PI`, `E` and `Inf` always win. SymPy also knows names such as `I`, `N`, `beta`, `gamma` and `lambda`. Use descriptive names, for example `mh`, `beta_eff` or `gamma_inv`.

## Phase-1 tokens

The control process replaces these tokens one time, when it loads the card. It replaces them in each string of the card, not only in commands.

| Token | Value |
| --- | --- |
| `&J/` or `&J` | The project root |
| `${Scan:name}` | The scan name |
| `${Scan:root}` | `<project-root>/outputs/<scan>`. Each other key after `Scan:` gives the same directory |
| `${LibDeps:<name>}` | The path of the module `<name>` in `LibDeps.Modules` |
| `${LibDeps:path}` | The base directory `LibDeps.path`. The default is `<project-root>/deps/build` |
| `${LibDeps:make_parallel}` | The value of `LibDeps.make_parallel` |
| A registered program name | The absolute path of the program. [LibDeps](library.md) explains `registered_executables` |
| `@{ROOT path}` | The CERN ROOT installation prefix from `EnvReqs.CERN_ROOT`. See [EnvReqs](environment.md) |
| `~` at the start of a string | Your home directory |
| `${source}`, `${path}` | The `source` and the runtime `path` of the module. Only in `installation` and `initialization` commands |

Quote each string that starts with `&` or `@`. In YAML, `&` starts an anchor.

## Phase-2 tokens

The Worker replaces these tokens for each point, immediately before it runs a program:

| Token | Value |
| --- | --- |
| `@SampleID` | The UUID of the point |
| `@Sdir` | The directory of the point under `SAMPLE/`. The first use of `@Sdir` makes the directory |
| `@PackID` | The calculator slot that the Worker holds, a stable number from `001` to the pool size |

Use `@SampleID` and `@Sdir` in calculator `execution` commands and in input and output paths. Use `@PackID` in the `path` and the commands of a module with `clone_shadow: true`. Phase-2 tokens are not valid in `installation` and `initialization` commands, because these run before a point exists.

One string can contain tokens of both phases. Phase 1 changes only the static parts. This command is shown as written in the card and after each phase:

```text
card:     spheno ${LibDeps:SPheno}/templates/base.in @Sdir/@SampleID.out
phase 1:  /scratch/tools/SPheno-4.0.5/bin/SPheno /scratch/tools/SPheno-4.0.5/templates/base.in @Sdir/@SampleID.out
phase 2:  /scratch/tools/SPheno-4.0.5/bin/SPheno /scratch/tools/SPheno-4.0.5/templates/base.in /work/proj/outputs/scan/SAMPLE/000003/8f2c1d.../8f2c1d....out
```

In this example, `spheno` is a registered program name, so phase 1 replaces it too.

!!! tip "TIP"
    To see the resolved commands, run `Jarvis check <card>`. It runs the real commands for a few points and shows them in the terminal.

## Failure modes

- **An expression does not compile.** `JV2-EXP-001` at the path of the expression, for example `Sampling.LogLikelihood[0].expression`. The message reads `Cannot compile expression '<text>'`. For an unknown Operas namespace, the message continues with `AttributeError: 'Symbol' object has no attribute '<function>'`. Run `jopera list` and install the package that supplies the function.
- **A name in an expression does not exist when the expression runs.** `Jarvis validate` cannot find this error, because the observables exist only at run time. Each point fails. The error is in the log of each Sample. [LogLikelihood](likelihood.md) gives the details.
- **A static token reaches a Worker.** The point fails with `Phase 2 cannot resolve static tokens in stage '<stage>' field '<field>': <text>`. Phase 1 did not see the string. Write the static part of the string in the card.
- **An unknown LibDeps name.** The load stops with `Unknown LibDeps reference '${LibDeps:<name>}'`.
- **`@{ROOT path}` without a prefix.** The run stops with `Cannot resolve '@{ROOT path}': configure EnvReqs.CERN_ROOT with a path or get_path_command.`

## Not in this block

- **A `Utils` block** for user functions does not exist. Put your own functions in Jarvis-Operas and call them as `namespace.function(...)`.
- **Output expressions in calculators** do not exist. A calculator `output` variable reads one value with `{name}` or `{name, entry}`. Compute a derived value in a later opera, a `Dump` expression or a likelihood term.
