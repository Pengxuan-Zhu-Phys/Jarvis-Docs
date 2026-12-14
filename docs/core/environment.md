---
page_type: reference
applies_to: Jarvis-HEP 2.1.5
sources:
  - tex: 10-envreqs
  - tex: 11-command-system
  - cmd: Jarvis man yaml.EnvReqs --json
  - cmd: Jarvis man yaml.EnvReqs.V2 --json
  - cmd: Jarvis man yaml.EnvReqs.V2.checkpoint --json
  - cmd: Jarvis man yaml.EnvReqs.CERN_ROOT --json
  - code: Jarvis-HEP/jarvishep2/runtime_config.py
---

# EnvReqs

The `EnvReqs` block has three parts. `OS`, `Python` and `CERN_ROOT` state what the computer must provide. `Check_default_dependencies` loads shared settings from a project file. `V2` holds the runtime settings: the number of Workers, the files that a scan keeps, the Archiver, checkpoints and the Redis server.

```yaml
EnvReqs:
  Check_default_dependencies:
    required: true
    default_yaml_path: "&J/deps/environment_default.yaml"
  V2:
    workers: 8
```

`EnvReqs` is a required key, but `EnvReqs: {}` is valid. All keys in it are optional.

## Keys

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `OS` | list | none | No | The operating systems that the scan accepts |
| `Python` | mapping | none | No | The minimum Python version and the required packages |
| `CERN_ROOT` | mapping | none | No | The CERN ROOT check and the `@{ROOT path}` prefix |
| `Check_default_dependencies` | mapping | none | No | Loads shared settings from a project file |
| `V2` | mapping | none | No | The runtime settings |

Jarvis-HEP checks each key in `EnvReqs` and in `V2`. A misspelled key stops the load and names the valid keys. Two places are less strict: the keys inside `Python` and `CERN_ROOT` are not checked one by one, and two `archiver` keys have no effect.

If a `V2` setting seems to have no effect, look at the shared settings file. Its values apply where the card sets nothing.

## OS, Python and CERN_ROOT

```yaml
EnvReqs:
  OS:
    - {name: Darwin, version: ">=10.14"}
    - {name: Linux, version: ">=3.10.0"}
  Python:
    version: ">=3.10"
    Dependencies:
      - {name: numpy, required: true, version: ">=1.24"}
      - {name: iminuit, required: false, version: ">=2.0"}
  CERN_ROOT:
    required: false
```

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `OS[].name` | string | none | Yes | `Darwin` or `Linux`. Upper or lower case |
| `OS[].version` | string | none | Yes | The minimum kernel release, as `>=X.Y` |
| `Python.version` | string | none | No | The minimum Python version, as `>=X.Y` |
| `Python.Dependencies[]` | list | none | No | `{name, required, version}` for each PyPI package. `version` is `>=X.Y` or `>X.Y` |
| `CERN_ROOT.required` | boolean | `false` | No | `true` runs `root-config --version` and checks `version` |
| `CERN_ROOT.version` | string | none | No | The minimum ROOT version, as `>=X.Y` |
| `CERN_ROOT.get_path_command` | string | none | No | A command whose output is the ROOT prefix, normally `root-config --prefix` |
| `CERN_ROOT.path` | string | none | No | A fixed ROOT prefix |
| `CERN_ROOT.Dependencies[]` | list | none | No | `{name, check_command, expected_output, required}` for each ROOT feature |

The rules:

- An empty or absent `OS` list accepts each system.
- A missing package or feature with `required: true` stops the scan. With `required: false`, it gives a warning.
- Jarvis-HEP checks `Python.version` and `CERN_ROOT.version` only in the form `>=X.Y`. It skips another form with a warning.
- Jarvis-HEP runs each `CERN_ROOT` command without a shell. Write one program and its arguments. A pipe, `&&` or a shell variable does not work.
- Jarvis-HEP reads `CERN_ROOT.Dependencies` only when `CERN_ROOT.required` is `true`.

The **`@{ROOT path}`** token gets its value from `CERN_ROOT`. With `required: true`, `get_path_command` gives the prefix. If `get_path_command` is not set, Jarvis-HEP uses `path`. Jarvis-HEP reads `path` also when `required` is `false`.

Jarvis-HEP checks these blocks before it starts Redis, the Workers and the Archiver. It prints a table with one row for each check. Each `FAIL` row stops the run:

```text
Environment requirements preflight
Check                      | Required        | Detected        | Status
-------------------------- | --------------- | --------------- | -------
Python                     | >=3.99          | 3.13.13         | FAIL
  PyPI·numpy               | >=9.0           | 2.5.0           | FAIL
  PyPI·iminuit (optional)  | >=2.0           | not installed   | WARN
OS                         | configured      | Darwin-27.0.0   | PASS
CERN ROOT                  | false           | not checked     | SKIPPED
Result                     | -               | -               | FAIL
```

A card seldom writes these blocks. The shared settings file of a project has a `Python` block and a `CERN_ROOT` block with `required: false`. For a card that needs ROOT, write one line:

```yaml
EnvReqs:
  CERN_ROOT: {required: true}
```

## Check_default_dependencies

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `required` | boolean | `false` | No | `true` loads the file |
| `default_yaml_path` | string | none | Yes, when `required` is `true` | The file, normally `&J/deps/environment_default.yaml` |

`Jarvis project create` writes this file. The file has its own `EnvReqs` block. Jarvis-HEP merges it with the card by these rules:

- The `V2` map of the file goes under the `V2` map of the card, key by key. The card always wins.
- The `Python` and `CERN_ROOT` blocks merge in the same way.
- The `OS` list of the file applies only if the card has no `OS` list.
- The `Python.Dependencies` list of the card adds to the list of the file. If both lists have the same package, only the fields that the card gives replace the fields of the file. An empty list, `Dependencies: []`, clears all package checks.
- No other list is merged. A list in the card replaces the list of the file.

A missing or malformed file stops the load. The file has the same strict rules as the card.

## V2

This card shows all `V2` keys. It is a list, not a recommendation. Most cards set only `workers`.

```yaml
EnvReqs:
  V2:
    workers: 4              # Worker processes
    batch_size: 256         # sampler submit group
    store_samples: true     # keep the files of each point
    sample_directory:       # SAMPLE/ bucket layout
      limit: 200
    archiver:               # database writer
      mode: process
      batch_size: 200
    worker:                 # policy of each Worker
      force_serial_layers: false
      sample_artifacts: auto
    factory:                # supervision and packing limit
      watchdog: {enabled: true, stale_sec: 30.0}
      archive_backpressure: {enabled: true, high_water_sec: 10, low_water_sec: 3}
    redis:                  # Redis server address
      host: 127.0.0.1
      port: 6379
    check_modules:          # Jarvis check budget
      n_samples: 10
    checkpoint:             # resume snapshots
      enabled: true
      heartbeat: 30
    monitor:                # reserved
      hz: 120
```

| Key | Type | Default | Meaning |
| --- | --- | --- | --- |
| `workers` | integer ≥ 0 | `0` (one Worker). The project file sets `4` | The number of Worker processes |
| `batch_size` | integer ≥ 1 | `256` | The number of tasks that the sampler sends to Redis in one group |
| `store_samples` | boolean | `true` | Keeps the directory and the log of each point |
| `sample_directory` | mapping | see below | The layout of `SAMPLE/` |
| `archiver` | mapping | see below | The database writer |
| `worker` | mapping | see below | The execution policy of each Worker |
| `factory` | mapping | see below | The Worker watchdog and the packing limit |
| `redis` | mapping | see below | The address of the Redis server |
| `check_modules` | mapping | see below | The budget of `Jarvis check` |
| `checkpoint` | mapping | see below | The resume snapshots |
| `monitor` | mapping | `{hz: 120}` | Reserved. The value has no effect |

`Jarvis check` always runs one Worker, whatever `workers` says. [Performance](../advanced/performance.md) explains how to select `workers`.

!!! warning "CAUTION"
    `workers` is the count. `worker` is the policy mapping. `worker: 4` stops the load with `EnvReqs.V2.worker is a policy mapping; use workers: N for the worker count`.

## store_samples

With `true`, each point keeps its directory `SAMPLE/<bucket>/<uuid>/` with its input files, its output files and its log `Sample_running.log`. The Archiver packs each finished bucket to `<bucket>.tar.gz`.

With `false`, a point that needs a directory gets a temporary one. Jarvis-HEP deletes it when the point ends. The database still gets each result. These outputs change:

- `SAMPLE/` and `DATABASE/archive_manifest.jsonl` are not written.
- `samples.csv` has no `product_list`, `bucket_dir` and `bucket_id` columns.
- A failed point has no log to read.

Use `false` for a large scan where the files of each point cost more disk space than they are worth. The value must be a YAML boolean. A quoted `"no"` stops the load.

## sample_directory

A *bucket* is a numbered directory that holds a fixed number of points. Buckets keep each directory small.

