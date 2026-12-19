---
page_type: concept
applies_to: Jarvis-HEP 2.1.5
sources:
  - code: Jarvis-HEP/jarvishep2/queue/_redis_task_broker.py
  - code: Jarvis-HEP/jarvishep2/io/archiver.py
  - code: Jarvis-HEP/jarvishep2/runtime/worker.py
  - code: Jarvis-HEP/jarvishep2/runtime/factory.py
  - tex: 39-distributed-runtime
  - tex: 10-envreqs
  - cmd: Jarvis redis -h
  - cmd: Jarvis ps -h
---

# Distributed Runtime

This page defines five ideas: the process family, the shared state, the life of a Worker, the file traffic, and the failures. You do not need them to run a scan. Use them to size a large scan, to read `Jarvis ps` and the logs, and to predict the result of a failure.

The page continues the kitchen of [Core Concepts](../tutorial/concepts.md#the-running-scan). The control process writes tickets. Redis is the ticket rail. The Workers are the cooks. Each cook has a helper who files the plates. The Archiver is the cashier.

## The process family

**The problem.** A scan is not one program. It is many processes that work together, and each process can fail alone. To find a problem, you must know which process does what.

**The result you want.** You can read the process list and name the job of each line.

**What Jarvis-HEP does.** A running scan has six kinds of process. Each process title contains the scan name:

| Process title | Count | Job |
| --- | --- | --- |
| `Jarvis:<scan>` | 1 | The control process: the sampler, the start and the supervision of the Workers, the run summary |
| `Jarvis-Redis:<scan>@<port>/<db>` | 1 | The Redis server of this scan. Jarvis-HEP starts it and stops it at the end |
| `Jarvis-Worker-<N>:<scan>` | `workers` | One point at a time: the mapping, the calculators, the Operas, the likelihood |
| `Jarvis-FileOperation:<scan>` | 1 for each Worker | The `save` copies and the deletions of its Worker |
| `Jarvis-Archiver:<scan>` | 1 | The database writes in groups, and the packing of buckets |
| `Jarvis-Checkpoint:<scan>` | 1 | The checkpoint file of the sampler |

A scan with `workers: 2` and Redis port 6427 shows these titles in `ps`:

```text
Jarvis:adrt
Jarvis-Redis:adrt@6427/0 127.0.0.1:6427
Jarvis-Worker-0:adrt
Jarvis-Worker-1:adrt
Jarvis-Archiver:adrt
Jarvis-FileOperation:adrt
Jarvis-FileOperation:adrt
Jarvis-Checkpoint:adrt
```

`Jarvis ps <scan>` shows the same list with the process IDs and the role of each process. See [Monitor and Stop a Scan](../running/monitoring.md#see-the-processes-of-one-scan).

Jarvis-HEP starts each Worker as a new Python interpreter (the `spawn` method). The Worker builds its state again from the task card: the imports, the expressions, the calculator templates and the environment. It inherits nothing from the control process. Thus a Worker behaves the same on Linux and on macOS.

## What lives in Redis

**The problem.** Many processes must agree on the next point, the free calculator slots and the counters. Files on a disk are too slow for this, and two processes can write one file at the same time.

**The result you want.** One place holds the shared state, and each process reads it quickly.

**What Jarvis-HEP does.** Redis holds tasks, counters, feedback and results that wait for the Archiver. The Archiver can also keep a receipt in Redis for each archived UUID. Include these receipts when you estimate memory for a large scan.

| Key | Type | Job |
| --- | --- | --- |
| `hep:task_queue` | list | The sampler adds tasks. The Workers take them |
| `hep:inflight:<N>` | list | The task that Worker `N` took and did not finish |
| `calc:free:<name>`, `calc:busy:<name>` | list | The free and the used slots of a calculator pool |
| `hep:archive_queue` | list | The finished points that wait for the Archiver |
| `hep:worker:status:<N>` | hash | The heartbeat and the current point of Worker `N` |
| `hep:proc:*` | hash | The process IDs and the state of the control process, Redis, the Archiver and the Workers |
| `hep:sample:stats` | hash | The running, completed and failed counts |
| `hep:calculator:status` | hash | The free and busy slots of each pool |
| `hep:*:op_count` | string | A counter for each part. It only increases |
| `hep:feedback`, `hep:feedback:chain:<id>` | list | The results that go back to a sampler that uses them, for example an MCMC chain |

Redis deletes an empty list. Thus a key such as `hep:archive_queue` exists only while it holds an entry.

A task is a small JSON document. It holds the UUID, the u-space coordinates and the execution plan of the point:

```text
{"uuid":"c987a0bf-57ce-b39b-b26a-8ab1cde76811","sample_index":12,"u_coords":[0.2044...],
 "execution_plan":[{"type":"calculator","name":"StepA","layer":0,...},
                   {"type":"calculator","name":"StepB","layer":1,...},
                   {"type":"likelihood","name":"LogLikelihood","layer":2,...}]}
```

The Worker builds all other data again from the task. See [Core Concepts](../tutorial/concepts.md#u-space).

The processes of the scan write to Redis. `Jarvis monitor` and `Jarvis ps` only read from Redis. Thus a monitor does not slow down the scan.

The settings of the Redis server are in `EnvReqs.V2.redis`. See [EnvReqs](../core/environment.md#redis). To check the Redis program on your computer, use `Jarvis redis check`.

## The life of a Worker

**The problem.** A point can take one second or one hour. If each Worker gets a fixed share of the points, a fast Worker waits while a slow Worker works.

**The result you want.** Each Worker takes the next point when it is free. You can tell when the result reaches the database.

**What Jarvis-HEP does.** After its start, each Worker does these steps again and again:

1. Move one task from `hep:task_queue` to its own `hep:inflight:<N>` list. This is one Redis operation.
2. Build the point from the task. Get a bucket slot. Open the log of the point.
3. For each layer of the execution plan, run the calculators of the layer at the same time. Each calculator gets a pool slot, writes its inputs, runs its commands, reads its outputs and releases the slot. Then run the Operas of the layer, one after the other.
4. Calculate the likelihood.
5. Put the result on `hep:archive_queue`. A failed point also goes there.
6. Clear `hep:inflight:<N>`. Update the counters and the heartbeat.

The Worker sends feedback to the sampler separately. The sampler can mark a point complete while its result still waits in the archive queue. A Worker runs one point at a time. Inside a point, only the calculators of one layer run in parallel, and the pools limit them. See [Calculators](../core/calculator.md#pools).

The Workers take tasks from one shared queue. Thus the load balances itself: a Worker with a slow point takes fewer points.

## Two kinds of file traffic

**The problem.** A database write or a large copy can take seconds on a network disk. If a Worker waits for them, the scan slows down.

**The result you want.** A Worker waits only for the files that the next calculator needs.

**What Jarvis-HEP does.** Jarvis-HEP divides the file traffic into two kinds:

- **Inside the point.** A calculator writes its input, runs and reads its output. These files are on the critical path, and the Worker waits for them. The `save` copies go to the FileOperation process of the Worker, so the Worker does not wait for them. See [Calculators](../core/calculator.md#save).
- **After the point.** The Archiver writes the database rows and packs the buckets. It works in groups of `archiver.batch_size` points, or after `archiver.flush_interval_sec`. The Workers do not wait for it, with one exception. If the packing is too far behind, the Workers take no new point until it catches up. See [EnvReqs](../core/environment.md#worker-factory-and-monitor).

A Worker writes the files of a point directly to their final place under `SAMPLE/`. The Archiver then moves only records, not files.

The Archiver packs a bucket only when three conditions are true. The bucket is full, no point in it runs, and the database holds each point in it. Thus a `.tar.gz` never holds a point without a database row.

## When a process fails

**The problem.** A long scan meets crashes: a calculator stops, a Worker runs out of memory, the computer restarts. You must know what each failure costs.

**The result you want.** You know when the scan can continue and how to check the results.

**What Jarvis-HEP does.**

- **A point fails.** For example, a calculator exits with an error, a timeout occurs, or an observable is missing. The Worker records a failed result, releases the slots and takes the next task. With `store_samples: true`, you can inspect the log of the point.
- **A Worker dies.** The watchdog of the control process sees the exit, or a heartbeat that stops. It releases the pool slots and starts a new Worker. It puts the task back on the queue up to `max_sample_retries` times. After that, it submits a failed result.
- **The Archiver dies.** The results wait in the archive queue. The control process starts the Archiver again. The new Archiver continues with the queue.
- **Redis dies,** or it stays unreachable for a short time. The scan stops. Jarvis-HEP does not start an empty Redis under a running scan. Resume the scan from its checkpoint.
- **The control process dies.** Resume the scan from its last checkpoint. See [Checkpoint and Resume](../running/checkpoint.md).

In a test, a Worker was stopped with `kill -9` while it ran point `c987a0bf...`. The log showed:

```text
recovered dead worker 0 (reason=process_exit, requeued=True, inflight_uuid=c987a0bf-57ce-b39b-b26a-8ab1cde76811, cooldown=20.0, scan_mode=degraded, orphans_killed=1, released_slots=1, new_pid=4517)
```

The point went back on the queue and finished one time. The settings of the watchdog are in `EnvReqs.V2.factory.watchdog`. See [EnvReqs](../core/environment.md#worker-factory-and-monitor).

!!! danger "WARNING"
    A resume clears the old Redis queues. A result that was still in the archive queue can be missing from the database. [Check the saved results](../running/checkpoint.md#check-the-saved-results) after a crash.

If a scan stalls after repeated Worker failures, check `factory.log` and `sampler.log`. For example, `AdaptiveBridson` can wait for feedback after the watchdog submits a failed result. The running count can also be too low. Compare it with the Worker activity in [the monitor](../running/monitoring.md#find-the-problem).

## Next steps

- [Performance](performance.md): size the Workers, the pools and the storage.
- [Monitor and Stop a Scan](../running/monitoring.md): watch the processes of a scan.
- [Checkpoint and Resume](../running/checkpoint.md): continue after a failure.
