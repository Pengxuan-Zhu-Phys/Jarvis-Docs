---
page_type: operations
applies_to: Jarvis-HEP 2.1.5
sources:
  - tex: 43-jarvis-hep-sampler
  - cmd: jsampler -h
  - cmd: Jarvis sampler -h
  - code: Jarvis-HEP-Sampler/examples/LatinHypercube.py
  - code: Jarvis-HEP-Sampler/README.md
  - code: Jarvis-HEP-Sampler/src/jarvis_hep_sampler/options.py
---

# Write and Load Your Own Sampler

You can write a sampler as one Python file, load it one time, and then use it as `Sampling.Method` like a built-in method. The package Jarvis-HEP-Sampler (the SDK) gives the commands and the file contract. Jarvis-HEP does the rest: the variables, `selection`, the UUIDs, Redis, the workers, the database and the checkpoint file.

The same commands are available as `jsampler <command>` and as `Jarvis sampler <command>`.

## Select a profile

Each sampler file declares one profile:

- `independent`: the file turns a candidate index into a point in u-space. It does not read the results. Examples are a Latin hypercube and a Sobol sequence. The file defines `prepare` and `draw`.
- `generational`: the file reads the log L of each point before it proposes the next points. Examples are MCMC chains. The file defines `init_state`, `ask` and `tell`. See [SliceMCMC](slicemcmc.md) for a complete example.

The file always works in u-space, [0, 1] for each variable. The card gives the distributions, so the same file serves each card. Only the control process imports the file. The workers never import it.

## Make a sampler file

1. Make a file from the template:

    ```bash
    jsampler init MyDesign
    ```

    For a sampler that reads the results, add `--profile generational`.

2. Open `MyDesign.py`. The `independent` template has these parts:

    ```python
    PLUGIN = {
        "api_version": 1,
        "method": "MyDesign",
        "version": "0.1.0",
        "profile": "independent",
        "description": "One-line description.",
    }

    def prepare(setup):
        """Run once per scan, and again on resume. Return what draw() needs."""
        return {"upper": float(setup.options.get("upper", 1.0))}

    def draw(context, rng, plan):
        """Return one point: shape (context.dimension,), values in [0, 1]."""
        return rng.random(context.dimension) * plan["upper"]
    ```

