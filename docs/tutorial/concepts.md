---
page_type: concept
applies_to: Jarvis-HEP 2.1.5
sources:
  - tex: 01-introduction
  - tex: 04-core-concepts
  - code: Jarvis-HEP/jarvishep2/base.py
  - code: Jarvis-HEP/jarvishep2/command_parser.py
  - cmd: Jarvis man yaml.EnvReqs.V2 --json
---

# Core Concepts

This page defines six ideas: the running scan, the project root, tokens, u-space, the Sample lifecycle and observables. Each task-card key and each output file belongs to one of them.

Follow one point of the [quick start](Common_workflow.md) from start to end:

| Stage | The point is now | Where it is |
| --- | --- | --- |
| The sampler proposes it | `u = (0.37, 0.82)` | A task on the Redis queue |
| A Worker maps it | `x = 0.37, y = 0.82` | The memory of the Worker |
| The workflow runs | `+ z = 57.24` | The observables dictionary |
| The likelihood scores it | `+ LogL_Z, LogL` | The same dictionary |
| The Archiver stores it | One row | `DATABASE/samples.hdf5` and `samples.csv` |

## The running scan

**The problem.** A scan has thousands of points. One processor core runs one program at a time. A program can crash for one point.

**The result you want.** All cores stay busy. Every result goes safely to disk. A failed point does not stop the scan.

**What Jarvis-HEP does.** A running scan is a small team of processes:

```text
Sampler → Redis task queue → N × Workers → Archiver → HDF5 / CSV
```

- The **sampler** runs in the control process. It proposes points and puts one small task for each point on a queue.
- **Redis** is a small data server. Jarvis-HEP starts it for the scan and stops it at the end. It holds the queue, the counters and the locks.
- Each **Worker** is a process that lives for the whole scan. It takes one point at a time, runs the workflow and reports the result.
- The **Archiver** writes finished points to the database in batches. The Workers do not wait for it.

Every scan uses this path, also a test with 20 points. Jarvis-HEP has no single-process mode, so a test and a production run behave the same way.

An analogy: a restaurant kitchen. The task card is the order sheet. The sampler is the clerk who writes one ticket for each dish. The queue is the ticket rail. The Workers are the cooks. The Archiver is the cashier who writes each finished dish in the book.

## The project root

**The problem.** A card that contains a path such as `/home/user/data` works on one computer only. Nobody else can run it.

**The result you want.** You move a project to a new computer and change no card.

**What Jarvis-HEP does.** Each path in a card, and each file that a run writes, starts from one directory: the *project root*. Jarvis-HEP finds it in this order and stops at the first match:

1. The environment variable `JARVIS_HEP_TASK_ROOT` or `JHEP_TASK_ROOT`. Use it on a batch system.
2. Jarvis-HEP goes up from the directory of the card, one directory at a time. It stops at a directory that contains the marker file `.jarvis-project.json` or `jarvis.project.yaml`. It also stops at a directory named `bin/` and uses the parent of `bin/`.
3. If nothing matches, the directory of the card is the root.

The quick-start card had no marker, so its own directory was the root. `Jarvis project create` makes a project with markers (see [Standalone Projects](../running/project.md)). The outputs of a scan go to `<project-root>/outputs/<Scan.name>/`.

## Tokens

**The problem.** A card must not contain absolute paths. Each point must also get its own files. If two points run the same program at the same time and write the same file, they destroy each other's data.

**The result you want.** A card that works on each computer, and a different file name for each point.

**What Jarvis-HEP does.** A small token language fills in the paths when they are needed. Tokens have two phases:

- **Phase 1, static.** The control process replaces these tokens one time, when it loads the card. The tokens are `&J/` (the project root), `${Scan:name}` (the scan name) and `${LibDeps:<name>}` (the install directory of a library).
- **Phase 2, per point.** The Worker replaces these tokens immediately before it runs a program. The tokens are `@SampleID` (the UUID of the point), `@Sdir` (the directory of the point) and `@PackID` (the calculator slot of the Worker).

One string can use both phases. This is a command as written in the card:

```text
${LibDeps:SPheno}/bin/SPheno @Sdir/LesHouches.in.@SampleID
```

The control process replaces `${LibDeps:SPheno}` one time. The Worker replaces `@Sdir` and `@SampleID` for each point. A static token in a per-point field stops the run with `Phase 2 cannot resolve static tokens in stage '<stage>' field '<field>'`. [Expressions and Tokens](../core/symbol.md) has the full token tables.

