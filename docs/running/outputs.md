---
page_type: operations
applies_to: Jarvis-HEP 2.1.5
sources:
  - code: Jarvis-HEP/jarvishep2/io/archiver.py
  - code: Jarvis-HEP/jarvishep2/io/database.py
  - tex: 36-outputs
  - cmd: Jarvis convert -h
---

# Scan Outputs

After a scan, you have many files. This page tells which file holds what, which file to read first, and which files not to touch. Each scan writes the same layout under `outputs/<scan>/`.

## The output tree

Not each file is in each scan. The comments tell when a file is there.

```text
outputs/<scan>/
├── DATABASE/
│   ├── samples.hdf5            # the main record
│   ├── samples.csv             # all columns, for analysis
│   ├── samples.csv.md5         # hash of the HDF5 that made the CSV
│   ├── samples.0001.hdf5       # closed shard, large scans
│   ├── archive_manifest.jsonl  # one line for each packed bucket
│   ├── chain_history.csv       # MCMC family
│   ├── multinest_result.csv    # or dynesty_result.csv
│   ├── sampler_summary.json    # MCMC and nested methods
│   ├── sampler_identity.json   # loaded samplers
│   ├── chain.csv               # generational loaded samplers
│   ├── best_fit.json           # loaded samplers that report a best fit
│   └── unit_execution.json     # opera modules with units
├── SAMPLE/                     # only with store_samples: true
│   ├── 000001/                 # one bucket of points
│   └── 000002.tar.gz           # a packed bucket
├── levelset.json               # AdaptiveBridson only
├── run_summary.json
├── run_summary.csv
└── run_summary.txt
```

!!! warning "CAUTION"
    Do not change `outputs/<scan>/.jarvis2/` or `outputs/<scan>/.redis/`. `.jarvis2/` holds the runtime record that `Jarvis monitor` reads. `.redis/` holds the data of the Redis server of the scan.

Three more directories are at the project root:

- `logs/<scan>/`: the logs. See [Logs](logging.md).
- `images/<scan>/`: the flowchart and the figures.
- `checkpoints/<scan>/`: the checkpoints. See [Checkpoint and Resume](checkpoint.md).

## Read the results in Python

For most work, read `DATABASE/samples.csv`. Each observable is one column. A nested value is JSON text.

```python
import pandas as pd

df = pd.read_csv("outputs/scan-01/DATABASE/samples.csv")
ok = df[df["status"] == "Completed"]
```

The CSV contains the archived points, including failed evaluations. Check the columns `uuid`, `sample_index`, `status` and `LogL`. `LogL` is empty for a point without a value. `status` is `Completed` or `Failed`.

