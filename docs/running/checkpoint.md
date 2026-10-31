---
page_type: operations
applies_to: Jarvis-HEP 2.1.2
sources:
  - tex: 35-checkpoint
  - cmd: Jarvis man yaml.EnvReqs.V2.checkpoint
  - code: Jarvis-HEP/jarvishep2/sampling/runtime_checkpoint.py
---

# Checkpoint and Resume

A power cut, a quota, a cluster preemption or Ctrl+C can stop a scan. Jarvis-HEP saves the state of the sampler at regular intervals. A resume continues from the last saved state. It loses no point and computes no point two times.

In a live test, a `Random` scan of 300 points was stopped with Ctrl+C after 223 points. The resume computed the other 77. The database then held 300 rows with 300 different UUIDs.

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
<project-root>/checkpoints/<scan>/<Method>/state.pkl
```

- There is one file for each scan and method. Each save replaces it.
- `MultiNest` and `Dynesty` also keep `nested_engine.pkl` in the same directory.
- `Bridson` writes its point set one time to `points.npy`. A resume reads it again.
- A sampler that you load keeps the source that it started with in `plugin/`.

## Resume after a stop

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

When the run resumes, the log gives:

```text
Resume DATABASE reconciliation found prefix=223, completed=223 failed=0, 0 legacy UUID(s)
```

For `Random`, `Grid`, `Bridson` and `CSV`, the UUID and the random numbers of each point come from the seed and the point index. Thus a resume can use a different number of Workers, or a different machine, and get the same points.

!!! tip "TIP"
    For long scans on shared machines, always start with `Jarvis run scan.yaml --resume`. The first call starts a new scan, because no checkpoint exists. Each later call continues. Then the retry command of your batch system is one line.

## Stop a scan with Ctrl+C

Ctrl+C writes one last checkpoint. The run stops with exit code 130:

```text
interrupt checkpoint written → .../checkpoints/ck/Random/state.pkl
stop reason      | interrupted (continue with --resume)
```

## When Jarvis-HEP rejects the checkpoint

Before a resume, Jarvis-HEP examines the checkpoint. If it rejects the checkpoint, the scan starts again from the first point, with the same scan name and in the same output directory.

| What changed | Log line |
| --- | --- |
| The file cannot be read, or it has an old format | `WARNING` `Checkpoint rejected -> <reason>` |
| `Variables`, `Sampling.Mapper` or the Operas constants | `ERROR` `Checkpoint rejected (starting fresh) -> <reason>` |
| The `Sampling` block (`Random`, `Grid`, `Bridson`, `CSV` only) | `ERROR` `Checkpoint rejected (starting fresh) -> Sampling card (Bounds, Variables or selection) changed or checkpoint lacks its fingerprint` |
| The `Grid` points | `Grid point set changed or checkpoint lacks point fingerprint` |
| The `CSV` source file | `CSV source file changed or checkpoint lacks source fingerprint` |
| The `Bridson` point file | `Bridson points.npy missing, damaged or mismatched` |

A change outside the `Sampling` block, for example the number of Workers, does not reject the checkpoint.

!!! danger "WARNING"
    The MCMC methods, `AdaptiveBridson` and the nested methods do not examine their card. If you change `Bounds` or the likelihood, they resume from the saved state with no message. For each method, Jarvis-HEP does not see a change to a calculator or an opera. To change the plan of a scan, give it a new `Scan.name`.

A card with a unit module is different. Each change to its `Operas` block stops the run with `JV2-UNIT-004`. See [Units](../package/units.md#resume-a-scan-with-units).

## Start a new scan with --resume

`--resume` on a scan without a checkpoint is not an error, for `Random`, `Grid`, `Bridson` and `CSV`. The log gives one of these warnings, and the scan starts from the first point:

```text
Resume requested without state.pkl; starting fresh
Resume requested with checkpoint.enabled: false; starting fresh
```

## Run a completed scan again

For `Random`, `Grid`, `Bridson` and `CSV`, a new run of a card whose `Scan.name` already has a `DATABASE/` computes each point again:

- Each new record replaces the record with the same sample index.
- At the end, Jarvis-HEP removes the rows after the new last index. In a live test, a scan of 300 points run again with 20 points left 20 rows.
- If this run stops, `--resume` continues it. The old rows do not count as completed.

A sampler that you load does not start again over an existing scan without `--resume`.

To keep the old results and start a new scan, use a new `Scan.name`.

## What a checkpoint holds

The checkpoint holds:

- The state of the sampler: the random streams, the position in a point set or a CSV, and the chains of an MCMC method.
- How far the results are in `DATABASE/`.
- A run specification: the card, the signature of `Variables`, and fingerprints of `Sampling.Mapper` and of the Operas constants.
- For `Random`, `Grid`, `Bridson` and `CSV`: fingerprints of the `Sampling` block and of the point set or the CSV file.

The checkpoint does not hold the points that are in progress. On a resume, Jarvis-HEP clears the old Redis queues and makes the calculator pools again. The sampler proposes each point that did not get to `DATABASE/` again.

### When Jarvis-HEP saves

Each heartbeat asks the sampler for a save. The sampler saves at its next safe point, where its state and `DATABASE/` agree:

- `Random`, `Grid`, `Bridson`, `CSV` and independent loaded samplers: at the end of a batch.
- The MCMC family, `AdaptiveBridson` and generational loaded samplers: at the end of a generation. MCMC methods with independent chains can also save with points in progress.
- `MultiNest` and `Dynesty`: at each heartbeat.

Jarvis-HEP writes a temporary file and then renames it. Thus a crash during a save does not damage the previous checkpoint.

## Failures during a run

Jarvis-HEP also recovers from these failures without a resume:

- **A Worker stops**, for example out of memory. The factory starts it again. Its point goes back to the queue.
- **A point fails.** Jarvis-HEP keeps it as a failed record with its log. The scan continues.
- **The archiver is slow.** The results wait in Redis. The Workers continue.

## Next steps

- [Monitor and Stop a Scan](monitoring.md): follow a scan and stop it.
- [Scan Outputs](outputs.md): the files in `DATABASE/`.
- [EnvReqs](../core/environment.md): the other runtime keys.