An analogy: a blank in a form letter. Some blanks get the same text in each letter when you print the letters (phase 1). Other blanks get a different text for each letter (phase 2).

## u-space

**The problem.** Parameters have different units and scales. A mass can go from 100 to 10000 GeV on a log scale. A coupling can go from 0 to 1 on a flat scale. A sampling algorithm must treat all parameters in the same way.

**The result you want.** One algorithm for all parameters, and physical units in the card.

**What Jarvis-HEP does.** Each sampler proposes points in *u-space*, the unit cube [0, 1]^d. It has one dimension for each entry of `Sampling.Variables`. A *mapper* converts each coordinate to the physical value. The mapper uses the distribution that you declare for the variable.

The same `u` gives different physical values for different distributions:

| u | Flat 0 to 5 | Log 100 to 10000 |
| --- | --- | --- |
| 0.00 | 0.00 | 100.00 |
| 0.25 | 1.25 | 316.23 |
| 0.50 | 2.50 | 1000.00 |
| 1.00 | 5.00 | 10000.00 |

An analogy: a volume knob. The knob position goes from 0 to 100 percent. The loudness in decibels is a different number. The knob position is `u`, the loudness is `x`, and the mapper is the rule between them.

!!! danger "WARNING"
    Write sampler geometry keys in u-space, not in physical units. `Bounds.radius: 50` for `Bridson` means 50 times the width of each axis, not 50 GeV. The scan then has one point and gives no error.

The `CSV` method is the exception. It replays points that are already physical, so the mapper does nothing.

## The Sample lifecycle

**The problem.** At any time, some points wait, some run and some are finished. You must know where each point is and which files it leaves.

**The result you want.** A clear life for each point, with a known place for each file.

**What Jarvis-HEP does.** A *Sample* is one parameter point with all that it collects. This is a UUID, the u-coordinates, an execution plan, a working directory, a private log and a result record. A Sample goes through three processes:

1. **Proposed** by the sampler. The sampler puts the task on the Redis queue and writes a line in `sampler.log`.
2. **Executed** by one Worker. The Worker maps `u` to `x`, runs the workflow and computes the likelihood. The files of the Sample go to `SAMPLE/<bucket>/<uuid>/`.
3. **Archived** by the Archiver. The Archiver writes one row in `DATABASE/samples.hdf5` and later packs the bucket into `<bucket>.tar.gz`.

A *bucket* is a numbered directory (`000001`, `000002` and so on) that holds at most 200 Samples by default. Buckets keep directories small, because a directory with a million entries makes a network file system slow. The settings are under `EnvReqs.V2.sample_directory`.

!!! note "NOTE"
    A failed Sample is a normal result. Jarvis-HEP keeps its directory and its log, counts it and stores it as a failed record. The scan continues.

## Observables

**The problem.** The mapper, each calculator, each opera and the likelihood all make values. A later step needs the values of earlier steps.

**The result you want.** You can use each earlier value by its name in each expression of the card.

**What Jarvis-HEP does.** Each Sample collects its named values in one flat dictionary, the *observables*. Each step adds entries. No step removes or edits an entry. This is the dictionary of the quick-start point:

```text
x        = 0.37        # parameter, from the mapper
y        = 0.82        # parameter, from the mapper
z        = 57.2436     # opera output
LogL_Z   = 57.2436     # named likelihood term
LogL     = 57.2436     # the sum of all terms, written by the runtime
```

- Calculator and opera `output` lists add entries.
- Jarvis-HEP evaluates each expression over the dictionary: opera inputs, input-file variables, `LogLikelihood` terms and `selection` cuts.
- The Archiver writes the whole dictionary as one row.

The sampler steers by `LogL`, the sum of all `LogLikelihood` terms. Keep observable names unique. If a module reads a name that two other modules write, Jarvis-HEP cannot select one, and the card does not load.

An analogy: a form that moves from desk to desk. Each desk adds fields. No desk removes a field.

## Next steps

- [Commands and the Workflow](../core/workflow.md) explains layers and the order of calculators in one Sample.
- [The Task Card](../core/yaml_overview.md) lists the root keys of a card.
- [Expressions and Tokens](../core/symbol.md) has the complete token tables.
- [Variables](../core/variables.md) lists the distributions of the mapper.
- [Scan Outputs](../running/outputs.md) describes `DATABASE/`, `SAMPLE/` and `run_summary`.
