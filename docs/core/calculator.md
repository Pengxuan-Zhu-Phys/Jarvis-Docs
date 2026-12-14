---
page_type: reference
applies_to: Jarvis-HEP 2.1.5
sources:
  - tex: 13-calculators
  - cmd: Jarvis man calculator
  - cmd: Jarvis man calculator.module
  - cmd: Jarvis man calculator.execution
  - cmd: Jarvis man calculator.modes
  - cmd: Jarvis man calculator.pools
  - code: Jarvis-HEP/jarvishep2/calculator_modes.py
  - code: Jarvis-HEP/jarvishep2/calculators/runtime_preparer.py
  - code: Jarvis-HEP/jarvishep2/env_setup.py
---

# Calculators

A calculator is an external program, for example a spectrum generator or an analysis tool. Each entry in `Calculators.Modules` gives one program: where it is, how to keep its runs apart, and its environment. It also gives the cycle that each point goes through: write the input files, run the commands, read the output files.

The file formats have their own page, [File Formats](io_summary.md). The order of the modules is on [Commands and the Workflow](workflow.md).

## Keys

The `Calculators` block has two keys:

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `Modules` | list | none | Yes | One entry for each program |
| `Pools` | mapping | none | No | The maximum number of runs at the same time, for each module, for all Workers together |

