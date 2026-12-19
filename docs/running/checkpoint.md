---
page_type: operations
applies_to: Jarvis-HEP 2.1.5
sources:
  - code: Jarvis-HEP/jarvishep2/queue/redis_queue.py
  - code: Jarvis-HEP/jarvishep2/runtime/_resume_service.py
  - tex: 35-checkpoint
  - cmd: Jarvis man yaml.EnvReqs.V2.checkpoint
  - code: Jarvis-HEP/jarvishep2/sampling/sample_checkpoint.py
---

# Checkpoint and Resume

Jarvis-HEP saves the sampler state at regular intervals. A resume starts from the last usable checkpoint. The Archiver writes results to `DATABASE/` separately. After a crash, check the saved rows before you use them.

## Set the checkpoint

```yaml
EnvReqs:
  V2:
    checkpoint:
      enabled: true
      heartbeat: 30
```

| Key | Default | Meaning |
| --- | --- | --- |
| `enabled` | `true` | Write the checkpoint file |
| `heartbeat` | `30` | The interval in seconds. The minimum is 30 |

The checkpoint file:

```text
<project-root>/checkpoints/<scan>/<Method>/runtime.pickle
```

- There is one file for each scan and method. Each save replaces it.
- `Grid` and `Bridson` write their point set one time to `all.pickle` in the same directory. A resume reads the points and their UUIDs from this file.
- `MultiNest` and `Dynesty` also write `nested_engine.pkl`. It is a copy of the engine for other programs. A resume does not read it.
- A sampler that you load keeps the source that it started with in `plugin/`.

## Resume after a stop

!!! danger "WARNING"
    Back up `checkpoints/<scan>/` and `outputs/<scan>/` while the scan is stopped. Keep the original task card and input files.
    Even with `--resume`, Jarvis-HEP can delete a rejected checkpoint and start at the first point. The old database rows remain.

Check that the files belong to the same scan. For `Grid` and `Bridson`, keep `all.pickle` with `runtime.pickle`. For `CSV`, keep the source file unchanged.

Run the same card again:

```bash
Jarvis run scan.yaml --resume
```

Without `--resume`, a run that finds a checkpoint asks one question:

```text
Detected checkpoint file. Re-run from scratch? [y/N] (default: resume in 30s):
```

- `y` deletes the checkpoint. The scan starts again from the first point.
- Each other answer resumes. No answer in 30 seconds also resumes.
- A run without a terminal, for example a batch job, resumes.

When the run resumes, the log gives the restored state. This example is from a `Random` scan:

```text
Checkpoint loaded from .../checkpoints/ck/Random/runtime.pickle
Restored sampler completions: completed=207 failed=0 unfinished=16
```

The sampler first sends the unfinished points again, with their UUIDs and coordinates. Then it continues with new points. A failed point is complete, so a resume does not evaluate it again.

A resume can use a different number of Workers, or a different machine. The sampler proposes the same points.

The new points go to new buckets in `SAMPLE/`. Their numbers start after the last bucket of the earlier run.

### Check the saved results