| Key | Type | Default | Meaning |
| --- | --- | --- | --- |
| `enabled` | boolean | `true` | Puts the points in buckets |
| `limit` | integer ≥ 1 | `200` | The number of points in each bucket |
| `width` | integer ≥ 1 | `6` | The width of the bucket name, `000001` |
| `pack` | boolean | `true` | Packs a bucket to `tar.gz` after all its points are in the database |
| `start_bucket` | integer ≥ 1 | `1` | The number of the first bucket |

Jarvis-HEP packs a bucket only when it is full, no point in it runs and the database holds each point in it.

## archiver

The Archiver is one process that writes finished points to the database in groups, so the Workers do not wait for the disk.

| Key | Type | Default | Meaning |
| --- | --- | --- | --- |
| `mode` | string | `process` | `process` runs a separate Archiver process. `thread` runs it in the control process |
| `batch_size` | integer | `200` | The number of points in each database write |
| `flush_interval_sec` | number | `1.0` | The time after which a partial group is written. The minimum is `0.05` |
| `max_hdf5_bytes` | integer | `1073741824` | The size (1 GiB) after which the Archiver starts a new HDF5 file |
| `pack_buckets` | boolean | `true` | Packs full buckets after the database write |
| `strategy` | string | `move` | `move` or `copy`. No effect |
| `delete_after_archive` | boolean | `true` | No effect |

`strategy` and `delete_after_archive` are checked but have no effect. A Worker writes the files of each point directly to their final place under `SAMPLE/`.

## worker, factory and monitor

| Key | Type | Default | Meaning |
| --- | --- | --- | --- |
| `worker.force_serial_layers` | boolean | `false` | Runs the calculators of one point one at a time, also when their dependencies allow parallel runs. Use it to find a failure that depends on timing |
| `worker.sample_artifacts` | string | `auto` | When a point gets its directory and log. See the list below |
| `factory.watchdog` | mapping | see below | The supervision of the Workers |
| `factory.archive_backpressure` | mapping | see below | The pause of the Workers while the packing of `SAMPLE/` buckets is behind |
| `monitor.hz` | number ≥ 1 | `120` | The only key of `monitor`. Reserved. No effect on the scan or on `Jarvis monitor` |

With `store_samples: true`, `sample_artifacts` has three values:

- `auto`: a point gets its directory and log before the workflow if the workflow has a calculator or uses `@Sdir`. A failed point always gets them.
- `always`: each point gets its directory and log before the workflow.
- `never`: no point gets a directory or a log, also when it fails.

With `store_samples: false`, Jarvis-HEP ignores `sample_artifacts`.

The watchdog supervises the Workers. A Worker that sends no heartbeat for `stale_sec` seconds is dead. The watchdog replaces it and puts its point back on the queue. If Workers die too fast, the watchdog slows down or stops the replacements.

| `factory.watchdog` key | Default | Meaning |
| --- | --- | --- |
| `enabled` | `true` | Runs the watchdog |
| `poll_interval_sec` | `2.0` | The time between two checks |
| `stale_sec` | `60.0` | The silence after which a Worker is replaced |
| `max_sample_retries` | `3` | The number of times one point goes back on the queue after its Worker died. Then the point is failed |
| `inflight_idle_grace_sec` | `30.0` | The time that a Worker can report idle while it holds the same point |
| `respawn_cooldown_sec_base` | `5.0` | The wait before a replacement. It doubles after each death in the same slot |
| `respawn_cooldown_sec_cap` | `60.0` | The maximum wait before a replacement |
| `death_window_sec` | `60.0` | The time window in which deaths are counted |
| `degraded_frac` | `0.10` | The fraction of `workers` that dies in the window before replacements wait at least 20 seconds |
| `death_rate_frac` | `0.20` | The fraction of `workers` that dies in the window before replacements stop |
| `death_rate_abs_min` | `10` | The minimum number of deaths that stops replacements |
| `pause_grace_sec` | `60.0` | The time after which a slowed or stopped scan continues normal replacements. A stopped scan with no live Worker for this time ends |

Fast points can fill buckets faster than the Archiver packs them. The disk then holds many unpacked files. With `archive_backpressure`, the Workers take no new point while the packing is behind. The points that already run continue.

| `factory.archive_backpressure` key | Type | Default | Meaning |
| --- | --- | --- | --- |
| `enabled` | boolean | `false`. The project file sets `true` | Pauses the Workers while the packing is behind |
| `high_water_sec` | number > 0 | `10` | The packing work, in seconds, that starts a pause |
| `low_water_sec` | number > 0 | `3` | The packing work, in seconds, that ends a pause. It must be less than `high_water_sec` |

