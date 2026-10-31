---
page_type: reference
applies_to: Jarvis-HEP 2.1.2
sources:
  - tex: 05-task-yaml
  - cmd: Jarvis man yaml --json
  - cmd: Jarvis man yaml.Scan --json
  - cmd: Jarvis validate -h
  - code: Jarvis-HEP/jarvishep2/process_cleanup.py
---

# The Task Card

A task card is one YAML file that describes one scan. Its top level is a mapping with six keys. This page lists the six keys, tells you the page for each block, and describes the `Scan` block. It also tells you which keys Jarvis-HEP checks and how it loads a card.

This is the smallest card that does useful work. It has the three required blocks and one thing to evaluate:

```yaml
Scan:
  name: quickstart
EnvReqs: {}
Sampling:
  Method: Random
  Bounds:
    point_number: 20
  Variables:
    - name: x
      distribution: {type: Flat, parameters: {min: 0.0, max: 1.0}}
    - name: y
      distribution: {type: Flat, parameters: {min: 0.0, max: 1.0}}
  LogLikelihood:
    - {name: LogL_Z, expression: z}
Operas:
  Modules:
    - name: TrivialEggbox
      operator: jarvishep2.testing.eggbox.eggbox2d_numpy
      input: [{name: x, expression: x}, {name: y, expression: y}]
      output: [{name: z, entry: z}]
```

## Keys

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `Scan` | mapping | none | Yes | The name of the scan |
| `Sampling` | mapping | none | Yes | The method, the variables and the likelihood |
| `EnvReqs` | mapping | none | Yes | The environment checks and the runtime settings (`EnvReqs.V2`) |
| `Calculators` | mapping | none | One of `Calculators` and `Operas` | The external programs that run for each point |
| `Operas` | mapping | none | One of `Calculators` and `Operas` | The Python functions that run inside the Worker for each point |
| `LibDeps` | mapping | none | No | The external tools: paths, builds and registered programs |

A card must contain `Calculators`, `Operas` or both. A card that evaluates nothing is not a scan. `EnvReqs: {}` is a valid block. It uses the default runtime settings.

Each block has its own page:

| Block | Page |
| --- | --- |
| `Scan` | This page |
| `Sampling` | [The Sampling Block](samplers.md) |
| `Sampling.Variables` | [Variables](variables.md) |
| `Sampling.LogLikelihood` | [LogLikelihood](likelihood.md) |
| `Sampling.Bounds` | The page of each method in [Samplers](../samplers/index.md) |
| `EnvReqs` | [EnvReqs](environment.md) |
| `Calculators` | [Calculators](calculator.md) |
| `Operas` | [Operas in the Task Card](operas.md) |
| `LibDeps` | [LibDeps](library.md) |

Three pages apply to all blocks. [Expressions and Tokens](symbol.md) describes each `expression:` field and each path token. [Commands and the Workflow](workflow.md) describes the order of calculators and operas for one point. [Validate a Task Card](validation.md) explains the validation report.

To read the same index in the shell, run `Jarvis man yaml`. Each block has a deeper entry, for example `Jarvis man yaml.Scan`.

## Scan

```yaml
Scan:
  name: EggBox_Dynesty
```

`Scan` has one key:

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `name` | string | none | Yes | The identity of the scan |

The scan name sets these items:

- The output directory `outputs/<name>/` in the project root.
- The log directory `logs/<name>/` and the image directory `images/<name>/`.
- The `<scan>` part of each process title. `Jarvis ps` and `Jarvis monitor` list the scan by this name.

Two scans with the same name cannot run at the same time. Jarvis-HEP refuses the second scan before it writes a file. A scan of another user with the same name does not block your scan.

