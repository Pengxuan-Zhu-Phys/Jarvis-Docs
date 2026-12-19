---
page_type: tutorial
applies_to: Jarvis-HEP 2.1.5
sources:
  - cmd: jplot fonts -h
  - cmd: Jarvis run -h
  - cmd: Jarvis monitor -h
  - cmd: Jarvis convert -h
  - cmd: Jarvis validate -h
  - cmd: Jarvis agent template random-operas --json
  - tex: 03-quickstart
---

# Quick Start: Your First Scan

This page is for a new user after the [Installation](Installation.md). You run a complete scan of 20 random points. A built-in test function computes each point, and Jarvis-HEP stores the results in HDF5 and CSV tables. The work takes about ten minutes.

The scan uses no external program and no input file. [Your First Calculator](eggbox.md) shows the same scan with an external program.

## Before you start

- Jarvis-HEP is installed. This command prints the versions:

    ```bash
    Jarvis --version
    ```

- The Redis server program is on your `PATH`. The output of this command has the line `Environment check: passed`:

    ```bash
    Jarvis redis check
    ```

You do not start Redis yourself. Jarvis-HEP starts a private Redis server for each scan and stops it at the end.

## Write the task card

1. Make an empty directory and go into it.
2. Save this text as `quickstart.yaml`:

    ```yaml
    Scan:
      name: quickstart
    EnvReqs:
      V2:
        workers: 2                # two Worker processes
        batch_size: 256           # sampler submit-group size
    Sampling:
      Method: Random
      Bounds:                     # this method's own settings
        point_number: 20
        seed: 7
      Variables:
        - name: x
          distribution: {type: Flat, parameters: {min: 0.0, max: 1.0}}
        - name: y
          distribution: {type: Flat, parameters: {min: 0.0, max: 1.0}}
      LogLikelihood:
        - name: LogL_Z
          expression: z
    Operas:
      Modules:
        - name: TrivialEggbox
          operator: jarvishep2.testing.eggbox.eggbox2d_numpy
          call_mode: call
          input:
            - {name: x, expression: x}
            - {name: y, expression: y}
          output:
            - {name: z, entry: z}
    ```

3. Check the card before you run it:

    ```bash
    Jarvis validate quickstart.yaml
    ```

    The command reads the card and reports errors. It does not start a scan.

Read the card from top to bottom:

- `Scan.name` is the name of the scan and of its output directory.
- `EnvReqs.V2` sets the runtime. Here it starts two Worker processes. `batch_size` is the number of tasks that the sampler sends to Redis in one group.
- `Sampling` selects the `Random` method, a budget of 20 points, a seed and two flat variables, `x` and `y`, between 0 and 1.
- `Operas.Modules` declares one Python function that runs inside each Worker. The function is a test *eggbox* function in the package. It reads `x` and `y` and returns one observable, `z`.
- `Sampling.LogLikelihood` gives each point a score. Here the score is the value of `z`.

## Run the scan

!!! warning "CAUTION"
    If another program uses port 6379, the scan stops before it starts. Set a free port in the card, as shown in [Installation](Installation.md#check-the-installation).

1. Start the scan:

    ```bash
    Jarvis run quickstart.yaml
    ```

2. Wait for the `[Scan Performance]` block. It shows the wall time, the value of `samples / sec` and the average time for each Sample.

To stop a scan before it ends, press Ctrl+C. Jarvis-HEP stops the Workers, the Archiver and its Redis server. Do not press Ctrl+Z. Jarvis-HEP ignores Ctrl+Z during a scan.

The exit code of `Jarvis run` tells a script the result:

- `0`: all Samples succeeded.
- `1`: a Sample failed, or a runtime error occurred.
- `2`: a usage error or a configuration error.
- `130`: you interrupted the scan.

## Read the results

The scan writes its outputs next to the card:

```text
outputs/quickstart/
├── DATABASE/
│   ├── samples.hdf5            one record for each Sample
│   ├── samples.csv             the same records as a CSV table
│   ├── samples.csv.md5
│   └── archive_manifest.jsonl
├── SAMPLE/
│   └── 000001.tar.gz           the 20 Sample directories, packed
├── run_summary.json
├── run_summary.csv
└── run_summary.txt
```

1. Print the first rows of the table:

    ```bash
    python3 - <<'PY'
    import pandas as pd
    df = pd.read_csv("outputs/quickstart/DATABASE/samples.csv")
    print(df[["x", "y", "z", "LogL"]].head())
    PY
    ```

2. Open `images/quickstart/samples.png`. Jarvis-PLOT draws this first plot at the end of the run. The workflow diagram is `images/quickstart/flowchart.png`. If `samples.png` is missing, check `core.log` and run `jplot fonts check`. See [Style Cards and Fonts](../jarvisplot/style.md#fonts).

The logs are in `logs/quickstart/`. `core.log` belongs to the control process. Each Worker writes its own `worker-NN.log`. Do not change the hidden directories `.jarvis2/` and `.redis/` in the output tree. They belong to the runtime.

## Watch a longer scan

Twenty points finish in seconds. A real scan runs for hours. To watch it, open a second terminal while the scan runs.

1. Start the monitor:

    ```bash
    Jarvis monitor
    ```

2. Select the scan in the list, or give its name: `Jarvis monitor quickstart`.

The monitor shows the Workers, the queue lengths and the numbers of running, completed and failed Samples. The monitor only reads, so it cannot change the scan. `Jarvis monitor --once` prints one snapshot and exits.

!!! tip "TIP"
    You do not need to wait for the end of a long scan. `Jarvis convert quickstart.yaml` writes `samples.csv` again from the HDF5 data that the Archiver already stored. It does not touch the running scan.

## What happened

A running scan is a small team of processes:

```text
Sampler → Redis task queue → Workers → Archiver → HDF5 / CSV
```

The sampler proposed 20 points and put one task for each point on the queue. Each of the two Workers took one point at a time, ran `TrivialEggbox` and computed `LogL`. The Archiver wrote the finished Samples to `DATABASE/`. When the last Sample was stored, Jarvis-HEP stopped all processes and its Redis server.

## Next steps

- [Core Concepts](concepts.md) defines the words of this page: Sample, Worker, Archiver, token and u-space.
- [Your First Calculator](eggbox.md) runs an external program for each point.
- [Choosing a Sampler](../samplers/index.md) helps you select a better method than `Random`.
- [Standalone Projects](../running/project.md) makes a project directory with ready-to-run cards.
- [Jarvis-PLOT Overview](../jarvisplot/jarvisplot.md) turns `samples.csv` into figures.
