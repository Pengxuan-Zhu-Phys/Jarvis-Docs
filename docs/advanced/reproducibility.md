---
page_type: concept
applies_to: Jarvis-HEP 2.1.5
sources:
  - tex: 44-reproducibility
  - tex: 34-project-cli
  - cmd: Jarvis project pack -h
  - cmd: Jarvis --version --json
---

# Reproducibility

This page defines four ideas: the determinism of a scan, the seed, the identity of a run, and the bundle that you keep. A referee asks for the points behind a figure. A colleague runs your scan on a new cluster. You extend your own scan after a year. Each case needs the same points again.

An analogy: a recipe with the exact amounts, the oven temperature and the brand of the flour. Another cook can make the same dish.

## Determinism

**The problem.** If the points of a scan depend on luck, on the number of Workers or on the computer, nobody can get them again.

**The result you want.** The same card and the same seed give the same points, on each computer, with each number of Workers.

**What Jarvis-HEP does.** For a fixed task card and a fixed `Bounds.seed`:

- **The points are the same for the fixed-set and contour methods.** These methods are `Random`, `Grid`, `CSV`, `Bridson` and `AdaptiveBridson`. Each UUID comes from the method, the seed and the index of the point. The random numbers of each point come from the seed, not from the Worker.
- **A resume gives the same points for these methods.** The method proposes the same points with the same UUIDs, and no point is missing. The points after the last checkpoint run again, so some UUIDs have two rows. See [Checkpoint and Resume](../running/checkpoint.md).
- **A replay is exact.** A `CSV` card runs exported points again with their UUIDs. See [CSV](../samplers/csv.md#run-the-best-points-again).
- **A sampler that you wrote is tied to its file.** Its points depend only on the seed and the index. A SHA-256 binds each scan to the file that drew its points. See [Write and Load Your Own Sampler](../samplers/external.md#interrupt-and-resume).

A test ran one `Random` card with `seed: 7` and 50 points, one time with 1 Worker and one time with 3 Workers. The two `samples.csv` files had the same 50 UUIDs and the same values.

The nested methods, `Dynesty` and `MultiNest`, are different. Each proposed point gets a new random UUID. A fixed seed gives the same sequence of points, but not the same UUIDs. In a test, two runs of one `Dynesty` card gave the same 8417 points and no common UUID. A nested scan resumes from the state of the engine, not from the UUIDs.

!!! warning "CAUTION"
    Jarvis-HEP does not make your calculators deterministic. A tool with its own random numbers, or with results that depend on the hardware, gives the same result only within its own tolerance. Record the version of each tool. If a tool accepts a seed, write a seed that you calculate from the parameters with a `Dump` action. See [File Formats](../core/io_summary.md#write-a-value).

## The seed

**The problem.** A card without a seed can give new points at each run, or the same points. You must know which.

**The result you want.** You know when two runs give the same points and when they give different points.

**What Jarvis-HEP does.** Each run has a seed. `Bounds.seed` has the default `0`, and `0` is a seed like each other value. Thus a card without a seed gives the same points at each run. In a test, two runs of one card without `seed` gave the same 20 UUIDs.

Thus a seed does not give reproducibility. You have it already. A seed gives *independence*. To get two different sets of points from one card, give the two runs two different seeds. A run with `seed: 7` and a run without a seed had no common UUID.

See [The Sampling Block](../core/samplers.md#bounds).

## The identity of a run

**The problem.** A month later, you have three output directories and you do not know which run made which file.

**The result you want.** Each run and each point has a name that you can find again.

**What Jarvis-HEP does.**

- Each point has its UUID in each record.
- Each run gets a new `run_id`, a random UUID. `run_summary.json` holds it with the sampler, the start and end times, the counters and the speed. Two runs of one card get two different `run_id` values. See [Scan Outputs](../running/outputs.md#read-the-run-summary).
- A card with a unit module also writes `DATABASE/unit_execution.json`. It holds the `Operas` block, the unit contracts and the version of Jarvis-Operas. See [Units](../package/units.md).
- You select `Scan.name`. It names `outputs/<scan>/` and each file in it. If a scan is one part of a study, put that part in the name. `mssm-grid-mg2400-v2` in a file list tells more than a hash in a spreadsheet.

## The bundle

**The problem.** A scan needs more than the card: the data, the external tools, the versions of the packages. A file that you forget makes the scan impossible to run again.

**The result you want.** One archive that holds all that Jarvis-HEP can hold, and a list of the rest.

**What Jarvis-HEP does.** The project holds what you need to run again, and the packer knows it:

```bash
Jarvis project pack . --repro
```

The archive holds each entry at the top level of the project that is not hidden. These are the cards with their seeds, the data, the `LibDeps` declarations, the outputs and the markers. It also holds the source of each sampler that you wrote. It does not hold `deps/build/`: Jarvis-HEP builds the libraries again from `LibDeps`. See [Standalone Projects](../running/project.md#pack-a-project).

The archive cannot hold the external tools, their compilers or the operating system. Write these items in the `README.md` of the project:

- The names and the versions of the tools, for example SPheno 4.0.5, and how you built them. The `installation.commands` of `LibDeps` record the build steps. The compilers and the system libraries are yours to record. See [LibDeps](../core/library.md).
- The versions of Jarvis-HEP and of the other packages. `Jarvis --version --json` gives them all. Save its output next to the outputs.
- Each Python package that your own samplers import, other than NumPy and SciPy.
- The version of Python.

The output of `Jarvis --version --json`:

```json
{
  "ok": true,
  "command": "version",
  "name": "Jarvis-HEP",
  "version": "2.1.5",
  "ecosystem": [
    {"name": "Jarvis-HEP", "version": "2.1.5"},
    {"name": "Jarvis-HEP-Sampler", "version": "1.2.2"},
    {"name": "Jarvis-Operas", "version": "1.6.1"},
    {"name": "Jarvis-PLOT", "version": "2.1.17"},
    {"name": "Jarvis-HEP-Portal", "version": "1.5.6"}
  ]
}
```

## The procedure, from start to end

Do these steps for each scan that goes into a paper:

1. Put the card in version control. Set a `Bounds.seed` and a `Scan.name` that tells what the scan is. Write the versions of the tools in `README.md`.
2. Run the scan. If it stops, resume it. An interruption costs at most the work since the last checkpoint.
3. Archive `outputs/<scan>/`, or pack the project with `Jarvis project pack . --repro`.
4. Keep the plot scenes of the figures in the same project. See [Plot Recipes](../jarvisplot/recipes.md).
5. To check again, unpack the archive. Run `Jarvis check` on known points. Then run the scan again, or replay the published points with a `CSV` card.

!!! tip "TIP"
    Test your bundle one time. Unpack it in `/tmp`. Follow your `README.md` as a colleague does. Get one benchmark point again. This takes twenty minutes now, not a week after a referee report.

## Next steps

- [Standalone Projects](../running/project.md): the profiles of `Jarvis project pack`.
- [Checkpoint and Resume](../running/checkpoint.md): what a resume examines.
- [CSV](../samplers/csv.md): run published points again.
