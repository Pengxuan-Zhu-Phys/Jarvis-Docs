---
page_type: concept
applies_to: Jarvis-HEP 2.1.5
sources:
  - tex: 40-performance
  - tex: 10-envreqs
  - cmd: Jarvis check -h
  - cmd: Jarvis monitor -h
---

# Performance

This page defines the measurement of a scan and its three settings: `workers`, the calculator pools, and the storage. The runtime is made for slow calculators that take seconds to minutes. For them, the time of the framework is small, and the speed of a scan is a question of resources.

An analogy: a kitchen sends out too few dishes. The cause can be too few cooks, too few ovens, or a cashier who is too slow. Count each one before you hire more cooks.

## Measure first

**The problem.** A scan is slower than you expect, and you do not know which part is slow. A change to the wrong setting costs time and gives nothing.

**The result you want.** One number that tells whether the Workers work or wait.

**What Jarvis-HEP does.** Each run ends with the block `[Scan Performance]`. Its line `avg sample (sec)` gives the wall time for each finished point. Get it two times:

1. Run `Jarvis check <card>.yaml`. The check always uses one Worker. Its `avg sample` is *t₁*, the cost of one point alone.
2. Run the scan. Its `avg sample` is *t_N*, the cost of one point to the scan.
3. Divide: effective parallelism = *t₁* / *t_N*.
4. Compare the result with `workers`.

A test card with a calculator of one second gave these values:

```text
Jarvis check   workers (configured / peak) | 1 / 1    avg sample (sec) | 1.5628
Jarvis run     workers (configured / peak) | 2 / 2    avg sample (sec) | 0.7294
```

The effective parallelism is 1.5628 / 0.7294 = 2.1 for 2 Workers. The Workers do not wait. If the result is much smaller than `workers`, the Workers wait for a pool slot, for the queue or for the disk. `Jarvis monitor` shows which. See [Monitor and Stop a Scan](../running/monitoring.md#find-the-problem).

For a calculator that takes seconds or more, the start of the Worker is a small part of *t₁*. For a card with only Operas, the start is a large part, and the ratio is not useful.

## Workers

**The problem.** Too few Workers leave cores idle. Too many Workers fill the memory or wait for one tool.

**The result you want.** The number of Workers that the limiting resource can supply.

**What Jarvis-HEP does.** `EnvReqs.V2.workers` sets the number of Worker processes. A Worker is a Python process that holds the calculator templates. It costs little. Its calculators cost much. Select the number from the resource that limits you:

- **The calculators use the CPU.** Use one Worker for each free core. If one calculator uses more than one core, divide by that number.
- **The calculators use much memory.** Use the total memory divided by the peak memory of one point. The calculators use most of this memory.
- **The calculators wait.** For example, they send work to other computers, or they wait for the disk. Use more Workers than cores.

When you double the Workers, the speed doubles, until a pool, the computer or the disk is full. The design supports hundreds of Workers.

!!! note "NOTE"
    Each Worker starts with one setup: the templates, the environment and the expressions. With `clone_shadow`, each Worker also installs each tool at its first use. A long scan hides this time. A scan of five minutes with 128 Workers spends most of its time in the setup.

## Calculator pools

**The problem.** A tool has a licence limit, or it uses much memory. Another tool takes 60 times longer than the tool before it. The number of Workers cannot fit both tools.

**The result you want.** Each tool runs as many copies as it can, and no more.

**What Jarvis-HEP does.** `Calculators.Pools` sets the number of copies of each tool that run at the same time, for all Workers together. See [Calculators](../core/calculator.md#pools).

- **A tool with a licence or memory limit:** set its pool to the limit. The other tools continue around it.
- **A fast tool before a slow tool:** do not give the two tools equal pools. For a tool of 10 seconds before a tool of 10 minutes, the slow tool needs about 60 times more slots.
- **Find the limit:** in `Jarvis monitor`, all slots of one pool are busy, and Workers are idle. That pool is the limit. Increase it, or accept it as the capacity of the scan.

A Worker that waits 30 seconds for a slot fails its point. Thus a pool that is too small shows as timeout failures, not only as a slow scan.

## Storage

**The problem.** On a cluster, the disk is often the hidden limit. The Workers finish points, but the files arrive slowly.

**The result you want.** The disk keeps up with the Workers.

**What Jarvis-HEP does.**

- **Watch the archive queue** in `Jarvis monitor`. A queue that grows all the time shows that the Archiver is slower than the Workers.
- **`archiver.batch_size`** (default `200`) sets the number of points in each database write. A larger group helps a slow file system and uses more memory. See [EnvReqs](../core/environment.md#archiver).
- **Buckets** (default `200` points in each directory, packed) are for network file systems. Do not set `pack: false` on a network disk for a scan that saves files. See [EnvReqs](../core/environment.md#sample_directory).
- **`factory.archive_backpressure`** stops the Workers from taking new points while the packing of full buckets is behind. The lines `archive admission paused` in `factory.log` show that the disk is the limit. See [EnvReqs](../core/environment.md#worker-factory-and-monitor).
- **Put the outputs on a fast disk.** A Worker writes the files of each point directly to their final place under `SAMPLE/`. A slow output disk is on the critical path, and no setting moves it. Run on a local disk, and copy the output directory after the scan.
- **Save less.** A file that you do not save costs no time. See [Calculators](../core/calculator.md#save).

## What not to tune

**The problem.** Some settings look important but change nothing.

**The result you want.** You spend time only on the settings that matter.

**What Jarvis-HEP does.** These parts need no tuning:

- **`EnvReqs.V2.batch_size`** (default `256`) is the number of tasks in one send to Redis. It makes only the queue faster. The default works from ten points to ten million.
- **The expressions and the templates** are prepared one time in each Worker.
- **Redis** waits most of the time at the speed of a physics scan. On one computer, it is not the limit.
- **Operas** take microseconds, and a calculator takes seconds. A card with only Operas runs tens of thousands of points each minute with two Workers on a laptop. At that speed, the Archiver sets the pace, not the Workers.

!!! tip "TIP"
    Use this loop. Run the scan for 15 minutes with a reasonable `workers`. Read `[Scan Performance]`, and watch `Jarvis monitor` for a minute. Change *one* setting. Do it again. Two loops often bring the scan to within 20% of the limit of the computer. After that, a faster computer helps more than a change to the YAML.

## Next steps

- [Distributed Runtime](distributed.md): the processes and the shared state of a scan.
- [Monitor and Stop a Scan](../running/monitoring.md): the live view of the Workers, the pools and the archive queue.
- [Check a Calculator Module](../running/check.md): get *t₁* for one point.
