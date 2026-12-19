---
page_type: operations
applies_to: Jarvis-HEP 2.1.5
sources:
  - code: Jarvis-HEP/jarvishep2/runtime/_resume_service.py
  - tex: 33-cli
  - cmd: Jarvis -h
  - cmd: Jarvis run -h
  - cmd: Jarvis check -h
  - cmd: Jarvis validate -h
  - cmd: Jarvis monitor -h
  - cmd: Jarvis kill -h
  - cmd: Jarvis download-manual -h
  - code: Jarvis-HEP/jarvishep2/cli/run.py
---

# Command-Line Reference

`Jarvis` is one command with subcommands. Each call has the same shape:

```bash
Jarvis <command> <card>.yaml [options]
```

- `Jarvis -h` shows all commands in seven groups.
- `Jarvis <command> -h` shows the arguments and options of one command.

The same task card goes to each command. You do not keep a test copy of a card. All Jarvis command-line tools follow one design for help, versions, errors, exit codes and JSON output.

## Check and run a card

Use the three commands in this order. Each one costs more and finds a different type of problem.

- `Jarvis validate <card>.yaml`: checks the card in seconds and starts nothing. See [Validate a Task Card](validation.md).
- `Jarvis check <card>.yaml`: runs the real workflow on about ten points with one Worker. See [Check a Calculator Module](../running/check.md).
- `Jarvis run <card>.yaml`: runs the scan.

`Jarvis run` options:

