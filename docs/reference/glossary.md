---
page_type: catalog
applies_to: Jarvis-HEP 2.1.5
sources:
  - tex: C-glossary
---

# Glossary

This page gives a short definition of each term of Jarvis-HEP and Jarvis-PLOT, in alphabetical order. Each entry links to the page that explains the term.

## A to E

Archiver
:   The process that writes finished points to the database in groups, and packs the buckets. See [Distributed Runtime](../advanced/distributed.md#two-kinds-of-file-traffic).

bucket
:   A numbered directory under `SAMPLE/` that holds a fixed number of points, by default 200. Jarvis-HEP packs it to `.tar.gz` when it is full and each of its points is in the database. See [EnvReqs](../core/environment.md#sample_directory).

calculator
:   An external program that you declare under `Calculators.Modules`. For each point, Jarvis-HEP writes its inputs, runs its commands and reads its outputs. See [Calculators](../core/calculator.md).

clone shadow
:   A private copy of the directory tree of a tool for each pack. Use it for a tool that cannot run two copies in one directory. See [Calculators](../core/calculator.md#clone_shadow-and-installation).

EnvReqs
:   The block of a task card that sets how a scan runs. It sets the Workers, the storage, Redis and the checkpoints. See [EnvReqs](../core/environment.md).

evidence (log Z)
:   The Bayesian evidence that a nested-sampling run calculates. It is the total probability of the data under the model. Use it to compare two models. See [Dynesty](../samplers/dynesty.md).

execution plan
:   The ordered layers of steps that each point follows: the calculators, the Operas, the nuisance step if `Sampling.Nuisance` is set, and the likelihood. See [Commands and the Workflow](../core/workflow.md#the-plan-of-each-point).

expression
:   A mathematical string. Jarvis-HEP calculates it from the observables of a point. See [Expressions and Tokens](../core/symbol.md#expressions).

## F to L

feedback sampler
:   A method that reads the results of earlier points before it proposes the next points. Examples are `AdaptiveBridson`, the MCMC methods, the nested methods and your own samplers with the `generational` profile. See [Choosing a Sampler](../samplers/index.md).

figure type
:   A Jarvis-PLOT figure that you describe by its meaning, with the key `type`, not by its layers. The four types are `posterior_2d`, `profile_2d`, `correlation_matrix` and `forest`. See [Figure Types](../jarvisplot/figure-types.md).

fixed-set sampler
:   A method that makes all its points before the first result arrives. Examples are `Random`, `Grid`, `CSV`, `Bridson` and your own samplers with the `independent` profile. See [Choosing a Sampler](../samplers/index.md).

frame
:   The block of a Jarvis-PLOT figure that changes the style card for this figure. It sets the axes, the labels and the ticks. See [Style Cards and Fonts](../jarvisplot/style.md#the-frame).

highest posterior density (HPD)
:   The smallest region of the parameters that holds a given part of the posterior mass, for example 68%. A `posterior_2d` figure draws its border. See [posterior_2d](../jarvisplot/figure-types/posterior_2d.md).

layer
:   In a task card: a group of calculators that do not depend on each other. They can run at the same time inside one point. An opera goes into the first layer after the modules that make its inputs. See [Commands and the Workflow](../core/workflow.md#from-modules-to-layers). In Jarvis-PLOT: one drawing in a figure. See [Figures and Layers](../jarvisplot/figures-layers.md).

LibDeps
:   The block of a task card that declares external libraries: where they are, how Jarvis-HEP builds them, and their executables. See [LibDeps](../core/library.md).

live point
:   One point of the active group of a nested-sampling run. At each step, the live point with the lowest likelihood leaves the group. See [MultiNest](../samplers/multinest.md#how-it-works).

LogL
:   The total log-likelihood of a point. If a term has the name `LogL`, that term is the total. Otherwise the total is the sum of all terms. See [LogLikelihood](../core/likelihood.md#how-logl-is-formed).

## M to P

Mapper
:   The ordered list under `Sampling.Mapper` that calculates more parameters from the sampled variables, before the workflow starts. See [Variables](../core/variables.md#mapper).

marker
:   A Phase-1 path token, for example `&J/`. Jarvis-HEP replaces it when it loads the card. See [Expressions and Tokens](../core/symbol.md#phase-1-tokens).

mode
:   One build of a calculator. You declare it under `modes` of the parent module. It runs as the module `Parent.mode` on the packs of the parent. See [Calculators](../core/calculator.md#modes).

nested sampling
:   The methods that calculate the evidence: `Dynesty` and `MultiNest`. They move a group of live points to high likelihood. See [Dynesty](../samplers/dynesty.md) and [MultiNest](../samplers/multinest.md).

nuisance parameter
:   A parameter that the scan does not sample. For each point, `Sampling.Nuisance` searches it over a range and keeps the score at its best value. See [Nuisance Parameters](../samplers/nuisance.md).

observables
:   The dictionary of named values of one point. It holds the parameters, the outputs of the calculators and Operas, and the likelihood terms. See [Core Concepts](../tutorial/concepts.md#observables).

opera
:   A Python function that runs inside the Worker. You declare it under `Operas.Modules`. See [Operas in the Task Card](../core/operas.md).

pack, PackID
:   A fixed calculator slot, numbered `001` to `N`. A Worker holds it from a `Calculators.Pools` entry. `@PackID` in a path stands for it. Only a `clone_shadow` module gives its pack a permanent directory. See [Calculators](../core/calculator.md#clone_shadow-and-installation).

plug-in sampler
:   A sampling method that you write in one Python file. You load it with `Jarvis sampler load` and name it in `Sampling.Method`. It places points in u-space, and Jarvis-HEP does the rest. See [Write and Load Your Own Sampler](../samplers/external.md).

pool
:   The maximum number of copies of one calculator that run at the same time, for all Workers. Redis keeps the count. See [Calculators](../core/calculator.md#pools).

profile likelihood
:   For each point of a plane, the highest likelihood that the other parameters give. The Jarvis-PLOT step `profile` calculates it. See [Transforms](../jarvisplot/transforms.md#profile).

project
:   A directory that holds the cards, the data, the tools and the outputs. Marker files set its root. See [Core Concepts](../tutorial/concepts.md#the-project-root).

## R to S

registered executable
:   A tool name that you declare under `LibDeps.registered_executables`. Jarvis-HEP replaces it with the full path in a command. See [LibDeps](../core/library.md#registered_executables).

safe point
:   The time at which the sampler can give a full copy of its state: between two batches, steps or generations. See [Checkpoint and Resume](../running/checkpoint.md#when-jarvis-hep-saves).

Sample
:   The unit of work: one parameter point with its UUID, its directory, its log and its result. See [Core Concepts](../tutorial/concepts.md#the-sample-lifecycle).

scan
:   One run of a task card. Its name is the name of the output directory `outputs/<scan>/`. See [Scan Outputs](../running/outputs.md).

scene
:   The YAML file that describes figures for Jarvis-PLOT: the data sets, the figures and the output. See [The Plot Scene](../jarvisplot/yaml-schema.md).

selection
:   A Boolean expression that removes proposed points before Jarvis-HEP submits them. A removed point uses a part of the budget. See [The Sampling Block](../core/samplers.md#selection). On a module, the same kind of expression tells whether the module runs for a point.

style card
:   A template for the look of a Jarvis-PLOT figure: its size, its axes, its fonts and its colours. A figure names one with `style`. See [Style Cards and Fonts](../jarvisplot/style.md).

## T to Z

task card
:   The YAML file that describes a scan. See [The Task Card](../core/yaml_overview.md).

token
:   A placeholder for each point, for example `@SampleID`, `@Sdir` or `@PackID`. The Worker replaces it. See [Core Concepts](../tutorial/concepts.md#tokens).

transform
:   One step of a Jarvis-PLOT pipeline. It takes a table and gives a table, for example `filter` or `profile`. See [Transforms](../jarvisplot/transforms.md).

u-space
:   The unit hypercube [0, 1]^d in which the samplers propose points. Jarvis-HEP maps it to the physical value of each variable. See [Core Concepts](../tutorial/concepts.md#u-space).

unit module
:   An opera with a `unit` on an input or an output, or with a `unit_policy`. Jarvis-HEP converts its values with the unit contract of the function, and records the units with each point. See [Units](../package/units.md#a-unit-module).

Worker
:   A process that lives for the whole scan and runs one point at a time. See [Distributed Runtime](../advanced/distributed.md#the-life-of-a-worker).
