---
page_type: operations
applies_to: Jarvis-HEP 2.1.5
sources:
  - tex: 37-monitoring
  - tex: 33-cli
  - cmd: Jarvis monitor -h
  - cmd: Jarvis ps -h
  - cmd: Jarvis kill -h
---

# Monitor and Stop a Scan

A scan runs for hours. You want to know if it moves, where it is slow, and if a part of it stops. Do all of this from a second terminal. `Jarvis monitor` and `Jarvis ps` only read the state of the scan. The scan does not see them, and you can stop them at any time.

## Find the running scans

```bash
Jarvis ps
```

```text
Running Jarvis process groups (1)

  REF   SCAN    OWNER   CONTROL   PROCESSES   PIDS
  R1    monck   you     94367             8   94367, 94393, 94396, 94397,
                                              94398, 94402, 94403, 94405
```

- `REF` is a short reference. `R1` stays the same while the control process of the scan lives.
- You can name a scan in three ways: the reference, the exact `Scan.name`, or the control PID. In a script, use the scan name.
- The list also shows the scans of other users. Only the owner or root can stop them.
- If no scan runs, the output is `No running Jarvis scan tasks.` and the exit code is 0.

`Jarvis monitor --once` and `Jarvis kill` without a reference show the same list.

## See the processes of one scan

```bash
Jarvis ps monck
```

```text
REF    R1
SCAN   monck
OWNER  you
REDIS  127.0.0.1:6426  ·  db 0
OUTPUT /home/you/project/outputs/monck

    PID   ROLE            DETAIL
  94367   Control         scan coordinator
  94393   Redis           127.0.0.1:6426
  94396   Worker 0        calculator / sampling worker
  94397   Worker 1        calculator / sampling worker
  94398   Archiver        writes DATABASE and exports
  94402   FileOperation   Worker-owned SAMPLE save / copy / delete
  94403   FileOperation   Worker-owned SAMPLE save / copy / delete
  94405   Checkpoint      writes sampler runtime.pickle snapshots
```

Jarvis-HEP reads `REDIS` and `OUTPUT` from the data that the scan wrote into Redis, not from your card. If these data do not agree with the process, the command stops with exit code 1 and `Refusing unverified runtime`.

An unknown reference gives exit code 2 and the list again:

```text
Unknown running scan 'R9'; available: R1 (monck)
```

## Watch a scan

```bash
Jarvis monitor
```

The first screen lists the running scans. Use these keys:

- `J` and `K`: select a scan.
- `Enter`: open the scan.
- `R`: refresh.
- `Esc`: go back to the list.
- `Q`: quit.

`Jarvis monitor R1` opens the scan immediately. The view refreshes two times each second. When the scan ends, the view goes back to the list.

### Get one snapshot as text

`--once` prints one snapshot and stops. Use it in a script or a batch log:

```bash
Jarvis monitor --once monck
```

```text
R1: monck
Jarvis Monitor Snapshot
workers: 2/2 alive
task_queue_length: 254
archive_queue_length: 0
sample_stats: {'completed': 140, 'failed': 0, 'running': 2}
scan_mode: running
worker 0: pid=94396 status=busy current_uuid=3dcb3402-... heartbeat_age_s=0.38 alive=True
```

If the output goes to a pipe, or there is no terminal, `Jarvis monitor` acts as `--once`.

`--json` gives JSON. With a reference, it gives one object that starts with `{"ok": true, "reference": "R1", ...}`. An unknown reference gives `{"ok": false, ...}` and an exit code that is not 0. Without a reference, it gives a list:

```text
[{"reference": "R1", "name": "monck", "control_pid": 94367, "process_count": 8, "pids": [94367, 94393, 94396, 94397, 94398, 94402, 94403, 94405]}]
```

## Read the overview

The overview of a scan has these panels, from the top:

| Panel | What it shows |
| --- | --- |
| `RESOURCES` | The CPU and memory of the processes of this scan, not of the full machine. The values are approximate |
| `STATUS` | The scan name, the mode, the run time, the reference and the Redis address |
| `SPARKS` | The points completed each second, and the length of the task queue, from when you opened the view |
| `SAMPLES` | The progress of the sampler, completed (`Acc`), running (`RUN`) and failed (`FAIL`) points, and the rate |
| `CALCULATORS` | Each calculator pool: the busy slots and the total slots |
| `HEALTH` | The state of `CORE`, `FACTORY`, `WORKERS` and `ARCHIVER` |
| `QUEUES` | The `TASK`, `ARCHIVE` and `FEEDBACK` queues, with their trend |
| `WORKERS` | The Workers that are alive, busy and idle, and their heartbeats |

The modes in `STATUS`:

- `running`: normal.
- `degraded` or `paused`: the watchdog slows or stops the replacement of Workers.
- `draining` or `stopping`: the scan ends.
- `stale`: the monitor cannot read Redis. The panels keep the last values.

Each component in `HEALTH` is `HEALTHY`, `DEGRADED`, `CRITICAL` or `UNKNOWN`, or a state such as `DRAINING` or `COMPLETE`. Click the lamp at the start of a row to see what the component watches.

