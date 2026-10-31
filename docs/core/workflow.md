---
page_type: concept
applies_to: Jarvis-HEP 2.1.2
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

**The result you want.** You give only the modules that each module needs. Jarvis-HEP finds the order and runs the independent steps together.

**What Jarvis-HEP does.** Each module can give `required_modules`. Jarvis-HEP puts the modules into layers:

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

A module goes into the first layer after all modules that it needs. Modules in the same layer do not need each other, so they run at the same time inside one point.

!!! warning "CAUTION"
    Jarvis-HEP does not report an unknown name or a cycle in `required_modules`. It puts each module that it cannot place into one last layer, after all other modules. A module that needs one of them goes into the same last layer and runs at the same time. If a module runs too late, examine the spelling of its `required_modules` first.

For example, if `HiggsTools` has `required_modules: [Spheno]`, the layers become `[SPheno] [MicrOmegas] [HiggsTools, Combine]`. `Combine` then runs at the same time as `HiggsTools`, not after it.

## The plan of each point

Jarvis-HEP makes one execution plan from the card. Each point follows the same plan, in this order:

1. The calculator layers.
2. The opera layers. The `required_modules` of an opera name other operas. The first opera layer starts after the last calculator layer, so each opera sees all calculator outputs.
3. One nuisance step, only if `Sampling.Nuisance` is set. See [Nuisance Parameters](../samplers/nuisance.md).
4. One likelihood step. It is always the last layer.

The plan for the example above, with one opera `L`:

```text
[SPheno] [HiggsTools, MicrOmegas] [Combine] [L] [LogLikelihood]
```

The plan does not depend on the data. Jarvis-HEP makes it one time and sends it to the Workers with each point. A Worker runs the layers one after the other. It runs the modules of one layer at the same time.

## Concurrency inside a point

In one layer, each calculator run waits for a slot in its pool, `Calculators.Pools`. The pools are global: they count the runs of all Workers together. This has three results:

- Two independent calculators of one point run at the same time.
- The pool limits stay correct. If eight Workers each start `MicrOmegas`, the total stays inside the pool of `MicrOmegas`.
- The widest layer sets the number of programs that one Worker can start at the same time. You do not set it.

Operas run in the Worker process, one after the other. In one opera layer, they run in the order of the card.

[Calculators](calculator.md) gives the pool keys.

## Where the observables go

Each point has one dictionary of observables. When a step ends, its outputs go into this dictionary:

- The `output` specification of each calculator.
- The `output` list of each opera.

Each later step sees all outputs that are in the dictionary. In one layer, the outputs of each module go in when that module ends. Do not use the order of modules in one layer. If module B reads an output of module A, put A in the `required_modules` of B.

## See the plan: the flowchart

Each run writes a flowchart of the workflow into `images/<scan>/`:

- `flowchart.json`: the nodes and the edges.
- `flowchart.png`: the drawing.

The nodes are the parameters, the calculators, the operas and the observables. The edges come from the real expressions and the input and output specifications. By default, the flowchart does not show the likelihood nodes. To skip the flowchart, run `Jarvis run <card> --skip-draw-flowchart`.

!!! tip "TIP"
    Examine the flowchart for each new card. A missing edge shows a name that does not exist, often a typo in an expression or an `entry`. Without the flowchart, you find this error only when points fail.

## Next steps

- [Calculators](calculator.md): the keys of a calculator module, its commands and its pools.
- [File Formats](io_summary.md): the input and output specifications.
- [LibDeps](library.md): the tools that the calculators use and the registered programs.
- [Operas in the Task Card](operas.md): the Python functions of the workflow.
- [Expressions and Tokens](symbol.md): the full list of tokens.