3. Change `draw` to your algorithm. Use only the `rng` that the SDK gives. Do not use another random generator: the resume and the repeatability depend on it.
4. If your sampler has options, declare them in `OPTIONS_SCHEMA`. The options come from `Bounds` in the card.
5. If your scans must resume, define the two [checkpoint functions](#support-resume).

## Check the file offline

Check the file before you load it. The check needs no Redis and no workers:

```bash
jsampler check MyDesign.py
```

```text
╭────────────────────────────── Check · MyDesign ──────────────────────────────╮
│ VARIABLES      2                                                             │
│ SEED           0                                                             │
│ POINT NUMBER   100                                                           │
│ CARD OVERRIDES none                                                          │
│ METHOD         ok  MyDesign is available for an external sampler             │
│ LOAD           ok  MyDesign 0.1.0, profile independent                       │
│ OPTIONS        ok  match OPTIONS_SCHEMA                                      │
│ PREPARE        ok  0.0 ms                                                    │
│ DRAW           ok  100 points, shape (2,), all in [0, 1]                     │
│ REPEATABILITY  ok  fresh import with the same seed gives identical points    │
│ RESUME         SKIP  checkpoint hooks not defined                            │
│ HOOKS          ok  none defined                                              │
╰──────────────────────────────────────────────────────────────────────────────╯
```

Each row must be `ok`. The `RESUME` row is `SKIP` when the file has no checkpoint functions. The options of `check`:

- `--card <file>`: take `Variables` and `Bounds` from a task card.
- `--options <file>`: a YAML file with the `Bounds` options of the sampler.
- `--dimension <n>`: the number of variables. The default is 2.
- `--points <n>`: the number of candidates. The default is the value in the card, or 100.
- `--seed <n>`: the seed. The default is the value in the card, or 0.

## Support resume

A sampler file works without a checkpoint. A scan with such a file cannot resume after a stop. To support `--resume`, define two functions:

```python
def checkpoint(state):
    return dict(state)

def resume(setup, saved):
    return saved
```

- `checkpoint` returns all values that the next points depend on, in one dictionary. For the `independent` profile, `state` is the result of `prepare`. For the `generational` profile, it is the state of your algorithm.
- `resume` gets this dictionary and returns the state again.

The dictionary can hold numbers, text, lists, dictionaries and numerical NumPy arrays. Define both functions or neither. The functions above are complete when your state already holds only such values. In the template, remove the comment signs from the last two lines.

Then check the file again. `RESUME` now gives `ok`: the check continues from the saved state in a new process and compares the points.

## Load the file

```bash
jsampler load MyDesign.py
```

`load` checks the structure of the file and copies it into your registry, `~/.jarvis/samplers/`. Scans use the copy, not your file. After you change the file, load it again. The new version replaces the old version. A scan that started with the old version keeps the old version.

To keep a separate registry for a project or a test, set `JARVIS_SAMPLERS_HOME`.

The other commands:

- `jsampler list`: the loaded samplers and their status. `Jarvis sampler list` also lists the built-in methods.
- `jsampler info <Method>`: one sampler in full, with its functions, its source, its copy and its SHA-256. `SUPPORTS CHECKPOINT` tells if a scan can resume.
- `jsampler remove <Method> --yes`: unload a sampler and delete its copy. Your file stays.

The status in `list`:

- `ok`: the copy matches your file.
- `source changed since load`: you changed the file after the load. Load it again.
- `snapshot-broken`: the copy in the registry is damaged or missing. Load the file again.
- `name-conflict`: a new Jarvis-HEP release has a built-in method with the same name. `Jarvis run` then refuses each card. Remove your sampler, or load it with a different name.

## Use it in a task card

Write the method name in `Sampling.Method`. Put the settings in `Bounds`, as for a built-in method:

```yaml
Sampling:
  Method: MyDesign
  Bounds:
    seed: 7
    point_number: 1000
    upper: 0.5
```

Jarvis-HEP reserves these keys in `Bounds`. All other keys go to your file as options:

- `seed`: an integer ≥ 0. The default is 0.
- `point_number`: for the `independent` profile, the number of candidates. Required. A point that `selection` rejects still counts.
- `max_evaluations`: for the `generational` profile, the maximum number of evaluations. Required.
- `max_worker`: the maximum number of points in the queue.

Then validate and run the card as usual. `Jarvis validate` reads the registry. It does not import your file.

## Interrupt and resume

The first time that a scan starts, Jarvis-HEP keeps a copy of the exact source with the checkpoints of the scan. A resume runs that copy, not the copy in the registry. Thus a resume continues the same design, also after you load a new version.

`DATABASE/sampler_identity.json` records the method, its version, the variables, `selection`, `seed`, `point_number` and your options.

A scan with a loaded sampler never starts again in the same directory. Jarvis-HEP stops in these cases and tells you to use a new `Scan.name`:

- You run the card again without `--resume`: `existing plug-in scan cannot be restarted in place`.
- You use `--resume` and the checkpoint file is missing: `checkpoint missing`.
- The card changed, or the checkpoint is damaged: `checkpoint rejected`.

If the file has no checkpoint functions, `--resume` gives `sampler does not support resume`.

## Share a project that uses your sampler

`Jarvis project pack` adds the source of each sampler that the cards use. `Jarvis project fetch` checks each source against its hash and tells the colleague the command to load it. It does not load a sampler. The pack carries only the one file. If your sampler imports more than NumPy and SciPy, write the packages in the README of the project.

!!! danger "WARNING"
    A sampler file runs with your permissions. It is not in a sandbox, and it has no time limit. Load only files that you trust. A `draw` that never returns stops the scan.

## Next steps

- [SliceMCMC](slicemcmc.md): a complete `generational` sampler.
- [Choosing a Sampler](index.md): the built-in methods.
- [Checkpoint and Resume](../running/checkpoint.md).
- The [examples](https://github.com/Pengxuan-Zhu-Phys/Jarvis-HEP-Sampler/tree/main/examples) of Jarvis-HEP-Sampler: complete sampler files with their task cards.
