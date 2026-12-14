---
page_type: operations
applies_to: Jarvis-HEP 2.1.5
sources:
  - tex: 05-task-yaml
  - tex: 33-cli
  - cmd: Jarvis validate -h
  - cmd: Jarvis man -h
  - code: Jarvis-HEP/jarvishep2/cli/run.py
  - code: Jarvis-HEP/jarvishep2/man_codes.py
---

# Validate a Task Card

`Jarvis validate` checks a task card against the full YAML contract. It starts no Redis server, no Worker and no Archiver, so it costs a few seconds. Validate each card before you run it.

## Validate a card

- `Jarvis validate <card>.yaml` checks the card and prints a report.
- `Jarvis validate <card>.yaml --strict` also fails on warnings.
- `Jarvis validate <card>.yaml --json` prints the report as one JSON object.

`Jarvis run` and `Jarvis check` do the same checks before they start anything. The validation is the first step of each run. `Jarvis validate` lets you do this step alone.

The check has five layers, in a fixed order: parse, character gate, normalization, schema and contracts. [The Task Card](yaml_overview.md#how-jarvis-hep-loads-a-card) explains each layer. The schema and the contract layers report together, so one report shows all their findings.

## The card passes

A card that passes prints one line. The exit code is `0`.

```text
Config validation successful. The task YAML meets the V2 contract.
```

A card can pass with warnings. The warnings come after the line:

```text
Config validation successful. The task YAML meets the V2 contract.
Config validation warnings (1):
  [warning] JV2-MAP-051  Sampling.Mapper
          nonlinear reparameterization via Mapper ['y'] with Method 'MCMC'; prior remains on Sampling.Variables
          hint: Run: Jarvis man yaml.Sampling
          suggestion: If the mapped parameters are the inference coordinates, include the absolute Jacobian of the transform in LogLikelihood.
```

A warning does not stop a run. It shows a setting that is valid but possibly not what you mean. Read each warning before a long run.

## The card fails

A card that fails prints all problems that the checks found. The exit code is `2`. This card has two mistakes: a misspelled root key and a misspelled method.

```text
Config validation failed (2 error(s), 0 warning(s)):

Error summary (reference only):
+---+-------------+-----------------+--------------------------------------------------------------------------+
| # | Code        | YAML path       | Problem                                                                  |
+---+-------------+-----------------+--------------------------------------------------------------------------+
| 1 | JV2-SCH-001 | $               | Additional properties are not allowed ('Calculator' was unexpected)      |
| 2 | JV2-MTH-003 | Sampling.Method | 'Randon' is not implemented in Jarvis-HEP V2. Available: AMMCMC, Adap... |
+---+-------------+-----------------+--------------------------------------------------------------------------+
This table is only a quick reference. Please consult the Jarvis-HEP YAML settings documentation before editing the task card.

Detailed diagnostics:
  [error] JV2-SCH-001  $
          Additional properties are not allowed ('Calculator' was unexpected)
          hint: Run: Jarvis man yaml.
          suggestion: Remove or rename 'Calculator'. Did you mean 'Calculators'? Allowed keys: Calculators, EnvReqs, LibDeps, Operas, Sampling, Scan.
  [error] JV2-MTH-003  Sampling.Method
          'Randon' is not implemented in Jarvis-HEP V2. Available: AMMCMC, AdaptiveBridson, Bridson, CSV, DEMCMC, DRAM, Dynesty, EnsembleMCMC, Grid, MCMC, MultiNest, PTEnsemble, PTMCMC, Random, ToyMCMC
          hint: Run: Jarvis man sampler
          suggestion: Use a built-in method, or load your own sampler first: Jarvis sampler load <file> (Jarvis sampler list shows loaded samplers).
```

The report has three parts:

- **The count line** gives the number of errors and warnings.
- **The summary table** has one line for each finding. It comes only when the report has more than one finding. The messages in it are cut, so do not fix a card from the table.
- **The detailed diagnostics** give the complete finding. Read this part.

Each finding has these fields:

- **`[error]`, `[warning]` or `[info]`**: the severity. An error fails the card. An `[info]` line is a note. It never fails the card, also with `--strict`.
- **The code**, for example `JV2-MTH-003`. The code does not change between releases, so you can search for it in a CI log.
- **The path**, for example `Sampling.Method`: the location in your card. `$` is the root of the card.
- **The message**: what is wrong. When the valid values are a closed set, the message lists them.
- **`hint`**: where to read more. It is often a `Jarvis man` command.
- **`suggestion`**: what to change, when the validator knows it.
- **`example`**: valid YAML that you can paste. Only some findings have it.

To repair a card:

1. Read the detailed diagnostics.
2. Fix each finding in the card.
3. Run `Jarvis validate` again.
4. Repeat until the card passes.

A parse error is the exception. Jarvis-HEP stops at the parse layer, so a syntax error hides all other findings. Fix it, and the next run shows the rest.

```text
Config validation failed (1 error, 0 warnings):
  [error] JV2-YAML-001  $
          invalid YAML syntax in task YAML /home/you/project/bin/scan.yaml at line 3, column 1: found character '\t' that cannot start any token
          suggestion: Check indentation, list markers, quoting, and ':' placement near the reported location.
```

Only a parse error gives a line number. The other findings give the YAML path.

## Find the explanation of a code

`Jarvis man --code <code>` opens the help page for a code. For example, `Jarvis man --code JV2-MTH-003` shows the table of the valid methods. Add `--json` for a coding agent.

The family in the code tells you which part of the card has the problem, and which page explains it:

| Family | Where | Page |
| --- | --- | --- |
| `JV2-YAML` | The file. The YAML syntax, or a key written two times | [The Task Card](yaml_overview.md) |
| `JV2-ENC` | The file. A key or a text value that is not ASCII | [The Task Card](yaml_overview.md) |
| `JV2-LOAD` | The file. Jarvis-HEP cannot load the card | [The Task Card](yaml_overview.md) |
| `JV2-SCH` | Each block. An unknown key or a wrong type | [The Task Card](yaml_overview.md#checked-keys-and-passed-on-keys) |
| `JV2-ENV` | `EnvReqs` | [EnvReqs](environment.md) |
| `JV2-ARC` | `EnvReqs.V2.archiver` | [EnvReqs](environment.md#archiver) |
| `JV2-MTH` | `Sampling.Method` and the keys of each method | [The Sampling Block](samplers.md), then the page of the method |
| `JV2-BND` | `Sampling.Bounds` of `MultiNest` and `Dynesty` | [MultiNest](../samplers/multinest.md), [Dynesty](../samplers/dynesty.md) |
| `JV2-PLG` | `Sampling.Bounds` of a loaded sampler | [External Samplers](../samplers/external.md) |
| `JV2-VAR` | `Sampling.Variables` | [Variables](variables.md) |
| `JV2-MAP` | `Sampling.Mapper` | [Variables](variables.md#mapper) |
| `JV2-MOD` | `Calculators.Modules`, and the order of all modules (`JV2-MOD-010`) | [Calculators](calculator.md), [Commands and the Workflow](workflow.md#from-modules-to-layers) |
| `JV2-OPR` | `Operas` | [Operas](operas.md) |
| `JV2-UNIT` | `unit` and `unit_policy` in `Operas` | [Units](../package/units.md) |
| `JV2-EXP` | Each expression | [Expressions and Tokens](symbol.md) |

Four families are not about the card:

- `JV2-CLI`: a mistake on the command line, for example no card path.
- `JV2-VAL`: the validator stopped before the end. The card is not validated.
- `JV2-MAN`: a message from `Jarvis man`.
- `JV2-AGENT`: a message from `Jarvis agent`.

Learn two codes by sight:

- **`JV2-SCH-001`** is an unknown key. The suggestion lists all valid keys at that level and the nearest match.
- **`JV2-SCH-003`** is a warning. It tells you that a number is written as text, for example `"20"` or `"1e-5"`. Jarvis-HEP accepts the value, and the suggestion gives the number form.

The character gate also refuses a non-ASCII character that you cannot see, such as a no-break space from a chat window. Put notes in another language in a `#` comment. Comments are not checked.

## Make warnings fail

`--strict` changes each warning to an error. The card then fails with exit code `2`:

```text
Config validation failed (1 error(s), 0 warning(s)):
  [error] JV2-SCH-003  $.Sampling.Bounds.point_number
          numeric string '20' is accepted for compatibility
          hint: YAML may parse scientific notation such as 1e-5 as a string.
          suggestion: Use the canonical numeric form: 20
```

The common warnings are:

- `JV2-SCH-003`: a number written as text.
- `JV2-MAP-050`, `JV2-MAP-051`, `JV2-MAP-052`: a `Mapper` setting that changes the meaning of the prior or of an observable. See [Variables](variables.md#mapper-and-statistical-methods).
- `JV2-MOD-009`: a calculator pool that is smaller than its modes need. See [Calculators](calculator.md).

Use `--strict` before a long production run. `Jarvis run` and `Jarvis check` also accept `--strict`.

## Read the report in a program

`--json` prints the report to standard output as one JSON object. The text report goes to standard error. A CI job can send the standard output directly to a JSON parser.

```json
{
  "issues": [
    {
      "code": "JV2-MTH-003",
      "example": null,
      "hint": "Run: Jarvis man sampler",
      "level": "error",
      "manual_argv": ["Jarvis", "man", "--code", "JV2-MTH-003", "--json"],
      "manual_command": "Jarvis man --code JV2-MTH-003 --json",
      "message": "'Randon' is not implemented in Jarvis-HEP V2. ...",
      "path": "Sampling.Method",
      "suggestion": "Use a built-in method, or load your own sampler first: ..."
    }
  ],
  "metadata": {
    "execution_performed": false,
    "physics_correctness_verified": false,
    "runtime_success_verified": false,
    "scope": "Task-card structure and available configuration semantics",
    "validation_completed": true,
    "limitations": ["..."]
  },
  "ok": false,
  "scan_name": "t",
  "task_yaml": "/home/you/project/bin/scan.yaml"
}
```

The fields:

- `ok`: `true` when the card passes.
- `task_yaml`: the full path of the card.
- `scan_name`: the value of `Scan.name`.
- `issues`: one entry for each finding, with the fields of the text report. `manual_command` and `manual_argv` give the `Jarvis man` command for the code.
- `metadata`: what the check did. `execution_performed` is always `false`.

## Exit codes

- `0`: the card passes. Warnings are possible.
- `2`: the card fails, or the command line is wrong.
- `1`: Jarvis-HEP did not validate the card. The file does not exist (`JV2-LOAD-001`), the file cannot be read (`JV2-LOAD-003`), the loader stopped (`JV2-LOAD-004`), or the validator stopped (`JV2-VAL-001`).

## What a passing card does not prove

`Jarvis validate` checks the card, not the programs. These problems pass validation:

- A calculator program that is not installed, or that crashes.
- A `LogLikelihood` term or a module input that uses a name that no module writes. See [LogLikelihood](likelihood.md#failure-modes).

`Jarvis check` runs the real workflow on a few points and finds these problems. Run it after `Jarvis validate` and before a production run.

## Next steps

- [Check a Calculator Module](../running/check.md): run the workflow on a few points.
- [Command-Line Reference](cli.md): all `Jarvis` commands.
- [The Task Card](yaml_overview.md): the blocks of a card and how Jarvis-HEP loads them.