1. Look for `Checkpoint loaded` and `Restored sampler completions` in the log.
2. Check for `Checkpoint sampler state rejected (starting fresh)`. If it appears, stop the run and examine the cause below.
3. Compare the saved UUIDs with the expected points across [all database shards](outputs.md#large-scans-shards).

A point that ran after the last save can run again with the same UUID. A crash can also leave a gap. The sampler can mark a point complete before the Archiver writes its row. A resume clears the old Redis queues and skips that completed point.

For a fixed set of points, check for missing UUIDs and duplicates before you count results. If you cannot verify the set, repeat the scan with a new `Scan.name`. For chains, also check the [step history](../samplers/toymcmc.md#checkpoint-and-resume).

### Resume a completed scan

A resume of a scan that has no points left calculates nothing. It keeps the `run_summary` files of the earlier run, and the log gives:

```text
This resume calculated no new points. Keeping the existing run summary: .../outputs/ck/run_summary.json
```

For `Dynesty` and `MultiNest`, a resume after the engine finished does not run the engine again. It writes the results and stops with exit code 0.

## Stop a scan with Ctrl+C

Ctrl+C stops the scan with exit code 130. It writes no new checkpoint. The last regular save stays, and a resume continues from it. The summary of the sampler gives:

```text
stop reason      | interrupted (continue with --resume)
```

<span id="start-a-new-scan-with-resume"></span>

## When Jarvis-HEP rejects the checkpoint

Jarvis-HEP checks the file and the configuration before it restores the sampler. The errors in this table stop the run with exit code 1. A failure during the next step can start a fresh scan.

| Message | Cause |
| --- | --- |
| `sampler checkpoint missing: <path>` | `--resume`, but the scan has no checkpoint for this `Method` |
| `cannot resume with checkpoint.enabled=false` | `--resume`, but the card sets `enabled: false` |
| `sampler checkpoint configuration differs from the current scan` | The `Sampling` block changed |
| `unsupported sampler checkpoint format; use a fresh scan` | The file does not have the format of this version |
| `Jarvis-Operas constant values changed since the checkpoint was written` | The constants of Jarvis-Operas changed. Only the MCMC methods examine them |

For the messages about a changed or unreadable checkpoint, the last line of a Python error report shows the cause.

Each change in `Sampling` counts: a distribution, `Mapper`, `selection`, `LogLikelihood` or a key of `Bounds`. The one exception is `Bounds.max_worker`. You can change the number of Workers. Cards with unit modules have additional checks.

To continue after a rejection, do one of these:

- Restore the earlier card and resume.
- Give the changed card a new `Scan.name`. This is the best solution, because the results stay separate.
- Run without `--resume` in a terminal and answer `y`. The scan starts again from the first point, over the same `DATABASE/`.

If the sampler rejects its saved state in the cases below, Jarvis-HEP deletes `runtime.pickle` and starts again. The log gives an `ERROR` line:

```text
Checkpoint sampler state rejected (starting fresh) -> CSV source file changed
```

- `No such file or directory` for `all.pickle` in a `Grid` or `Bridson` scan. Restore the matching pair of files from your backup.
- `sampler completion counters do not partition the generated points` in a `Random` scan. The saved counts disagree.
- `CSV source file changed`: the file of a `CSV` scan has different content.
- `all.pickle does not belong to this runtime/configuration`: the point file of `Grid` or `Bridson` comes from a different scan.

!!! danger "WARNING"
    Jarvis-HEP does not see a change to a calculator or to an opera without units. It resumes the scan with no message, and `DATABASE/` then holds the results of two different workflows. To change the workflow of a scan, give it a new `Scan.name`.

A card with a unit module is different. Each change to its `Operas` block stops the run with `JV2-UNIT-004`. See [Units](../package/units.md#resume-a-scan-with-units).

## Run a completed scan again

`DATABASE/` only grows. If you start a scan again from the first point with the same `Scan.name`, the new rows go after the old rows. With the same card and seed, a fixed-set method then writes each `uuid` two times.

To keep the results separate, do one of these before you start again:

- Use a new `Scan.name`.
- Move `outputs/<scan>/DATABASE/` to a different location.

A sampler that you load does not start again over an existing scan. It stops and tells you to use a new scan name.

## What a checkpoint holds

The checkpoint holds only the state of the sampler:

- `Random`, `Grid`, `Bridson` and `CSV`: the position in the point set or in the file, the random stream, and the unfinished points.
- The MCMC methods: the position, the counters and the random stream of each chain, and the proposals in progress.
- `AdaptiveBridson`: the evaluated points, the spacing and the generation.
- `MultiNest` and `Dynesty`: the full engine, with its live points and its random stream.
- A fingerprint of the `Sampling` block and of the units.

It does not hold the results. They are in `DATABASE/`. On a resume, Jarvis-HEP clears the old Redis queues and makes the calculator pools again.

### When Jarvis-HEP saves

The first save is at the start of the scan and the last save is at its end. Between them, each heartbeat asks the sampler for a save. The sampler saves at its next safe point:

- `Random`, `Grid`, `Bridson`, `CSV` and independent loaded samplers: between two batches. Points can be in progress.
- The MCMC methods with independent chains: between two steps. Points can be in progress.
- The MCMC methods with coupled chains: when all chains finished their step.
- `AdaptiveBridson` and generational loaded samplers: at the end of a generation.
- `MultiNest` and `Dynesty`: between two iterations of the engine.

A separate process, `Jarvis-Checkpoint:<scan>`, writes the file, so the scan does not wait for the disk. Its log is `logs/<scan>/checkpoint.log`:

```text
Checkpoint saved to .../checkpoints/ck/Random/runtime.pickle (next sample index=223)
```

The process writes a temporary file and then renames it. Thus a crash during a save does not damage the previous checkpoint.

## Failures during a run

During a scan, the runtime handles these failures as follows.

- **A Worker stops**, for example out of memory. The factory starts a replacement. The watchdog retries the point up to the [retry limit](../advanced/distributed.md#when-a-process-fails).
- **A point fails.** Jarvis-HEP keeps it as a failed record with its log. The scan continues.
- **The archiver is slow.** The results wait in Redis. If the packing of `SAMPLE/` is too far behind, the Workers take no new point until it catches up. See [EnvReqs](../core/environment.md#worker-factory-and-monitor).

## Next steps

- [Monitor and Stop a Scan](monitoring.md): follow a scan and stop it.
- [Scan Outputs](outputs.md): the files in `DATABASE/`.
- [EnvReqs](../core/environment.md): the other runtime keys.