`Scan` accepts no other key. You cannot set an output directory in the card. The outputs always go to `<project-root>/outputs/<Scan.name>/`. [Core Concepts](../tutorial/concepts.md#the-project-root) explains how Jarvis-HEP finds the project root.

## Checked keys and passed-on keys

Jarvis-HEP checks each key that it acts on. It does not check a key that it only passes to another program.

Jarvis-HEP checks these keys. An unknown key in them stops the load:

- The six top-level keys.
- All keys under `EnvReqs.V2`.
- The `Bounds` block of each built-in method. A misspelled `Bounds.radus` on a `Bridson` card stops the load and names the correct key.

Jarvis-HEP passes these keys on without a check:

- On a `Dynesty` or `MultiNest` card, the maps `sampler`, `run_nested`, `first_update`, `live_points`, `logl_args`, `logl_kwargs`, `ptform_args`, `ptform_kwargs` and `use_pool` under `Bounds`. When the scan starts, Jarvis-HEP gives each key that `dynesty` accepts to `dynesty`. It drops each other key and writes a warning on the screen and in `sampler.log`.
- The keys inside `EnvReqs.Python` and `EnvReqs.CERN_ROOT`.

!!! warning "CAUTION"
    A misspelled key in a passed-on map does not stop the scan. The setting has no effect. Read the first screen of a `Dynesty` or `MultiNest` run and look for the line `ignoring unknown constructor key`.

The schema calls a checked block *closed* and a passed-on block *delegated*. `Jarvis man <topic> --json` shows the word in the `zone` field.

## How Jarvis-HEP loads a card

`Jarvis validate`, `Jarvis check` and `Jarvis run` send each card through the same five layers, in this order. The first layer that fails tells you the kind of fix.

1. **Parse.** A safe YAML loader reads the file. The top level must be a mapping. A failure here is a syntax problem (`JV2-YAML-001`). A key that you write two times in one mapping fails with `JV2-YAML-003`.
2. **Character check.** Each key and each string value must be ASCII (`JV2-ENC-001`). This check finds a curly quote or a full-width colon that you pasted from a chat window.
3. **Defaults.** Jarvis-HEP fills in the default values. It writes the project root, the output root and the scan name into the card.
4. **Schema.** Jarvis-HEP checks the structure and the type of each key. This layer finds an unknown key or a text where a number must be (`JV2-SCH-*`).
5. **Contracts.** Jarvis-HEP checks the rules that a schema cannot express. For example, `min` is less than `max`, the method has its required keys, each path resolves and each expression compiles.

Layers 4 and 5 write one combined report. You see the schema errors and the contract errors together.

## Failure modes

Each failure below stops the load. `Jarvis validate` exits with code 2. [Validate a Task Card](validation.md) explains the report and lists all code families.

- **No `Scan.name`.** `JV2-SCH-001` at `$.Scan` with the message `'name' is a required property`.
- **An extra key under `Scan`.** `JV2-SCH-001` at `$.Scan` with the message `Additional properties are not allowed ('output' was unexpected)`. The suggestion reads `Allowed keys: name.`
- **A misspelled top-level key.** `JV2-SCH-001` at `$` with the message `Additional properties are not allowed ('Calculater' was unexpected)`. The suggestion gives the nearest legal key and the six legal keys.
- **No `Calculators` and no `Operas`.** `JV2-SCH-001` at `$` with the message `is not valid under any of the given schemas`. The suggestion reads `add one of the alternative required fields: Calculators, Operas.`
- **A live scan has the same name.** `Jarvis run` stops with `a Jarvis scan named '<name>' is already running`. The message gives the `Jarvis monitor` and `Jarvis ps` commands for the running scan.
- **Orphan processes of an old scan with the same name.** `Jarvis run` stops with `a stale Jarvis runtime named '<name>' still has orphan processes`. Clean them with `Jarvis kill <scan> --yes`, or continue the old scan with `--resume`.

## Not in this block

- **`Utils`** is not a top-level key. Built-in functions for expressions are in [Expressions and Tokens](symbol.md).
- **`Likelihood`** is not a top-level key. Write the likelihood terms under `Sampling.LogLikelihood`.
- **An output path** is not a key. The outputs go to `<project-root>/outputs/<Scan.name>/`.
- **Sampler settings** such as `point_number`, `seed` or `radius` are not keys of `Sampling`. Write them under `Sampling.Bounds`. A `Sampling.seed` key stops the load with `JV2-MTH-001` and the message `Sampling.seed is not a V2 setting; place it under Sampling.Bounds.seed`.
