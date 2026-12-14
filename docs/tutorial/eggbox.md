---
page_type: tutorial
applies_to: Jarvis-HEP 2.1.5
sources:
  - cmd: Jarvis agent template calculator --json
  - cmd: Jarvis check -h
  - cmd: Jarvis man calculator.execution --json
  - tex: 03-quickstart
  - tex: 13-calculators
---

# Your First Calculator

This page is for a user who has run the [quick start](Common_workflow.md). You connect an external program to a scan. The program is a Python script of four lines, but the method is the same for a spectrum generator in Fortran. The work takes about 15 minutes.

Jarvis-HEP treats your program as a *black box*. For each point, it writes one input file, runs the command of the program and reads one output file. It does not read or change the program.

## Before you start

- The [Installation](Installation.md) check passes:

    ```bash
    Jarvis redis check
    ```

- Answer four questions before you write a card. Which parameters do you scan? Which program computes the observables? Which output values do you need? Which likelihood scores them?

On this page, the parameters are `x` and `y`. The program is `eggbox.py`. The output value is `z = (sin(x) cos(y) + 2)^5`. The likelihood is a test "measurement" `z = 100 ± 10`.

## Make the project

1. Make the project directories:

    ```bash
    mkdir -p eggbox-calc/bin eggbox-calc/deps/EggBox
    cd eggbox-calc
    ```

2. Save this script as `deps/EggBox/eggbox.py`. It reads `input.json` and writes `output.json` in its working directory:

    ```python
    import json, math
    p = json.load(open("input.json"))
    z = (math.sin(p["xx"]) * math.cos(p["yy"]) + 2) ** 5
    json.dump({"z": z}, open("output.json", "w"))
    ```

3. Test the program by hand in a temporary directory:

    ```bash
    mkdir -p /tmp/eggbox-test && cd /tmp/eggbox-test
    echo '{"xx": 1.0, "yy": 2.0}' > input.json
    python3 ~/eggbox-calc/deps/EggBox/eggbox.py && cat output.json
    cd -
    ```

    The expected output is `{"z": 12.223308091130303}`. Change `~/eggbox-calc` to the place of your project.

A card in a directory named `bin/` uses the parent of `bin/` as the project root. So `&J/` in the card means the `eggbox-calc/` directory.

## Write the task card

Save this card as `bin/eggbox_calculator.yaml`:

```yaml
Scan:
  name: eggbox_calculator
EnvReqs:
  V2:
    workers: 4
Sampling:
  Method: Random
  Bounds:
    point_number: 200
    seed: 7
  Variables:
    - name: x
      distribution: {type: Flat, parameters: {min: 0.0, max: 5.0}}
    - name: y
      distribution: {type: Flat, parameters: {min: 0.0, max: 5.0}}
  LogLikelihood:
    - {name: LogL_Z, expression: "LogGauss(z, 100, 10)"}
Calculators:
  Modules:
    - name: EggBox
      required_modules: []
      clone_shadow: false
      path: "&J/deps/EggBox"
      execution:
        path: "@Sdir"
        commands:
          - cmd: python3 "&J/deps/EggBox/eggbox.py"
            cwd: "@Sdir"
        input:
          - name: inpjson
            path: "@Sdir/input.json"
            type: JSON
            actions:
              - type: Dump
                variables:
                  - {name: xx, expression: "x * Pi"}
                  - {name: yy, expression: "y * Pi"}
        output:
          - name: outjson
            path: "@Sdir/output.json"
            type: JSON
            variables:
              - {name: z, entry: z}
```

Only the `Calculators` block is new. Read it field by field:

- `name` is the name of the calculator in logs and in the workflow diagram.
- `required_modules` lists modules that must finish first. Jarvis-HEP finds most of them from the inputs and outputs, so the list is often empty. Here EggBox is the only module.
- `path` is the directory of the program. `clone_shadow: false` means that all points use this one copy. A program that writes into its own directory needs a private copy for each parallel run.
- `execution.path` and `cwd` are `@Sdir`. Each point runs in its own directory, so two points never share an `input.json`.
- `execution.commands` is the shell command, as you type it in a shell.
- `execution.input` writes the input file. The `Dump` action writes the JSON fields `xx` and `yy` from the sampled `x` and `y`.
- `execution.output` reads the output file. The JSON field `z` becomes the observable `z`.

## Test and run the scan

1. Check the card:

    ```bash
    Jarvis validate bin/eggbox_calculator.yaml
    ```

2. Run a smoke test. It evaluates a few points through the real pipeline, not the full budget:

    ```bash
    Jarvis check bin/eggbox_calculator.yaml
    ```

    The last line reads `RunOutcome status=success` with `failed=0`.

3. Run the full scan:

    ```bash
    Jarvis run bin/eggbox_calculator.yaml
    ```

4. Show the three best points:

    ```bash
    python3 - <<'PY'
    import pandas as pd
    df = pd.read_csv("outputs/eggbox_calculator/DATABASE/samples.csv")
    print(df[["x", "y", "z", "LogL"]].sort_values("LogL", ascending=False).head(3))
    PY
    ```

    The best points have `z` near 100 and `LogL` near 0.

If a point fails, look at its directory. Each point keeps `input.json`, `output.json` and `Sample_running.log`. After the run, the directories are packed in `outputs/eggbox_calculator/SAMPLE/000001.tar.gz`.

## What happened

For each of the 200 points, a Worker did three steps:

1. It wrote `@Sdir/input.json` with `xx = x * Pi` and `yy = y * Pi`.
2. It ran `python3 eggbox.py` in `@Sdir`.
3. It read `z` from `@Sdir/output.json` and computed `LogL` from `LogGauss(z, 100, 10)`.

To use your own program, change five things. Replace the variables with your model parameters. Point `path` and `commands` at your program. Use the input and output formats of your program, for example `type: SLHA`. List the output values that you need. Write the likelihood over these values.

## Next steps

- [Calculators](../core/calculator.md) lists all keys of a calculator module.
- [File Formats (Jarvis-Portal)](../core/io_summary.md) lists the input and output formats.
- [Commands and the Workflow](../core/workflow.md) explains the order of several calculators.
- [Check a Calculator Module](../running/check.md) explains `Jarvis check` in detail.