The pause applies only when `store_samples`, `sample_directory.pack` and `archiver.pack_buckets` are `true`. It does not apply during `Jarvis check`. The time of a pause does not count for the feedback timeout of a sampler. `factory.log` gets a line with `archive admission paused` or `archive admission open` at each change.

## redis

Jarvis-HEP starts a private `redis-server` for each scan and stops it at the end. Its files are in the `.redis/` directory of the scan.

| Key | Type | Default | Meaning |
| --- | --- | --- | --- |
| `host` | string | `127.0.0.1` | The address of the server |
| `port` | integer 1 to 65535 | `6379` | The TCP port of the server |
| `db` | integer ≥ 0 | `0` | The Redis database number |

If another program uses the port, the result depends on where the port comes from:

- **The port comes from the shared settings file.** Jarvis-HEP selects the next free port. It writes the new port to `EnvReqs.V2.redis.port` of the shared file and continues. The warning reads `Redis port 127.0.0.1:<old> is occupied; reassigned this project to <new>`. Later scans of the project use the new port.
- **The card sets `redis.port`, or the card loads no shared file.** The run stops with `Redis port 127.0.0.1:<port> is already used by another program`. Remove `redis.port` from the card, or set a free port.

`Jarvis monitor` and `Jarvis ps` find a scan from the runtime data that the scan publishes. They follow the port of the card.

## check_modules

Only `Jarvis check` reads these keys. See [Check a Calculator Module](../running/check.md).

| Key | Type | Default | Meaning |
| --- | --- | --- | --- |
| `data` | string | `&J/data/check_modules_points.csv` | A CSV file of fixed points. Jarvis-HEP uses it if the file exists |
| `n_samples` | integer | `10` | The number of points from `Sampling.Method` when no CSV file exists |
| `timeout_sec` | number | `120.0` | The maximum time to wait for the points to reach the database. `Jarvis check --timeout` overrides it |

## checkpoint

| Key | Type | Default | Meaning |
| --- | --- | --- | --- |
| `enabled` | boolean | `true` | Writes resume snapshots. With `false`, a stopped scan cannot resume, and `--resume` stops with an error |
| `heartbeat` | number ≥ 30 | `30` | The minimum time in seconds between two snapshots |

The heartbeat is a minimum, not a timer. After this time, the sampler writes the snapshot at the next safe point, never in the middle of a generation. A larger value writes less often, but repeats more work after a stop. [Checkpoint and Resume](../running/checkpoint.md) explains resume.

## Failure modes

- **A misspelled key in `EnvReqs`.** `JV2-SCH-001` at `$.EnvReqs`, for example `Additional properties are not allowed ('Pythonn' was unexpected)`. The suggestion names the nearest key.
- **An unknown key in `V2`.** `JV2-LOAD-002` with `unsupported task EnvReqs.V2 setting(s): <key>`. The message lists the valid keys.
- **A wrong value in `archive_backpressure`.** `JV2-LOAD-002`, for example `EnvReqs.V2.factory.archive_backpressure.low_water_sec: must be less than high_water_sec`.
- **A number for `worker`.** `JV2-LOAD-002` with `EnvReqs.V2.worker is a policy mapping; use workers: N for the worker count`.
- **A text for a boolean.** `JV2-LOAD-002`, for example `EnvReqs.V2.store_samples must be a YAML boolean (true or false), got 'no'`.
- **A heartbeat below 30.** `JV2-ENV-012` at `EnvReqs.V2.checkpoint.heartbeat`.
- **An unknown checkpoint key.** `JV2-SCH-001` and `JV2-ENV-013` with `unsupported setting(s): <key>; supported: enabled, heartbeat`.
- **A port outside 1 to 65535.** `JV2-ENV-042` at `EnvReqs.V2.redis.port`.
- **The port is in use.** See [redis](#redis).
- **The preflight fails.** `Run failed: Environment requirements failed:` and one line for each failed check. Install the missing part, or change the requirement.
- **`@{ROOT path}` has no value.** `Cannot resolve '@{ROOT path}': configure EnvReqs.CERN_ROOT with a path or get_path_command.` A misspelled key inside `CERN_ROOT` also gives this error, because Jarvis-HEP does not check those keys.

## Not in this block

- **A thread count for each sampler, or Worker pinning.** All Workers take tasks from one shared queue.
- **A mode switch.** A test with 20 points and a production scan use the same runtime path.
- **A concurrency limit for one calculator.** Use a pool in the calculator. See [Calculators](calculator.md).
- **An output path.** The outputs go to `<project-root>/outputs/<Scan.name>/`.
