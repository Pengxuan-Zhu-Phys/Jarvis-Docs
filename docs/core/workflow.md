---
page_type: concept
applies_to: Jarvis-HEP 2.1.5
sources:
  - tex: 11-command-system
  - tex: 12-workflow-model
  - code: Jarvis-HEP/jarvishep2/workflow.py
  - code: Jarvis-HEP/jarvishep2/runtime/sample_executor.py
---

# Commands and the Workflow

A task card can name many calculators and operas. Each calculator is a program that a command string starts. For each point, the modules must run in the correct order, and each command must get the correct paths.

This page gives the two ideas behind all workflow backends. First, Jarvis-HEP completes each command string in two phases. Second, it puts all modules into one layered plan that each point follows.

## Two phases for each string

**The problem.** A command string names two types of values. Some values are the same for the full scan, for example the project root and the path of a tool. Other values are different for each point, for example the UUID and the directory of the point. An absolute path in the card works only on your machine.

**The result you want.** The card runs on each machine. Each point gets its own directory and its own file names.

**What Jarvis-HEP does.** It completes each string in two phases, at two different times:

1. **Phase 1, at load.** The control process reads each string of the card one time. It replaces the static tokens, for example `&J/`, `${Scan:name}` and `${LibDeps:<name>}`. It also replaces each registered program name with its absolute path.
2. **Phase 2, for each point.** The Worker replaces `@SampleID`, `@Sdir` and `@PackID` immediately before it starts the program.

Phase 1 runs in each string of the card, not only in commands. Thus a path in an input or output specification gets the same treatment as a command. [Expressions and Tokens](symbol.md) gives the full list of tokens for each phase.

The control process does the Phase-1 work one time and sends the result to each Worker. A Worker never reads the task card. Thus all Workers on all machines use the same paths.

### The rule between the phases

Phase 1 does not change Phase-2 tokens. A Phase-1 token that gets to Phase 2 is an error. The point fails with a message that names the stage and the field:

```text
Phase 2 cannot resolve static tokens in stage 'execution' field 'command': ${LibDeps:SPheno}/bin/SPheno @Sdir/in.slha
```

This error occurs when a program makes the string at run time from parts. Write the static part of the string in the card, where Phase 1 sees it.

Phase 1 also stops at errors. An unknown `${LibDeps:<name>}`, or a registered program whose file does not exist, stops the load before the first point.

!!! tip "TIP"
    To see the resolved commands, run `Jarvis check <card>`. It runs the real commands for a few points and shows them. See [Check a Calculator Module](../running/check.md).

## From modules to layers

**The problem.** Some calculators need the output of other calculators. If you write the full order by hand, you make mistakes. You also lose speed, because two independent steps run one after the other.

**The result you want.** You write the inputs and outputs of each module one time. Jarvis-HEP finds the order and runs the independent steps together.

**What Jarvis-HEP does.** It compares the names that each module reads with the names that other modules write. If `HiggsTools` reads `mh` and `SPheno` writes `mh`, `HiggsTools` runs after `SPheno`. Jarvis-HEP reads these names from the input files, the output files, the expressions and `selection`. It puts the modules into layers.

A module can also give `required_modules`. Use it for an order that the names do not show, for example a file that one program writes and another program reads directly:

```yaml
Calculators:
  Modules:
    - name: SPheno                                 # layer 0
    - name: HiggsTools
      required_modules: [SPheno]                   # layer 1
    - name: MicrOmegas
      required_modules: [SPheno]                   # layer 1
    - name: Combine
      required_modules: [HiggsTools, MicrOmegas]   # layer 2
```

`required_modules` adds to the order that Jarvis-HEP finds. It does not replace it. It can name calculators, operas and `LibDeps` modules. A `LibDeps` module is ready before the first point, so it does not change the layers.

A module goes into the first layer after all modules that it needs. Modules in the same layer do not need each other, so they run at the same time inside one point.

Jarvis-HEP finds three mistakes before the scan starts. `Jarvis validate` reports each one with the code `JV2-MOD-010`:

- **An unknown name in `required_modules`:** `Module 'HiggsTools' requires unknown module 'Spheno'`.
- **A cycle:** `Module dependency cycle: A, B`.
- **One name from two modules:** `Module 'C' reads 'm' from ambiguous producers: A, B`. Give the two outputs different names.

!!! warning "CAUTION"
    Jarvis-HEP does not report a name that no module writes. If `HiggsTools` reads `mH` and `SPheno` writes `mh`, the two modules go into the same layer, and each point fails. Examine the flowchart of a new card.

## The plan of each point

Jarvis-HEP makes one execution plan from the card. Each point follows the same plan, in this order:

1. The layers of the calculators and operas. Both types share the same layers. An opera that reads only parameters can run before a calculator and prepare its input. An opera without an `input` list gets all observables. It runs after the calculators, unless a later module needs its output.
2. One nuisance step, only if `Sampling.Nuisance` is set. See [Nuisance Parameters](../samplers/nuisance.md).
3. One likelihood step. It is always the last layer.

The plan for the example above, with one opera `L` that reads an output of `Combine`:

```text
[SPheno] [HiggsTools, MicrOmegas] [Combine] [L] [LogLikelihood]
```

The plan does not depend on the data. Jarvis-HEP makes it one time and sends it to the Workers with each point. A Worker runs the layers one after the other. It runs the calculators of one layer at the same time, then the operas of that layer.

## Concurrency inside a point

In one layer, each calculator run waits for a slot in its pool, `Calculators.Pools`. The pools are global: they count the runs of all Workers together. This has three results:

- Two independent calculators of one point run at the same time.
- The pool limits stay correct. If eight Workers each start `MicrOmegas`, the total stays inside the pool of `MicrOmegas`.
- The widest layer sets the number of programs that one Worker can start at the same time. You do not set it.

Operas run in the Worker process, one after the other. In one layer, they run after the calculators, in the order of the card.

[Calculators](calculator.md) gives the pool keys.

## Where the observables go

Each point has one dictionary of observables. When a step ends, its outputs go into this dictionary:

- The `output` specification of each calculator.
- The `output` list of each opera.

Each later step sees all outputs that are in the dictionary. In one layer, the outputs of each module go in when that module ends. Do not use the order of modules in one layer. If module B needs module A, B must read an output of A, or A must be in the `required_modules` of B.

## See the plan: the flowchart

Each run writes a flowchart of the workflow into `images/<scan>/`:

- `flowchart.json`: the nodes and the edges.
- `flowchart.png`: the drawing.

The nodes are the parameters, the calculators, the operas and the observables. The edges show the same dependencies that the Workers use. They come from the expressions, the input and output specifications and `required_modules`. By default, the flowchart does not show the likelihood nodes. To skip the flowchart, run `Jarvis run <card> --skip-draw-flowchart`.

!!! tip "TIP"
    Examine the flowchart for each new card. A missing edge shows a name that does not exist, often a typo in an expression or an `entry`. Without the flowchart, you find this error only when points fail.

## Next steps

- [Calculators](calculator.md): the keys of a calculator module, its commands and its pools.
- [File Formats](io_summary.md): the input and output specifications.
- [LibDeps](library.md): the tools that the calculators use and the registered programs.
- [Operas in the Task Card](operas.md): the Python functions of the workflow.
- [Expressions and Tokens](symbol.md): the full list of tokens.
