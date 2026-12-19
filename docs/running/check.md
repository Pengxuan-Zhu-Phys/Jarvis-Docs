---
page_type: operations
applies_to: Jarvis-HEP 2.1.5
sources:
  - code: Jarvis-HEP/jarvishep2/runtime/_resume_service.py
  - code: Jarvis-HEP/jarvishep2/runtime/_scan_driver.py
  - tex: 32-check-modules
  - cmd: Jarvis check -h
---

# Check a Calculator Module

A scan can run for hours. A wrong `entry` path or a wrong command fails each point, and you see this only when the first results come back. `Jarvis check` runs the full chain of the card on a few points: calculators, operas and the likelihood. It shows each record of each point on the screen.

Run `Jarvis check` before each new scan, and after each change to a command, a `Dump` or an `entry`.

## Run the check

```bash
Jarvis check task.yaml
```

The command is the only switch. No key in the card turns the check on. The card that you check is the card that you give to `Jarvis run` later.

The options:

- `--timeout <seconds>`: the time limit for the check points to complete. It replaces `check_modules.timeout_sec` for this command only. The default is 120.
- `--strict`: treat each validation warning as an error.
- `--skip-library-installation`: do not build `LibDeps`. Each library path must exist.
- `--console-level <level>`: the lowest level on the screen. The default is `DEBUG`. The log files always keep `DEBUG`.
- `--silence`, `-s`: no output on the screen. The log files are still written.

`Jarvis check` always uses one Worker. It ignores `EnvReqs.V2.workers`.

## Set the number of points

The check reads its settings from `EnvReqs.V2.check_modules`:

```yaml
EnvReqs:
  V2:
    check_modules:
      data: "&J/data/check_points.csv"   # fixed points
      n_samples: 10                      # points to draw without a CSV
      timeout_sec: 120                   # time limit, in seconds
```

| Key | Default | Meaning |
| --- | --- | --- |
| `data` | `&J/data/check_modules_points.csv` | A CSV of fixed points |
| `n_samples` | `10` | The number of points to draw if the CSV does not exist |
| `timeout_sec` | `120` | The time limit. A check that completes sooner stops sooner |

## Use fixed points from a CSV

If the file in `data` exists, the check uses its points.

!!! warning "CAUTION"
    A check CSV holds u-space coordinates from 0 to 1, not physical values. The value `0.5` is the middle of the range of a variable. See [Core Concepts](../tutorial/concepts.md#u-space). The only exception is a card with `Method: CSV`.

The header has one column for each variable in `Sampling.Variables`. A `uuid` column is optional. For two variables `x` and `y`, each with the range 0 to 5:

```text
x,y
0.5,0.5
0.0,1.0
```

In a live check, these rows became the points (2.5, 2.5) and (0.0, 5.0).

For a card with `Method: CSV`, the check CSV holds physical values, as the source file of the scan does. Jarvis-HEP reads the parameter columns and the UUID column that the card sets. See [CSV](../samplers/csv.md).

## Use drawn points

!!! warning "CAUTION"
    With `Method: CSV`, use a fixed check file if the scan has fewer rows than `n_samples`. Otherwise the check can add points with empty parameter sets.

If the file in `data` does not exist, Jarvis-HEP draws `n_samples` points. The screen shows:

```text
Jarvis check: CSV not found (configured as '&J/data/check_modules_points.csv'); drawing 3 smoke point(s) from Sampling.Method='ToyMCMC'
Jarvis check: prepared 3 sampler-drawn smoke point(s)
```

- `Random`, `Grid`, `Bridson` and other methods that propose points by themselves give their first points.
- MCMC and nested methods need results before they can propose a point. For these methods, the check draws uniform points in u-space. Use a nonzero `Bounds.seed` to repeat these draws. A card without `Method` gets the same uniform points.

## Read the result

For each point, the screen shows the inputs, each calculator or opera call with its output, the observables and the likelihood. Each point ends with a summary:

```text
Sample SUMMARY
========================================================================
x                                                       0.014495
y                                                       2.273687
uuid                        e0dbc5aa-b335-f8ea-2029-85e12f9dd170
z                                                      31.257423
LogL_Z                                                -23.627709
LogL                                                  -23.627709
========================================================================
Sample closed
```

Compare the observables with the values that you expect. Then start the scan.

## Where the check writes its files

The check keeps its points apart from the points of a scan:

- `outputs/<scan>/SAMPLE/test/`: the directory of each point.
- `outputs/<scan>/DATABASE/test/`: `samples.csv` and `samples.hdf5`.
- `checkpoints/<scan>/<Method>/check/`: the checkpoint of a method that you load with `Jarvis sampler`.

The check makes no figures. The database and the checkpoint of the scan do not change.

A second check can use the same point index and UUID again. To compare two checks, save the first results separately. Use a different `Scan.name` for the second check.

## When the check stops

- **The card has an error.** The check validates the full card, as `Jarvis run` does, also with a CSV. Fix the error first. See [Validate a Task Card](../core/validation.md).
- **A misspelt `Method`.** Validation does not stop it here. The check stops when it makes the sampler, with exit code 2 and the list of methods:

    ```text
    Sampling.Method 'ToyMCMCX' is not implemented in Jarvis-HEP V2 yet. Available: AMMCMC, AdaptiveBridson, Bridson, ...
    ```

- **A point fails.** Read the log of the point. See [Logs](logging.md).

!!! tip "TIP"
    Keep `data/check_modules_points.csv` in the project, with two or three points whose results you know. Then you need no `check_modules` block. After you build a calculator again, one check against the known values shows if the physics changed.

## Next steps

- [Command-Line Reference](../core/cli.md): all options of `Jarvis run`.
- [Monitor and Stop a Scan](monitoring.md): follow the scan after you start it.
- [Logs](logging.md): find the cause of a failed point.