After a crash or a resume, [check for missing and repeated points](checkpoint.md#check-the-saved-results). For a single CSV file, inspect all rows with a repeated UUID.

```python
repeated = df.loc[df["uuid"].duplicated(keep=False)]
print(repeated.sort_values("uuid"))
```

If two rows disagree, check the inputs and the logs before you select a result. For multiple shards, combine the tables before this check.

To [replay the points](../samplers/csv.md#run-the-best-points-again), keep the UUID and select only the input parameters. Exclude `status` and `sample_index` from the inputs.

## Read the HDF5 record

`DATABASE/samples.hdf5` is the main record. The dataset `records` holds one JSON document for each point:

```python
import h5py, json

with h5py.File("outputs/scan-01/DATABASE/samples.hdf5") as f:
    rows = [json.loads(r) for r in f["records"][...]]
print(len(rows), rows[0]["LogL"])
```

Each document holds the variables, each kept output, the likelihood terms, `LogL`, `uuid`, `sample_index` and `status`. `product_list`, `bucket_dir` and `bucket_id` give the place of the files of the point.

The archiver adds records in batches. Pending batches can still be in Redis when you read the file.

### Large scans: shards

When `samples.hdf5` becomes larger than `archiver.max_hdf5_bytes` (1 GiB by default), the archiver closes it:

1. The file becomes `samples.0001.hdf5`, with its own `samples.0001.csv`.
2. A new `samples.hdf5` starts.
3. A closed shard does not change again.

!!! danger "WARNING"
    The records of a large scan are in all shards: `samples.0001.hdf5`, `samples.0002.hdf5`, and so on, then `samples.hdf5`. If you read only `samples.hdf5`, you lose the first points and get no error.

## Make samples.csv again

Jarvis-HEP writes `samples.csv` at the end of a run. After a stopped run, or after you delete the CSV, make it again from the HDF5 record:

```bash
Jarvis convert scan.yaml
```

```text
HDF5 → CSV  (converted)
  rows  →  20
  from  →  .../outputs/ck/DATABASE/samples.hdf5
  to    →  .../outputs/ck/DATABASE/samples.csv
```

`Jarvis convert` reads each `DATABASE/*.hdf5`. It does not use Redis. `samples.csv.md5` tells it if the HDF5 changed after the last export.

!!! danger "WARNING"
    Check the conversion status of each shard. If a shard is `empty`, an older CSV with the same name can still enter the plot.
    Move that CSV out of `DATABASE/` before you make the plot.

## Find the files of one point

With `store_samples: true`, the files of each point are in `SAMPLE/<bucket>/<uuid>/`: the saved input and output files, and the log of the point.

1. Find the row of the point in `samples.csv`.
2. Read its `bucket_id`, for example `000001`.
3. If `SAMPLE/000001/` exists, open `SAMPLE/000001/<uuid>/`.
4. If not, the bucket is packed. Unpack `SAMPLE/000001.tar.gz`.

At the end of a run, the packing has 10 seconds to complete. A bucket that is not ready stays as a directory. Its files are complete.

`DATABASE/archive_manifest.jsonl` has one line for each packed bucket:

```text
{"bucket": "000001", "source_path": ".../SAMPLE/000001", "archive_path": ".../SAMPLE/000001.tar.gz", "timestamp_utc": "2026-10-30T17:05:00Z", "mode": "tar_gz_prune"}
```

With `store_samples: false`, there is no `SAMPLE/`. The calculators run in temporary directories, and only `DATABASE/` stays. See [EnvReqs](../core/environment.md).

## Read the run summary

Jarvis-HEP writes the summary at the end of the run in three formats with the same fields: `run_summary.json`, `run_summary.csv` and `run_summary.txt`.

| Group | Fields |
| --- | --- |
| Identity and time | `run_id`, `project_name`, `sampler_name`, `start_time`, `end_time`, `wall_time_sec` |
| Counters | `total_points_submitted`, `total_points_finished`, `total_points_failed`, `success_rate` |
| Speed | `samples_per_sec`, `samples_per_min`, `throughput_points_per_min` (the same value as `samples_per_min`) |
| Workers | `configured_workers`, `peak_active_workers`, `mean_active_workers` |
| Time for each point | `avg_sample_sec`, `avg_point_eval_sec`, `median_point_eval_sec` |
| Reserved | `time_in_external_tools_sec`, `time_in_framework_sec`, `framework_overhead_fraction`, `retry_count`, `crashed_subtasks`, `skipped_subtasks`, `cpu_percent_mean`, `memory_rss_mb_peak`, `open_file_peak` |

- `sampler_name` is the name of the method, for example `MCMC`, `Grid` or `Random`.
- `avg_sample_sec` is the wall time divided by the completed points. The two other time fields give the same value.
- Jarvis-HEP does not fill `mean_active_workers` and the reserved fields. They are `null` in JSON, empty in CSV and `None` in text.

!!! note "NOTE"
    `time_in_external_tools_sec` and `crashed_subtasks` show `0`. This value is not a measurement. The failed points are in `total_points_failed`.

`run_summary.txt` also has the table `[Scan Performance]` that the console shows at the end of the run. For a nested method, `DATABASE/sampler_summary.json` keeps the likelihood calls and the iterations.

!!! tip "TIP"
    To archive a scan, archive `outputs/<scan>/`. To include the card, pack the project with `Jarvis project pack . --repro`. See [Standalone Projects](project.md).

## Next steps

- [Logs](logging.md): find the cause of a failed point.
- [Checkpoint and Resume](checkpoint.md): continue a stopped scan.
- [Plotting with Jarvis-PLOT](../jarvisplot/jarvisplot.md): make figures from `samples.csv`.