The unit of progress in `SAMPLES` depends on the method:

- `CANDIDATES`: `Random` and loaded samplers.
- `CELLS`: `Grid`.
- `ROWS`: `CSV`.
- `CLOUD CURSOR`: `Bridson`.
- `GENERATION`: `AdaptiveBridson`.
- `ITER FLOOR` or `GEN FLOOR`: the MCMC family, the iteration of the slowest chain.
- Live points, iterations, likelihood calls and `dlogz`: nested methods.

A queue lamp is green when the queue is empty or becomes shorter, amber when it stays the same, and red when it becomes longer.

## Find the problem

**The scan does not move.** The progress in `SAMPLES` stops, and the sparks are at zero.

- All Workers are busy, but no point completes for minutes: a calculator does not stop. Examine its `timeout`.
- The task queue is empty, but `FACTORY` continues: the sampler waits for results, for example at the end of a generation.

**The scan is slow.** Find the bottleneck:

- A long task queue and all Workers busy: you have too few Workers.
- Idle Workers, and all slots of a pool busy: the pool is the limit. Increase it in `Calculators.Pools`.
- A red `ARCHIVE` row: the writing is slow, not the computing. The archiver writes the database rows of all points before the run ends.
- Idle Workers, a long task queue and no full pool: the packing of `SAMPLE/` buckets is behind, and the Workers wait for it. `factory.log` shows `archive admission paused`. See [EnvReqs](../core/environment.md#worker-factory-and-monitor).

**A part of the scan stops.**

- `FAIL` counts each failed point immediately. Read the log of a failed point. See [Logs](logging.md).
- `WORKERS` becomes `DEGRADED` when a heartbeat is old or a Worker is missing.
- `FACTORY` becomes `DEGRADED` or `CRITICAL` when Workers stop fast. `factory.log` records each replacement.

## Stop a scan

To stop a scan, press Ctrl+C in its terminal. The scan stops its processes and keeps the last checkpoint. `--resume` continues from it. See [Checkpoint and Resume](checkpoint.md#stop-a-scan-with-ctrlc).

!!! danger "WARNING"
    `Jarvis kill` is not the stop button. A scan that `kill` stops does not write its last results to `DATABASE/`, and it makes no run summary. Use `kill` only when no terminal is left to press Ctrl+C, or for the processes that remain after a crash.

To stop the processes of one scan:

```bash
Jarvis kill monck
```

The command shows the processes and asks:

```text
DANGER: Jarvis kill R1 will terminate all 8 processes above.
Kill 8 Jarvis process(es)? [y/N] y
kill: SIGTERM=8 SIGKILL=6 gone=0 failed=0
All matched Jarvis processes terminated.
```

- Only the selected scan stops. Without a reference, `kill` only shows the list.
- The order is: the Workers, the file helpers, the archiver and the checkpoint process, the control process, then Redis.
- Jarvis-HEP sends SIGTERM, waits two seconds, then sends SIGKILL. `--no-force` sends only SIGTERM.
- A process that does not stop is shown with its PID, and the exit code is 1.

Without a terminal, `kill` asks nobody and stops nothing:

```text
Refusing to kill without confirmation in non-interactive mode; re-run with: Jarvis kill --yes
Aborted.
```

In a script, add `--yes`.

### Processes without a control process

If a control process crashes, its Workers, archiver or Redis can continue. The list shows them in one more row with the reference `ZP`.

- `Jarvis ps ZP`: list them.
- `Jarvis kill ZP -y`: stop the ones that you own.

## Read the end of a run

Each run ends with the block `[Scan Performance]` on the screen:

```text
[Scan Performance]
Field                       | Value
scan                        | EggBox_Long
sampler                     | ToyMCMC
workers (configured / peak) | 2 / 2
samples submitted           | 101237
samples finished            | 101236
samples failed              | 0
success rate                | 1
wall time (sec)             | 189.828
samples / sec               | 533.305
avg sample (sec)            | 0.0019
```

- `workers`: the configured number and the most Workers alive at one time.
- `success rate`: finished points divided by submitted points.
- `avg sample`: the wall time divided by the finished points. It is the cost of one point for the full system. `avg eval` and `median eval` give the same value.
- Nested methods add `likelihood calls (ncall)` and `nested iterations (niter)`.

The same values are in `run_summary.json`, `.csv` and `.txt`. See [Scan Outputs](outputs.md#read-the-run-summary).

To find the cost of one point alone, read this block after `Jarvis check`, which uses one Worker. Divide that cost by the `avg sample` of the scan. The result is the number of points that the scan ran at the same time.

!!! tip "TIP"
    Keep `run_summary.json` of each production scan. A drop in speed after a tool upgrade is then one `diff`.

## Next steps

- [Logs](logging.md): find the cause of a failed point.
- [Checkpoint and Resume](checkpoint.md): continue after a stop.
- [Command-Line Reference](../core/cli.md): all options of these commands.