The keys of one entry in `Modules`:

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `name` | string | none | Yes | The module name. It is unique and has no dot |
| `required_modules` | list | `[]` | No | Modules that must run first, in addition to the modules that Jarvis-HEP finds from the inputs and outputs. See [Commands and the Workflow](workflow.md#from-modules-to-layers) |
| `path` | string | `execution.path`, then `.` | No | The directory where the commands run. With `clone_shadow: true`, it contains `@PackID` |
| `source` | string | none | No | With `clone_shadow`, the tree to copy. Without it, the tool that gets a link in the point directory |
| `symlink_name` | string | the module name | No | The name of that link |
| `clone_shadow` | boolean | `false` | No | `true` gives each slot its own copy of the tool |
| `timeout` | number > 0 | none | No | The time limit in seconds for all `execution` commands of one run together |
| `make_parallel` | integer | `1` | No | The pool size when `Pools` has no entry for this module |
| `env_setup` | list | `[]` | No | Scripts to source before the commands run |
| `selection` | expression | none | No | If it is false for a point, the module does not run for that point |
| `installation` | list | `[]` | No | Commands that build one slot. They run again only when the build settings change |
| `initialization` | list | `[]` | No | Commands that run before each run of the module |
| `execution` | mapping | `{}` | No | The commands and the input and output files of each run |
| `modes` | list | none | No | Several builds that share one set of slots. Not together with `execution` |

`Jarvis man calculator.module` shows the same list.

## The cycle of one run

Each Worker keeps one instance of each calculator for its full life. It reads the templates and sources the `env_setup` scripts one time. For each run, the Worker does these steps:

1. It waits for a free slot in the pool of the module. The slot has a number, the pack ID, from `001` to the pool size.
2. It prepares the slot. The first time, it builds the slot with `installation`. Without `clone_shadow`, it makes a link to `source` in the point directory.
3. It runs the `initialization` commands.
4. It writes each file of `execution.input`.
5. It runs each command of `execution.commands`, one after the other, inside the `timeout`.
6. It reads each file of `execution.output`. The values go into the observables of the point.
7. It releases the slot, also after a failure.

A non-zero exit code, a timeout or a file error fails the point. It does not stop the scan.

## Pools

```yaml
Calculators:
  Pools:
    SPheno: 8       # at most 8 SPheno runs at the same time, all Workers
    MadGraph: 2
```

Each key of `Pools` is the `name` of a module. Redis keeps the count for all Workers together. A Worker that needs a slot waits until a slot is free. After 30 seconds without a slot, the point fails. The minimum value is 1.

Give each expensive calculator a pool. Set the size to the number of runs that the machine supports: licenses, memory and disk speed. Then you can run more Workers than one tool supports.

!!! note "NOTE"
    A key of `Pools` that is not a module name gives `JV2-MOD-008`.

## execution

This is a complete calculator from a live run. `addone.py` reads `v` from a JSON file and writes `v + 1` to `res.v` in another JSON file:

```yaml
Calculators:
  Pools:
    StepA: 2
    StepB: 1
  Modules:
    - name: StepA
      path: "&J/calc"
      timeout: 30
      execution:
        commands:
          - cmd: python3 addone.py @Sdir/a_in.json @Sdir/a_out.json
        input:
          - name: a_in
            path: "@Sdir/a_in.json"
            type: JSON
            actions:
              - type: Dump
                variables:
                  - {name: v, expression: "2*x"}
        output:
          - name: a_out
            path: "@Sdir/a_out.json"
            type: JSON
            variables:
              - {name: a, entry: res.v}
    - name: StepB
      path: "&J/calc"
      required_modules: [StepA]
      execution:
        commands:
          - cmd: python3 addone.py @Sdir/b_in.json @Sdir/b_out.json
        input:
          - name: b_in
            path: "@Sdir/b_in.json"
            type: JSON
            actions:
              - type: Dump
                variables:
                  - {name: v, expression: a}
        output:
          - name: b_out
            path: "@Sdir/b_out.json"
            type: JSON
            save: true
            variables:
              - {name: b, entry: res.v}
```

The keys of `execution`:

| Key | Type | Meaning |
| --- | --- | --- |
| `path` | string | The directory of the commands, if the module has no `path` |
| `commands` | list | Strings, or `{cmd, cwd}` mappings. They run one after the other. `cwd` is relative to the module `path`, and the default is the module `path` |
| `input` | list | The files that the Worker writes before the commands run |
| `output` | list | The files that the Worker reads after the commands end |

Tokens and registered program names are replaced in `cmd` and `cwd`. See [Expressions and Tokens](symbol.md).

Each file entry has a `name`, a `path`, a `type` and the format keys. The input entries have `actions`, for example `Dump` or `Replace`. The output entries have `variables`, each with a `name` and the place of the value in the file. Jarvis-Portal reads and writes the files. The `type` names a Portal format: `CSV`, `DAT`, `JSON`, `SLHA`, `TSV`, `Text`, `Wolfram` or `xSLHA`. [File Formats](io_summary.md) gives the keys of each format.

A `Dump` variable with an `expression` writes the calculated value. A variable without an expression writes the observable with the same name.

## save

By default, Jarvis-HEP keeps no file that a calculator reads or writes. Set `save: true` on a file entry to keep a copy in the directory of the point, `SAMPLE/<bucket>/<uuid>/`:

- A copy keeps its file name. If that name is already in use, the copy is `<file>@<Module>`, for example `b_out.json@StepB`.
- The `name` of a saved entry becomes an observable that holds the path of the copy. In the example, the column `b_out` of `samples.csv` holds `.../b_out.json@StepB`.
- An output entry without `save` also gets a path observable. The file is then in the hidden directory `.temp/` of the point.

!!! tip "TIP"
    Save only the files that you need to examine a point again without a new run, for example the spectrum file. With one million points, each saved file becomes one million files.

## clone_shadow and installation

Without `clone_shadow`, all runs use the same installed tool. This is correct for a tool that does not write into its own directory.

Some tools write into their own directory, for example MadGraph. Two runs at the same time then damage the files of each other. Set `clone_shadow: true`. Each slot then gets its own copy:

```yaml
- name: MadGraph
  clone_shadow: true
  source: "&J/External/MG5"
  path: "&J/packs/MG5-@PackID"
  installation:
    - cmd: "cp -r ${source}/* ${path}/"
      cwd: "${path}"
  initialization:
    - cmd: "./bin/compile"
      cwd: "${path}"
```

- The slot directories stay between points, Workers and scans.
- `${source}` and `${path}` are valid only in `installation` and `initialization`.
- A successful `installation` writes a stamp in the slot. The next runs use the slot while the stamp agrees with `path`, `source` and `installation`. If you change one of them, Jarvis-HEP builds each slot again at its next use.
- To build each slot again, start the run with `JARVIS_FORCE_CALC_INSTALL=1` in the environment.
- The `installation` log is `Installation_<module>-<PackID>.log` in the slot directory.

!!! warning "CAUTION"
    A new build runs in a directory that already holds the old build, or the remains of an interrupted build. Write `installation` commands that give the same result when they run two times. A copy that overwrites is correct. An append, a `patch` or a `configure` that fails on a second run is not correct.

## modes

Use `modes` for one tool that you build in different ways, for example Prospino for gluino pairs and for squark pairs. The modes share the slots of their parent:

```yaml
- name: Prospino
  path: "&J/calculators/runtime/Prospino/@PackID"
  clone_shadow: true
  modes:
    - name: ng
      installation: ["./configure ng && make"]
      execution:
        commands: ["./prospino ng"]
    - name: ns
      installation: ["./configure ns && make"]
      execution:
        commands: ["./prospino ns"]
```

- Each mode is a module with the name `Parent.mode`, here `Prospino.ng` and `Prospino.ns`. In `required_modules`, `Prospino` means all modes, and `Prospino.ng` means one mode.
- The parent has `clone_shadow: true` and a `path` with `@PackID`. It has no `execution`. Each mode has its own `execution`.
- A mode can also set `env_setup`, `timeout`, `selection` and `required_modules`.
- The parent `installation` is the shared base build. A mode `installation` runs when a slot changes to that mode. Before each run, the parent `initialization` runs, then the mode `initialization`.
- The pool has the parent name, for example `Pools: {Prospino: 4}`. A pool of the number of modes plus the number of Workers prevents most new builds. A smaller pool gives the warning `JV2-MOD-009`.

## env_setup

```yaml
- name: RivetAnalysis
  env_setup:
    - source: "&J/External/Rivet/rivet_env.sh"
```

Each entry is a mapping with `source`, the path of a shell script. At the first use, the Worker runs `source <script> && env` in a separate shell. It keeps the resulting environment for its full life. Each script thus runs one time for each Worker, not for each point. All commands of the module run in this environment.

An entry that is not a mapping, or that has no `source`, is ignored. `Jarvis validate` does not examine the script. A script that does not exist or that fails stops the scan when the Workers start:

```text
Run failed: Worker 0 initialization failed: FileNotFoundError: env_setup source script does not exist: /home/you/project/calc/nothere.sh
```

## Find the cause of a failed run

The log of each point holds each command, its directory, its screen output, its exit code and its time. Do these steps:

1. Find the UUID of the failed point in `samples.csv`. Its `status` is `Failed`.
2. Open `SAMPLE/<bucket>/<uuid>/Sample_running.log`. If the bucket is packed, extract it from `SAMPLE/<bucket>.tar.gz` first.
3. Find the `Command failed` block. It gives the exit code, the module, the slot, the directory and the command.
4. Run the command by hand in that directory.

A timeout gives this block:

```text
Error during execution: Command failed [execution#00001]
  rc=-15 timeout=True dur=1.994s
  module=StepA pack_id=001
  cwd=/home/you/project/calc
  cmd=sleep 5
```

The `timeout` is one time limit for all commands of one run. At the limit, the process group gets SIGTERM, then SIGKILL. The point fails, and the slot is released.

## Failure modes

- **A module name with a dot.** `JV2-SCH-001` and `JV2-MOD-001`. The dot separates a module from its mode.
- **Two modules with the same name.** `JV2-MOD-003`.
- **A multi-mode parent with `execution`.** `JV2-SCH-001` and `JV2-MOD-002`. Move `execution` into each mode.
- **Two modes with the same output name.** `JV2-MOD-004`.
- **A wrong mode name in `required_modules`, for example `Prospino.nx`.** `JV2-MOD-005` with the nearest name.
- **A pool key that is not a module name.** `JV2-MOD-008` with the nearest name. A mode name as a pool key gives `JV2-MOD-007`.
- **An unknown file `type`.** `JV2-SCH-002`, for example `unsupported input format 'Json'; Portal supports: CSV, DAT, JSON, SLHA, TSV, Text, Wolfram`. The names are case-sensitive.
- **`timeout: 0`.** `JV2-SCH-001`. The value must be more than 0.
- **An unknown name in `required_modules`, a cycle, or one name from two modules.** `JV2-MOD-010`, for example `Module 'HiggsTools' requires unknown module 'Spheno'`. See [Commands and the Workflow](workflow.md#from-modules-to-layers).
- **A missing `env_setup` script.** The scan stops with `Run failed: Worker 0 initialization failed: FileNotFoundError: env_setup source script does not exist`.
- **All points fail.** `Jarvis run` exits with code 1, and the summary gives `samples failed`. Find the cause in the log of one point.

## Not in this block

- **The build of the tools** is in [LibDeps](library.md).
- **The registered program names** are in `LibDeps.registered_executables`. See [LibDeps](library.md).
- **Python functions in the workflow** are [Operas](operas.md).
- **The number of Workers** is `EnvReqs.V2.workers`. See [EnvReqs](environment.md).
