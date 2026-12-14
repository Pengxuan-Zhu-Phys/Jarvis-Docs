---
page_type: sampler
applies_to: Jarvis-HEP 2.1.5
sources:
  - tex: 43-jarvis-hep-sampler
  - code: Jarvis-HEP-Sampler/examples/SliceMCMC.py
  - code: Jarvis-HEP-Sampler/examples/SliceMCMC.eggbox.task.yaml
  - code: Jarvis-HEP-Sampler/src/jarvis_hep_sampler/options.py
---

# SliceMCMC

`SliceMCMC` runs slice-sampling chains. It is not a built-in method. It is an example sampler in the Jarvis-HEP-Sampler package, in one Python file. Load it one time, and then use it as `Sampling.Method` like a built-in method. It is also a complete example of a sampler that reads the log L of each point. See [External Samplers](external.md) for the general procedure.

## How it works

All moves are in u-space. Each chain does these steps:

1. **Start.** The chain draws uniform random points until one point has a finite log L.
2. **Slice level.** For a move, the chain selects a random axis. It sets a level below its current log L: log L + log(*U*), with *U* uniform in (0, 1).
3. **Trial.** The bracket on that axis starts as the full range [0, 1]. The chain draws a trial point uniformly in the bracket. Only the selected coordinate changes.
4. **Accept or shrink.** If the trial log L is at or above the level, the chain moves to the trial. If not, the trial becomes the new edge of the bracket on its side, and step 3 repeats.
5. The first `burn_in` moves of each chain are discarded. The next `steps` moves are the posterior chain.

Each trial is one evaluation. A move can need several trials. If one move needs more than `max_trials` trials, the scan stops.

`SliceMCMC` uses the `generational` profile of the SDK. The chains send their trials as one group and wait for all results before the next group.

## Load the sampler

1. Install the SDK if it is not installed: `pip install Jarvis-HEP-Sampler`.
2. Get the file `examples/SliceMCMC.py` from the Jarvis-HEP-Sampler repository.
3. Load it:

    ```bash
    Jarvis sampler load examples/SliceMCMC.py
    ```

4. Make sure that it is in the list:

    ```bash
    Jarvis sampler list
    ```

If you change the file after the load, the list shows `source changed since load`. Load the file again to use the new version.

## Minimal card

This is the example card `examples/SliceMCMC.eggbox.task.yaml`, without its comments:

```yaml
Scan:
  name: slice-mcmc-eggbox
EnvReqs:
  V2:
    workers: 4
    batch_size: 4
    store_samples: false
Sampling:
  Method: SliceMCMC
  Bounds:
    seed: 7
    max_evaluations: 20000
    chains: 4
    steps: 1000
    burn_in: 200
    max_trials: 10000
    on_failure: halt
  Variables:
    - name: x
      distribution:
        type: Flat
        parameters: {min: 0.0, max: 31.41592653589793}
    - name: y
      distribution:
        type: Flat
        parameters: {min: 0.0, max: 31.41592653589793}
  LogLikelihood:
    - {name: LogL, expression: z}
Operas:
  Modules:
    - name: Eggbox
      operator: helper.eggbox2d
      call_mode: call
      input:
        - {name: x, expression: x}
        - {name: y, expression: y}
      output:
        - {name: z, entry: z}
```

Run it from the SDK checkout:

```bash
Jarvis run examples/SliceMCMC.eggbox.task.yaml
```

## Keys

The SDK reserves three keys for each `generational` sampler. Jarvis-HEP reads them:

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `Bounds.max_evaluations` | integer ≥ 1 | none | Yes | The maximum number of evaluations of all chains together |
| `Bounds.seed` | integer ≥ 0 | `0` | No | The seed. `0` is a real seed |
| `Bounds.max_worker` | integer ≥ 1 | none | No | The maximum number of points in the queue |

`SliceMCMC` adds its own keys:

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `Bounds.chains` | integer, 1 to 4096 | `4` | No | The number of chains |
| `Bounds.steps` | integer ≥ 1 | `1000` | No | The moves of each chain that go into the posterior |
| `Bounds.burn_in` | integer ≥ 0 | `200` | No | The first moves of each chain, discarded |
| `Bounds.max_trials` | integer ≥ 1 | `10000` | No | The maximum trials for one move |
| `Bounds.on_failure` | `halt` or `reject` | `halt` | No | What a failed evaluation does |

`max_evaluations` counts all evaluations: the start, the burn-in, the rejected trials and the points that `selection` rejects. If the budget ends first, the chains are shorter than `steps`.

!!! warning "CAUTION"
    The default of `on_failure` is `halt` for `SliceMCMC`. The first failed evaluation stops the scan. Set `on_failure: reject` to treat a failed point as log L = −∞.

## Outputs

- `DATABASE/chain.csv`: the posterior chain. One row for each move after the burn-in.
- `DATABASE/samples.csv`: each evaluation, the burn-in and the rejected trials included. Do not use it as a posterior.

## Checkpoint and resume

Jarvis-HEP saves a checkpoint at the end of the first group of trials after each heartbeat, and at the end of the run. The checkpoint is `checkpoints/<scan>/SliceMCMC/runtime.pickle`. It is written only after the chain rows are on disk. A resume runs the unfinished group again and removes chain rows that the checkpoint does not include. It uses the copy of the sampler file that the scan saved, also if you removed the sampler. The number of workers can change. The `Sampling` block cannot change. Continue with:

```bash
Jarvis run examples/SliceMCMC.eggbox.task.yaml --resume
```

## Reading the log

`logs/<scan>/sampler.log` counts the run in proposals:

- A progress line `SliceMCMC proposals completed` gives the part of `max_evaluations` that is done, the retained moves and the group number.
- Each minute, a table `SliceMCMC Progress ->` adds the rejects of `selection`, the failed evaluations, and the state of each chain: `warmup` or `retained`.
- The row `checkpoint sample index` in this table gives the position of the last checkpoint.
- The last line names the chain file: `Chain saved to .../DATABASE/chain.csv`.

The stop reason is `chains complete` when all chains have `burn_in` + `steps` moves. It is `evaluation budget reached` when `max_evaluations` stops the run.

## Summary

`SliceMCMC` is a slice sampler that you load from one file. It needs no step width: the bracket shrinks to the slice. It shows how a sampler of your own reads the log L of each point.

| Field | SliceMCMC |
| --- | --- |
| Proposes | A uniform trial on one random axis, inside a bracket that shrinks |
| Uses feedback | Yes, the log L of each trial |
| Deterministic | Yes, for a given `seed` |
| Checkpoint | The state of each chain, saved after a group of trials |
| Budget keys | `Bounds.max_evaluations`, `Bounds.chains`, `Bounds.steps` |
| Related pages | [External Samplers](external.md), [ToyMCMC](toymcmc.md), [EnsembleMCMC](ensemblemcmc.md) |
