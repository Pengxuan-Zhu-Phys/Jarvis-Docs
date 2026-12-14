---
page_type: concept
applies_to: Jarvis-HEP 2.1.5
sources:
  - tex: 16-choosing-sampler
  - cmd: Jarvis man sampler
  - cmd: Jarvis man sampler --full --json
---

# Choosing a Sampler

A sampler decides where the scan looks. Jarvis-HEP gives fifteen built-in methods in four families. Each method has its own page. This page helps you select one method for one goal.

To see the installed methods, run `Jarvis man sampler`. It lists each method with its family and a one-line summary. A sampler that you loaded yourself shows the family `plugin`.

## The four families

The most important difference is when a method decides its points. A simple sampler decides all points before the first result comes back. The other families read each result and decide the next points from it.

| Family | Methods | What you get |
| --- | --- | --- |
| Simple | [Random](random.md), [Grid](grid.md), [CSV](csv.md), [Bridson](bridson.md) | A fixed set of points. No point depends on another point, so all Workers stay busy |
| Adaptive | [AdaptiveBridson](adaptivebridson.md) | Dense points along a contour that you select, in generations |
| MCMC | [ToyMCMC](toymcmc.md), [MCMC](mcmc.md), [AMMCMC](ammcmc.md), [DRAM](dram.md), [EnsembleMCMC](ensemblemcmc.md), [DEMCMC](demcmc.md), [PTMCMC](ptmcmc.md), [PTEnsemble](ptensemble.md) | A point cloud with the shape of the posterior. No evidence |
| Nested | [MultiNest](multinest.md), [Dynesty](dynesty.md) | The Bayesian evidence log *Z* and a weighted posterior |

The Jarvis-HEP-Sampler package also gives three example samplers that you load yourself. See [Write and Load Your Own Sampler](external.md):

- `LatinHypercube`: a simple sampler.
- [SliceMCMC](slicemcmc.md): an MCMC sampler.
- `DNN`: an active learning sampler. It trains neural networks on the results and proposes points with a high predicted likelihood. It needs PyTorch: `pip install torch`.

## The MCMC family

All eight MCMC methods share one runtime. [ToyMCMC](toymcmc.md) gives it one time: the keys `num_chains`, `num_iters` and `proposal_scale`, the outputs, the checkpoint and the log. The other pages give only what their method changes.

The methods are in two groups. The group sets how many Workers the scan keeps busy:

- **Independent chains:** `ToyMCMC`, `MCMC`, `AMMCMC`, `DRAM`. Each chain has one proposal in flight. A slow point stops only its own chain.
- **Coupled chains:** `EnsembleMCMC`, `DEMCMC`, `PTMCMC`, `PTEnsemble`. A proposal uses the positions of other chains, or chains swap states. The chains move together and wait for the slowest result of each step.

Read the pages in this order: `ToyMCMC`, then `MCMC` and `AMMCMC`, then `DRAM`. Then `EnsembleMCMC` and `DEMCMC`. Then `PTMCMC` and `PTEnsemble`.

## Select a method for one goal

**The problem.** You have a goal, for example a posterior for a paper or the edge of an excluded region. There are fifteen methods, and you do not know which one fits the goal.

**The result you want.** You answer a few questions and get one method.

**What Jarvis-HEP does.** The workflow is the same for each method. Only `Sampling.Method` and `Sampling.Bounds` change. Thus you can change the method at any time.

Ask these questions in this order. The first question with the answer yes gives the method:

1. **Do you need the evidence log *Z*, for example to compare two models?** Use [MultiNest](multinest.md). Use [Dynesty](dynesty.md) if you also need a well-resolved posterior.
2. **Do you want to run known points again?** Use [CSV](csv.md) for benchmarks or the best points of a scan.
3. **Do you want dense points on a boundary only?** Examples are a confidence contour or an exclusion edge. Use [AdaptiveBridson](adaptivebridson.md).
4. **Do you want the shape of the posterior, without the evidence?** Use an MCMC method:
    - The posterior has one peak, and the parameters have similar scales: [ToyMCMC](toymcmc.md) or [MCMC](mcmc.md).
    - The parameters are correlated, or you do not know their scales: [AMMCMC](ammcmc.md). If the chains reject too many proposals, use [DRAM](dram.md).
    - The parameters are correlated, and you have Workers for many walkers: [EnsembleMCMC](ensemblemcmc.md) or [DEMCMC](demcmc.md).
    - The posterior has separate peaks: [PTMCMC](ptmcmc.md). If the peaks are also long and thin, use [PTEnsemble](ptensemble.md).
5. **Does a later tool need a rectangular array of points?** Use [Grid](grid.md), for a small space with few dimensions.
6. **Do you need an even cover with an exact number of points, in many dimensions?** Load the example `LatinHypercube`. See [Write and Load Your Own Sampler](external.md).
7. **Do the workflow and the likelihood work, and do you need a map of the space?** Use [Bridson](bridson.md).
8. **If no answer is yes.** Use [Random](random.md). It is the method for a first look or a test of a new card.

## One project, many cards

A task card has one `Method`. A project often needs more than one goal. For example, you test the workflow, then you look at the space, then you calculate the posterior for the paper.

The `Calculators`, `Operas` and `Sampling.LogLikelihood` blocks serve each goal. Make one card for each goal:

- A `Random` or `Bridson` card to test the workflow and to see the space.
- An `AdaptiveBridson` card when you know the contour that you need.
- An MCMC card, or a `MultiNest` or `Dynesty` card, for the posterior or the evidence.
- A `CSV` card to run the best points again with a more expensive workflow. The points keep their UUIDs.

Between the cards, only `Sampling.Method`, `Sampling.Bounds` and `Scan.name` change. Copy a card and change these blocks.

## Rules of thumb

- **Dimensions.** `Grid` grows fast: 20 values on each of 5 axes give 3.2 million points. `Bridson` accepts 2 to 4 variables. `AdaptiveBridson` accepts 2 to 5 variables. The other methods have no limit on the dimensions.
- **Budget.** `Random` and `CSV` give an exact number of points. `Grid` gives a product of the axis lengths. The `radius` sets the number of `Bridson` points. An MCMC run makes `num_chains` × `num_iters` proposals. Only the proposals inside the prior are evaluated.
- **Workers.** An MCMC run has at most one point in flight for each chain. For `EnsembleMCMC`, `DEMCMC` and `PTEnsemble`, it is half of `num_chains`, because one half of the walkers moves at a time. Set `num_chains` to at least the number of Workers, or Workers stay idle.
- **The workflow does not change.** The Workers run the same workflow for each method.
- **Nested sampling stops by itself.** `MultiNest` stops when the missing evidence is less than `dlogz`. `Dynesty` stops when its posterior has enough effective samples. Set a cap such as `run_nested.maxcall` if the time is limited.
- **`selection`** removes points before the evaluation, for each method. See [The Sampling Block](../core/samplers.md).

## Next steps

- [The Sampling Block](../core/samplers.md): the keys that each method shares.
- [Random](random.md): the method for a first scan.
- [ToyMCMC](toymcmc.md): the shared MCMC runtime.
- [Nuisance Parameters](nuisance.md): profile one extra parameter inside each point.
- [Write and Load Your Own Sampler](external.md).
