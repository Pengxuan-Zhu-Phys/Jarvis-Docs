---
page_type: tutorial
applies_to: Jarvis-HEP 2.1.5
sources:
  - cmd: jplot fonts -h
  - cmd: Jarvis --version --json
  - cmd: Jarvis redis -h
  - cmd: Jarvis man yaml.EnvReqs --json
  - tex: 02-installation
  - code: Jarvis-HEP/jarvishep2/runtime/_runtime_supervisor.py
---

# Installation

This page is for anyone who sets up Jarvis-HEP on a laptop, a group server or a cluster login node. You need a shell and Python. At the end, you have a working `Jarvis` command, the Redis server program that each scan uses, and a checked installation. The work takes about ten minutes.

The installation has two parts. The Python package contains the framework and the `Jarvis` command. The Redis server program is a small data server that a scan uses to share work between processes. You install Redis one time. Jarvis-HEP starts a private Redis server for each scan and stops it at the end.

## Before you start

- You need Python 3.10 or newer on macOS or Linux. Check the version:

    ```bash
    python3 --version
    ```

- On Windows, work inside WSL. A Windows Python cannot see a Redis server inside WSL.

!!! danger "WARNING"
    Install Jarvis-HEP 2 in a new virtual environment if the current environment has Jarvis-HEP 1. Version 2 uses the same package name and the same `Jarvis` command, so `pip` replaces version 1.

## Install the package

1. Install the package from PyPI:

    ```bash
    python3 -m pip install Jarvis-HEP
    ```

2. Make sure that the command is on your `PATH`. The command prints the usage text:

    ```bash
    Jarvis --help
    ```

3. Show the installed versions:

    ```bash
    Jarvis --version
    ```

    A table lists Jarvis-HEP, Jarvis-HEP-Sampler, Jarvis-Operas, Jarvis-PLOT and Jarvis-HEP-Portal. A missing package reads `not installed`. Add `--json` to get the same data as one JSON object.

The same command installs the four other packages as dependencies. You do not need to install them yourself. In Python, the import name is `jarvishep2`. In the shell, the package name is `Jarvis-HEP`.

If the shell reports `Jarvis: command not found`, you installed the package into a different environment. Activate the environment where you ran `pip install`, then run `which Jarvis`.

## Install Redis

Jarvis-HEP needs a Redis server program, version 6.2 or newer. Valkey, a Redis-compatible server, is also correct. You do not need a Redis service that runs all the time.

1. Ask Jarvis-HEP for the install command of your system:

    ```bash
    Jarvis redis install
    ```

    The command only prints text. It does not install or start anything.

2. Copy the printed commands into your shell and run them. On macOS, the command is `brew install redis`.
3. Check that Jarvis-HEP finds the program and that the version is correct:

    ```bash
    Jarvis redis check
    ```

    The expected result is the line `Environment check: passed` and exit code 0. Exit code 1 means that the program is missing or older than 6.2.

On a shared cluster login node, you often cannot use `sudo`. Run `Jarvis redis install` on that node and give the printed command to the system administrator.

!!! warning "CAUTION"
    On Ubuntu and Debian, the Redis package also starts a system service on port 6379. A task card that sets no port then fails with `Redis port 127.0.0.1:6379 is already used by another program`. Stop the service with `sudo systemctl disable --now redis-server`, or set a free port in the card.

## Install the font for the figures

The default badge uses Fira Code. A scan can finish even if a missing font stops the draw. With Jarvis-PLOT 2.2.1, check the fonts before the first scan.

1. Check the fonts available to Jarvis-PLOT.

    ```bash
    jplot fonts check
    ```

2. If Fira Code or Liberation Sans is missing, install the standard set on a computer with internet access.

    ```bash
    jplot fonts install standard
    ```

3. Run `jplot fonts check` again. Exit code `0` means the check passed.

If your version has no `fonts install` command, install Fira Code with your system package manager. See [Style Cards and Fonts](../jarvisplot/style.md#fonts) for offline installation and other missing fonts.

## Check the installation

1. Make sure that the plugin registries answer. Each command prints a list that is not empty:

    ```bash
    Jarvis portal man
    ```

    ```bash
    Jarvis operas list
    ```

2. Save this card as `smoke.yaml`. It needs no external program and no network access:

    ```yaml
    Scan:
      name: smoke
    EnvReqs: {}
    Sampling:
      Method: Random
      Bounds:
        point_number: 20
      Variables:
        - name: x
          distribution: {type: Flat, parameters: {min: 0.0, max: 1.0}}
        - name: y
          distribution: {type: Flat, parameters: {min: 0.0, max: 1.0}}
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

3. Run the card as a smoke test:

    ```bash
    Jarvis check smoke.yaml
    ```

    The last line reads `RunOutcome status=success` with `failed=0`. The command evaluates 10 points, not the full budget of 20.

If port 6379 is in use on your computer, replace `EnvReqs: {}` with this fragment and run the check again:

```yaml
EnvReqs:
  V2:
    redis: {port: 6391}
```

## What happened

`Jarvis check` used the real scan pipeline. It started a private Redis server, one Worker process and the Archiver. The Worker evaluated a test function for each point, and the Archiver wrote the results to `outputs/smoke/`. Then Jarvis-HEP stopped Redis. The logs are in `logs/smoke/`.

To remove the package later, run `python3 -m pip uninstall Jarvis-HEP`. Your task cards and outputs stay in your own directories.

## Next steps

- [Quick Start: Your First Scan](Common_workflow.md) explains this card key by key and runs it with `Jarvis run`.
- [Core Concepts](concepts.md) names the parts of a running scan.
- [EnvReqs](../core/environment.md) explains the Redis port and the other runtime settings.
