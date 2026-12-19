---
page_type: operations
applies_to: Jarvis-HEP 2.1.5
sources:
  - code: Jarvis-HEP/jarvishep2/runtime/_resume_service.py
  - tex: D-troubleshooting
  - cmd: Jarvis man -h
  - cmd: Jarvis redis -h
  - cmd: Jarvis validate -h
---

# Troubleshooting

Use this page when a scan does not start, when points fail, or when a resume or an output is wrong. The sections follow the order of a run: the early problems come first. Find what you see in the headings, and do the steps.

For a wrong figure, see [Plot Troubleshooting](../jarvisplot/faq-troubleshooting.md).

## Start with the validation report

Each `Jarvis run`, `Jarvis check` and `Jarvis validate` checks the card before the scan starts. The report names the wrong key and the reason. It often gives the correct YAML.

1. Check the card:

    ```bash
    Jarvis validate <card>.yaml
    ```

2. For each `JV2-` code in the report, open its manual page:

    ```bash
    Jarvis man --code JV2-MTH-003
    ```

3. Correct the card and check it again until the report has no error.

See [Validate a Task Card](../core/validation.md). The problems below remain after a clean validation.

## The scan does not start

### `Run failed: no Redis server program found on PATH`

Jarvis-HEP starts its own Redis for each scan, but it cannot find the program. You do not need a Redis service.

1. Run `Jarvis redis install`. It prints the installation command for your system.
2. Install Redis.
3. Run `Jarvis redis check`.