- `--resume`: requests a resume without a prompt. A missing checkpoint gives exit code `1`. [Back up the scan first](../running/checkpoint.md#resume-after-a-stop). A rejected sampler state can start a fresh scan.
- `--strict`: changes each validation warning to an error.
- `--skip-library-installation`: builds nothing under `LibDeps`. Each declared library path must exist.
- `--skip-draw-flowchart`: does not write `flowchart.json` and `flowchart.png`.
- `--console-level <level>`: the minimum severity on the screen: `DEBUG`, `INFO`, `WARNING` (default), `ERROR` or `CRITICAL`.
- `--debug`, `-d`: the same as `--console-level DEBUG`.
- `--silence`, `-s`: no console output.

The log files always keep `DEBUG` and above. The console options change only the screen.

`Jarvis check` takes `--skip-library-installation`, `--strict`, `--console-level` (default `DEBUG`) and `--silence`. It also takes `--timeout <seconds>`, the maximum wait for the points to reach the database.

If a checkpoint exists and you do not give `--resume`, `Jarvis run` asks if you want to start again. With no answer in 30 seconds, or with no terminal, the scan resumes. See [Checkpoint and Resume](../running/checkpoint.md).

`Jarvis run` refuses a card whose `Scan.name` belongs to one of your live scans. The exit code is `1`.

To stop a scan, push **Ctrl+C**. Jarvis-HEP stops all processes of the scan and keeps the last checkpoint. Jarvis-HEP ignores **Ctrl+Z** during a scan.

At the end, the run prints one line to standard error:

```text
RunOutcome status=success submitted=20 completed=20 failed=0 archived=20 exit=0
```

## Watch and stop a scan

These commands need no card. Use them from a second terminal. They do not change the scan, except `kill`.

- `Jarvis ps`: lists the live scans on this computer. Each scan has a reference such as `R1`.
- `Jarvis ps <ref>`: shows the processes, the Redis address and the output directory of one scan.
- `Jarvis monitor`: opens the live view. Select a scan, then push **Enter**.
- `Jarvis monitor <ref>`: opens the live view of one scan.
- `Jarvis monitor --once [<ref>]`: prints the scan list, or one snapshot, and stops. `--json` prints JSON.
- `Jarvis kill <ref>`: stops all processes of one scan after a question. `--yes` (`-y`) skips the question. `--no-force` sends only SIGTERM.

A reference is `R1`, `R2` and so on, the exact `Scan.name`, or the PID of the control process. Use `Scan.name` in a script. `ZP` names the processes that remain after their control process died.

!!! warning "CAUTION"
    Use **Ctrl+C** to stop a scan, not `Jarvis kill`. `Jarvis kill` does not let the scan write its last results and its run summary.

[Monitoring](../running/monitoring.md) explains the live view.

## Export and plot the results

- `Jarvis convert <card>.yaml`: writes a CSV file next to each changed `*.hdf5` file in `DATABASE/`. You can run it during a scan.
- `Jarvis gen-plot-yaml <card>.yaml`: writes `images/<scan>/plot.yaml` from a finished run and prints its path.
- `Jarvis plot <scene>.yaml`: renders a Jarvis-PLOT scene. It is the same as `jplot`.

!!! warning "CAUTION"
    `Jarvis gen-plot-yaml` writes over `plot.yaml` without a question. Save your edited scene under a different name, for example `plot_paper.yaml`.

[Outputs](../running/outputs.md) explains the files.

## Write a card

- `Jarvis man`: the help pages for task-card keys. `Jarvis man yaml.Sampling` opens one topic. `--json` gives the page to a program.
- `Jarvis man --code <code>`: the help page for a diagnostic code.
- `Jarvis agent --brief --json`: the contract for an AI coding agent.

See [AI Agents](../running/agent.md).

## Projects, samplers and other tools

- `Jarvis project`: `create`, `pack`, `encrypt`, `browse`, `fetch` and `info`. See [Projects](../running/project.md).
- `Jarvis sampler`: loads your own sampler. It is the same as `jsampler`. See [External Samplers](../samplers/external.md).
- `Jarvis operas`: the Jarvis-Operas command, the same as `jopera`. `Jarvis operas list` shows the installed functions.
- `Jarvis portal`: the Jarvis-Portal command, the same as `jportal`. `Jarvis portal man` shows the file formats.

These four commands send all their arguments to the other tool and return its exit code.

## Check the installation

- `Jarvis --version`, `-v`: the version of each package of the ecosystem. Add `--json` for JSON.
- `Jarvis --refs`: the papers to cite for the framework and for each built-in method.
- `Jarvis redis`: finds the Redis server program and tells you how to install it. `Jarvis redis check` exits with `1` if the program is missing or older than 6.2.
- `Jarvis download-manual`: downloads the PDF manual of the latest release. `--release <version>` selects a release. `-o <path>` sets the file. `--force` replaces a file.

## Short forms

The last group of `Jarvis -h` has short forms with the card first. Use the subcommands in scripts.

- `Jarvis <card>.yaml --validate` is `Jarvis validate <card>.yaml`.
- `Jarvis <card>.yaml --convert` is `Jarvis convert <card>.yaml`.
- `Jarvis <scene>.yaml --plot` is `Jarvis plot <scene>.yaml`.
- `Jarvis --monitor` is `Jarvis monitor`.

A scan has no short form. Start it with `Jarvis run <card>.yaml`, and continue it with `Jarvis run <card>.yaml --resume`. `Jarvis <card>.yaml` stops with exit code `2`:

```text
Unknown command '<card>.yaml'. See Jarvis -h.
```

A subcommand and a short form for a different command in one call stop with `conflicting CLI intents`. `Jarvis` with no argument stops with exit code `2`.

## Exit codes

- `0`: success. For a run, each point succeeded.
- `1`: a point failed, also when the other points succeeded. Also a runtime error, or a card file that does not exist.
- `2`: a usage error or an invalid card.
- `130`: the run stopped with Ctrl+C.

A scan in which 19 of 20 points succeed exits with `1`. If your workflow accepts failed points, read the counts in `run_summary.json`.

## Environment variables

- `JARVIS_HEP_TASK_ROOT` or `JHEP_TASK_ROOT`: sets the project root.
- `JARVIS_PROJECT_FETCH_KEY`: the key for a restricted `Jarvis project fetch`.
- `JARVIS_OFFICIAL_LIBRARY_INDEX_URL`: another index for the project library, `https://` or `file://`.
- `JARVIS_OFFICIAL_LIBRARY_TIMEOUT_SEC`: the time limit to get the index.
- `JARVIS_FORCE_CALC_INSTALL=1`: builds each calculator package again in this run.
- `JARVIS_SAMPLERS_HOME`: the directory of the loaded samplers. The default is `~/.jarvis/samplers/`.
- `JARVIS_REDIS_NOTICE_STATE`: the file that records the one-time Redis notice.
- `NO_COLOR`: any value removes the colors from the version output and the animation from `Jarvis monitor`.

## Next steps

- [Validate a Task Card](validation.md): read a validation report.
- [Check a Calculator Module](../running/check.md): run the workflow on a few points.
- [Monitoring](../running/monitoring.md): watch a running scan.
