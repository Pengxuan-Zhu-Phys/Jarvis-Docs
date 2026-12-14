---
page_type: operations
applies_to: Jarvis-HEP 2.1.5
sources:
  - tex: 38-logging
  - tex: 33-cli
  - cmd: Jarvis run -h
  - code: Jarvis-HEP/jarvishep2/logging/toplevel.py
---

# Logs

A scan has many processes that write at the same time. When a point fails, you must find which process wrote a line, how serious it is, and where the details are. Jarvis-HEP writes all logs in one format, and each component writes to its own file.

There are two layers:

- **The process layer**: one file for each component of the run, and the screen. It holds the important events only.
- **The sample layer**: one file for each point, with all details. Use it to find why a point failed.

## Read a log entry

Each entry has three parts, on the screen and in each file:

```text
·•· Jarvis-HEP.Sampler.Random
	-> 10-31 03:34:16.336 - [WARNING] >>>
Initializing the Random Sampling
```

1. The label line: `·•·` and the name of the component. The name always starts with `Jarvis-HEP`, for example `Jarvis-HEP.Factory` or `Jarvis-HEP.Worker.00`.
2. The arrow line: the time (`MM-DD HH:MM:SS.mmm`) and the level, `[DEBUG]`, `[INFO]`, `[WARNING]` or `[ERROR]`.
3. The message: one or more lines.

This layout is correct. It is not a wrapped terminal.

- On a terminal, the entries have colour. The colour of the level and the message shows the severity: cyan `DEBUG`, green `INFO`, yellow `WARNING`, red `ERROR`. The files have no colour.
- The entries of `datarecorder.log` start with `Ϡ` in place of `·•·`. This is not an encoding error. It marks a write to `DATABASE/`.
- The entries of a point start with `·•· Sample@<uuid>`. The step follows in brackets, for example `(Likelihood)` or `(Operas:Slow)`.

!!! note "NOTE"
    `WARNING` does not always tell of a problem. The screen shows `WARNING` and higher by default. Thus the messages for the screen have the level `WARNING`. Examples are the start of a method, the progress lines of `Dynesty` and `MultiNest`, and `[Scan Performance]`.

## Set what the screen shows

The files always record `DEBUG` and higher. The options of `Jarvis run` change only the screen:

- `--console-level <level>`: the lowest level on the screen. The default is `WARNING`. Use `INFO` to see the progress.
- `--debug` or `-d`: show `DEBUG` on the screen.
- `--silence` or `-s`: show nothing on the screen.

## Find the file of a component

Each scan writes these files under `logs/<scan>/`:

| File | Component | What it holds |
| --- | --- | --- |
| `core.log` | The control process | The start, Redis, the final archive, the run summary |
| `factory.log` | The task factory | Workers started and replaced, the watchdog mode, the pauses for the packing of buckets |
| `sampler.log` | The sampler | The settings, the progress, the summary |
| `checkpoint.log` | The checkpoint process | Each checkpoint save |
| `archiver.log` | The archiver | The batches and the packed buckets |
| `datarecorder.log` | The database writer | The rows written to `DATABASE/` |
| `worker-00.log`, `worker-01.log`, ... | One Worker each | The start of the Worker, and a crash |

!!! warning "CAUTION"
    The sampler writes to `sampler.log`, not to `core.log`. This includes each progress line of `Dynesty` and `MultiNest`. If you watch `core.log`, a nested scan looks silent.

- The log of a library build, `library-<name>.log`, is not in this directory. It is in `deps/build/logs/`, or in `logs/` under your `LibDeps.path`. See [LibDeps](../core/library.md#build-a-tool).
- A Worker file is short. What a Worker does for each point goes to the file of that point.
- A new run of the same `Scan.name` adds its entries to the same files.
- Each file rotates at 5 MiB. `core.log` becomes `core.log.1`, `core.log.1` becomes `core.log.2`, and so on. Jarvis-HEP keeps seven old files. Thus a long run loses its first lines. To keep the start of a long run, copy the file early.

## Read the log of one point

Each point has its own log, `SAMPLE/<bucket>/<uuid>/Sample_running.log`. It is there for a completed point and for a failed point. It holds:

- Each expression, with its inputs and its value.
- Each calculator, with the command line after Jarvis-HEP filled in the values.
- The standard output and the standard error of each command.
- Each opera call, with its result and its time.
- The likelihood terms.
- A table `Sample SUMMARY` at the end.
- For a failed point, the error and its traceback.

The end of the log of a completed point:

```text
·•· Sample@c4a89433-d122-21c0-2af6-d2b1f13f17b9
	-> 10-31 03:35:00.795 - [INFO] >>>
Sample SUMMARY
============================================================================
x                                                            3.21239
y                                                           1.074085
uuid                            c4a89433-d122-21c0-2af6-d2b1f13f17b9
z                                                           4.286475
LogL_z                                                     -4.286475
LogL                                                       -4.286475
============================================================================
Sample closed
```

A failed point has an `[ERROR]` entry before the summary. In this example, the command did not stop before its `timeout`:

```text
·•· Sample@f0c270a6-1b45-c953-150d-8c20465105d0 (StepA-No.002)
	-> 10-31 03:11:55.774 - [ERROR] >>>
Error during execution: Command failed [execution#00001]
  rc=-15 timeout=True dur=1.991s
  module=StepA pack_id=002
  cwd=.../calc
  cmd=sleep 5
```

!!! danger "WARNING"
    With `EnvReqs.V2.store_samples: false`, a point has no directory and no log. The database keeps a failed point and its status, but not the cause. Keep `store_samples: true` until the card works.

`Jarvis check` also shows the log of each point on the screen. See [Check a Calculator Module](check.md).

## Find why a point failed

1. Open `DATABASE/samples.csv`. Select the rows where `status` is `Failed`. Read their `uuid` and `bucket_id`.
2. Open `SAMPLE/<bucket_id>/<uuid>/Sample_running.log`. Find the `[ERROR]` entries. They give the failed command, its `cwd` and its standard error, or the missing observable.
3. If `SAMPLE/<bucket_id>/` does not exist, the bucket is packed. Unpack `SAMPLE/<bucket_id>.tar.gz`. The log has the same path in the archive.
4. Do the failure again. Run the logged command in the logged `cwd`. Or write a CSV file with the parameters of the point, and run it with the `CSV` sampler. See [CSV](../samplers/csv.md).

!!! tip "TIP"
    To report a bug, attach `core.log`, `sampler.log`, the `Sample_running.log` of the failed point, and `run_summary.json`. With these four files, the developers can find the cause of most failures.

## Next steps

- [Monitor and Stop a Scan](monitoring.md): see failed points while the scan runs.
- [Scan Outputs](outputs.md): the `SAMPLE/` and `DATABASE/` directories.
- [Check a Calculator Module](check.md): test one point before a scan.