See [Installation](../tutorial/Installation.md#install-redis).

### `this Redis version is too old; Jarvis requires Redis >= 6.2`

`Jarvis redis check` prints this message. The `redis-server` on `PATH` is older than 6.2.

1. Install a newer Redis, or Valkey, with the commands of `Jarvis redis install`.
2. Put its directory first on `PATH`.
3. Run `Jarvis redis check` again.

### `Redis port 127.0.0.1:<port> is already used by another program`

Another program uses the Redis port of the card.

- Remove `EnvReqs.V2.redis.port` from the card. A card that loads the shared settings of the project then moves to a free port.
- Or stop the other program.

See [EnvReqs](../core/environment.md#redis).

### `JV2-MTH-003`: the method is not implemented

The name in `Sampling.Method` has a typo, or Jarvis-HEP does not have this method. The error lists each name that this installation accepts, also the samplers that you loaded.

- `Method names are case-sensitive; write <Name>`: only the case of the letters is wrong. Write the name as shown.
- A sampler that you wrote is not loaded for this user on this computer. Load it with `Jarvis sampler load <file>`. `Jarvis sampler list` shows the loaded samplers.

See [Write and Load Your Own Sampler](../samplers/external.md#load-the-file).

### `Run failed: External sampler names conflict with Jarvis-HEP built-in methods`

A sampler that you loaded has the same name as a built-in method.

1. Run the command in the message: `Jarvis sampler remove <name> --yes`.
2. Load the sampler again with a different name.

### `Run failed: existing scan has no usable source binding`

A scan with this `Scan.name` exists, and it uses your own sampler.

- Add `--resume` to continue the scan.
- Or give the scan a new name.

### `Library '<name>' command failed (exit <n>)`

A command in `installation.commands` of this `LibDeps` module returned an error. The message names the log file, by default `deps/build/logs/library-<name>.log`. This file holds each command, its output and its exit code.

1. Read the log file.
2. Correct the command, or the build of the tool.

See [LibDeps](../core/library.md#build-a-tool).

### `JV2-MOD-010`: the order of the modules is not possible

Jarvis-HEP makes the order of the modules from the card. The message names the modules and the cause:

- **A name in `required_modules` is unknown.** Correct the name.
- **Two modules wait for each other.** Remove one of the two connections.
- **Two modules write the same observable or file, and a third module reads it.** Give the two outputs different names.

See [Commands and the Workflow](../core/workflow.md#from-modules-to-layers).

### `FileNotFoundError` for a registered executable

Jarvis-HEP checks each `registered_executables[].source` after the build of the libraries, before a Worker starts. The path is wrong. Correct the path. See [LibDeps](../core/library.md#registered_executables).

### `Unknown LibDeps reference '${LibDeps:<name>}'`

The name is not in `LibDeps.Modules`. A typo or a different case is the usual cause. `Jarvis validate` does not examine these references, but `Jarvis check` stops on them at once. Correct the name.

### An error about a top-level `Runtime` block or an unknown `EnvReqs.V2` key

The settings of the run are in `EnvReqs.V2`, and it has a closed set of keys. Move the key there, or correct its name. See [EnvReqs](../core/environment.md#v2).

## Points fail or the scan is wrong

<span id="a-module-runs-last-or-at-the-same-time-as-a-module-that-it-must-follow"></span>

### A module runs before a module that it must follow, or at the same time

Jarvis-HEP reads the order from the inputs and outputs in the card. A file that a command reads, but that the card does not name, gives no order.

1. Draw the flowchart. See [Commands and the Workflow](../core/workflow.md#see-the-plan-the-flowchart).
2. Compare the layers with your plan.
3. For an opera, write each value that it reads in its `input` list.
4. For a calculator, add the earlier module to `required_modules`.

### Fewer points than requested

A `selection` removes proposed points. For each fixed-set method, a removed point uses a part of the budget. See [The Sampling Block](../core/samplers.md#selection).

### Each point fails at once

Read the log of one failed point. See [Logs](../running/logging.md). The usual causes:

- A command is not found in the environment of the Worker. See [Calculators](../core/calculator.md#env_setup).
- An `entry` path is wrong. See [File Formats](../core/io_summary.md#when-something-is-missing).
- The likelihood uses an observable that no module makes. See [LogLikelihood](../core/likelihood.md#points-without-a-value).

To test the workflow on a few points, use `Jarvis check`. See [Check a Calculator Module](../running/check.md).

### An opera runs but gives no value

The `output` list of the module is missing or empty. Jarvis-HEP discards each key that you do not list. See [Operas in the Task Card](../core/operas.md#inputs-and-outputs).

### `Operas module 'X' requires dict output`

The `operator` of the module returns a number. The operator of a module must return a mapping.

- Use the function inside an expression.
- Or use a function that returns `{"name": value}`.

See [Operas in the Task Card](../core/operas.md#opera-or-calculator).

### `LogL = -inf` for points that look correct

A limit curve returned `nan`, because the point is outside the range of the curve. In an MCMC or a nested scan, the point fails with `invalid log density: nan; expected a real number or -inf`. With the other methods, the term becomes −∞.

1. Compare the mass of the point with the range of the curve.
2. Compare the units with the contract of the function. See [Units](../package/units.md).

### `JV2-EXP-001` that names a `namespace.function`

No installed package gives this function in a new process.

- Register the file with `Jarvis operas load`.
- Or install the package that gives the function.

`Jarvis operas list` shows the available functions. See [Use the Jarvis-Operas Registry](../package/jarvis-operas.md).

### `Run failed: Worker 0 initialization failed: ...`

A Worker cannot start. The usual cause is an `Operas.Modules[].operator` that Jarvis-HEP cannot import or find in the registry. The message names it. Correct the name, or register the function.

A Worker that does not report in two minutes stops the run with `Worker initialization timed out after 120s`.

### `TimeoutError` when a Worker gets a calculator slot

The pool of the calculator was full for 30 seconds.

- Increase the pool in `Calculators.Pools`.
- Or decrease `workers`.

See [Performance](../advanced/performance.md#calculator-pools).

<span id="unknown-io-type-name-for-input-registered"></span>

### `unsupported input format '<name>'; Portal supports: ...`

`Jarvis validate` reports this as `JV2-SCH-002`. The installed Jarvis-HEP-Portal does not have this file format. Use a name from the list. To see the formats, run `Jarvis portal man`. See [File Formats](../core/io_summary.md).

### A pack does not build again after you change its installation

The `installation` commands cannot run two times. They run in a pack that holds the earlier build. Make the commands safe to run again. See [Calculators](../core/calculator.md#clone_shadow-and-installation).

### The scan is much slower than `workers` lets you expect

Read `Jarvis monitor`. Look for a full pool, an empty queue or a long archive queue. See [Monitor and Stop a Scan](../running/monitoring.md#find-the-problem) and [Performance](../advanced/performance.md).

### `Dynesty` or `MultiNest`: `logz` does not settle

1. Read `eff(%)` on the progress line.
2. If `eff(%)` is normal, a calculator sometimes gives −∞. This slows the convergence, and no `Bounds` setting corrects it. Make the calculator reliable.
3. If `eff(%)` is low, try `sample: rwalk` or `sample: rslice`, or more live points.

See [Dynesty](../samplers/dynesty.md#reading-the-log).

### `Dynesty`: a key that you set is not in the log

Read the first screen of the run. Jarvis-HEP drops a key in `sampler` or `run_nested` that `dynesty` does not accept, and prints a warning that names it. The line `run_nested kwargs` in `sampler.log` lists the keys that the engine got.

## Resume and outputs

<span id="checkpoint-rejected-at-start-and-the-scan-starts-again"></span>

### `Checkpoint sampler state rejected (starting fresh)`

1. Stop the scan. The new run can append rows to the old database.
2. Keep a separate copy of the output.
3. Check the cause in the log. Restore the matching inputs and checkpoint from a backup if available.

See [Checkpoint and Resume](../running/checkpoint.md#when-jarvis-hep-rejects-the-checkpoint) for the checks and recovery options.

### `sampler checkpoint configuration differs from the current scan`

The `Sampling` block changed after the checkpoint. Jarvis-HEP does not resume the scan. The message is the last line of a Python error report. See the table in [Checkpoint and Resume](../running/checkpoint.md#when-jarvis-hep-rejects-the-checkpoint).

- For a new plan, use a new `Scan.name`.
- For the same plan, restore the card before the next run.

<span id="resume-requested-without-statepkl-starting-fresh"></span>

### `Run failed: sampler checkpoint missing: ...`

You gave `--resume`, but the scan has no checkpoint for this `Method`. Check the scan name, method and project root. For a fresh run, use a new scan name without `--resume`.

### Two rows in `samples.csv` have the same `uuid`

You resumed the scan, or you started it again over an existing `DATABASE/`. Jarvis-HEP keeps all rows. Check that rows with the same UUID agree before you count a point once. See [Scan Outputs](../running/outputs.md#read-the-results-in-python).

### `JV2-UNIT-004` at start, and the run stops with exit code 2

The card has a unit module, and a checkpoint exists. The `Operas` block, the `Sampling` block, a contract or the version of Jarvis-Operas changed.

- Use a new `Scan.name`.
- Or move `outputs/<scan>/DATABASE/` to a different location, delete `checkpoints/<scan>/` and run again without `--resume`.

See [Units](../package/units.md#resume-a-scan-with-units).

### Exit code 1, but the results exist

Some points failed, and Jarvis-HEP archived them as failed records. Count them in `run_summary.json`. See [Command-Line Reference](../core/cli.md#exit-codes).

### The files of a point are missing

Its bucket is packed. Look inside `SAMPLE/<bucket>.tar.gz`. The database records give the paths. See [Scan Outputs](../running/outputs.md#find-the-files-of-one-point).

### `Jarvis plot` stops with exit code 2

You gave a task card, not a Jarvis-PLOT scene. Run the command that the message names, `Jarvis gen-plot-yaml <card>`, and draw the scene that it writes. See [Plot Troubleshooting](../jarvisplot/faq-troubleshooting.md#the-draw-stops-before-a-figure).

## Next steps

- [Validate a Task Card](../core/validation.md): read the report and the codes.
- [Logs](../running/logging.md): find the log of a failed point.
- [Plot Troubleshooting](../jarvisplot/faq-troubleshooting.md): when a figure is wrong.
