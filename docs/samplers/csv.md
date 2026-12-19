---
page_type: sampler
applies_to: Jarvis-HEP 2.1.5
sources:
  - code: Jarvis-HEP/jarvishep2/runtime/_resume_service.py
  - code: Jarvis-HEP/jarvishep2/io/archiver.py
  - tex: 19-csv
  - cmd: Jarvis man sampler.CSV --json
  - code: Jarvis-HEP/jarvishep2/sampling/csv_sampler.py
---

# CSV

`CSV` reads physical points from a file and sends each row as one point. It makes no new points. Use it to run known points again, for example the best points of an earlier scan with a more expensive workflow. Each point can keep its UUID, so you can join the two results.

## How it works

1. The sampler reads the file one row at a time. It never loads the complete file into memory.
2. It changes each cell to a boolean, an integer or a number when it can. Other cells stay text.
3. If `selection` rejects the row, the sampler skips it.
4. It sends the values of the row as the parameters of the point, without a change.

`CSV` has no u-space. It does not read `Sampling.Variables`: the columns of the file are the parameters. A `Sampling.Mapper` on a `CSV` card stops the load with `JV2-MAP-010`. Put derived values in extra columns of the file.

!!! danger "WARNING"
    When you replay a scan, select only the input columns in `Bounds.variables`. Keep `uuid` in the file.
    By default, the sampler also reads `status` and `sample_index` if they exist. The Archiver can then write the old values for the new evaluation.

## Minimal card

```yaml
Scan: {name: csvr}
EnvReqs: {}
Sampling:
  Method: CSV
  Bounds:
    path: data/pts.csv
    variables: [x, y]
  LogLikelihood:
    - {name: LogL_Z, expression: z}
Operas:
  Modules:
    - name: Eggbox
      operator: jarvishep2.testing.eggbox.eggbox2d_numpy
      input:  [{name: x, expression: x}, {name: y, expression: y}]
      output: [{name: z, entry: z}]
```

The file `data/pts.csv`:

```text
uuid,x,y
bfea45d2-2fe2-c5bc-97ae-cd8cc3472497,1.1e-15,2.5
78ad7a21-0fc6-8764-55fa-b2a34ca971dd,1.1e-15,5.0
57076db7-13d6-f6cf-fe0c-b57b0781149f,2.5,1.1e-15
```

## Keys

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `Bounds.path` | string | none | Yes | The CSV file. An absolute path, a path relative to the card, or a `&J/` path |
| `Bounds.variables` | list | all columns except the UUID column | No | The columns to use as parameters |
| `Bounds.uuid_column` | string | `uuid` | No | The column with the UUID of each point. Upper or lower case |
| `Bounds.delimiter` | string | `,` | No | The column separator |
| `Bounds.encoding` | string | `utf-8` | No | The text encoding of the file |

`CSV` accepts only these five keys in `Bounds`. A missing `Bounds` gives `JV2-MTH-030`. A missing `path` gives `JV2-MTH-031`.

Remove blank lines before you start. A blank line can produce a point with empty parameter values. Remove spaces around the header names. Spaces around `uuid` can prevent the duplicate check.

The UUID rules:

- If the UUID column has a value, the point gets that UUID.
- If the column is missing, or the cell is empty, Jarvis-HEP makes the UUID from the path of the file and the row number.
- The same UUID in two rows stops the scan with an error that names the row.
- A name in `variables` that is not in the header row stops the scan.

## Run the best points again

1. Select completed points from the first scan. This example uses a single CSV file and the directory `data/`.

    ```bash
    mkdir -p data
    python3 - <<'PY'
    import pandas as pd
    df = pd.read_csv("outputs/broad/DATABASE/samples.csv")
    keep = (df["status"] == "Completed") & (df["LogL"] > -3.0)
    points = df.loc[keep, ["uuid", "m0", "m12", "tanb"]]
    if points["uuid"].isna().any() or not points["uuid"].is_unique:
        raise ValueError("Check missing or repeated UUIDs before replay")
    points.to_csv("data/survivors.csv", index=False)
    PY
    ```

2. Give the new scan a different name. Use this fragment in its task card.

    ```yaml
    Sampling:
      Method: CSV
      Bounds:
        path: data/survivors.csv
        variables: [m0, m12, tanb]
    ```

3. Add the expensive calculators to the new card.
4. Run the new card. Each point runs again with its UUID from the first scan.
5. Join the two `samples.csv` files on the `uuid` column.

## Checkpoint and resume

The checkpoint is `checkpoints/<scan>/CSV/runtime.pickle`. It holds the row index, the unfinished points and a fingerprint of the file: its size and its SHA-256. A resume runs the unfinished points again and then continues with the next row.

!!! danger "WARNING"
    Do not edit the file between a stop and a resume. A changed file does not match the fingerprint. Jarvis-HEP deletes the checkpoint, and the replay starts again from the first row. The log gives `Checkpoint sampler state rejected (starting fresh) -> CSV source file changed`.

## Reading the log

The settings at the start of `logs/<scan>/sampler.log`:

```text
CSV Sampler Settings ->
Field       | Value
----------- | ---------------------------
method      | CSV
seed        | 0
variables   | 0
workers     | 2
resume      | no
file        | /home/you/project/data/pts.csv
columns     | all
uuid column | uuid
selection   | x < 4
```

`variables` is `0` because `CSV` does not read `Sampling.Variables`. The summary at the end:

```text
CSV Sampler Summary ->
Field                     | Value
------------------------- | ------------------------------
stop reason               | end of file reached
submitted                 | 4
completed                 | 4
failed                    | 0
elapsed                   | 00:00:02.150
file                      | /home/you/project/data/pts.csv
rows read                 | 4
points submitted          | 4
rows skipped by selection | 0
```

`rows read` minus `rows skipped by selection` is `points submitted`.

## Summary

`CSV` is not a generator. It runs the rows of a file again, each with its own UUID. It has no u-space and no `Mapper`.

| Field | CSV |
| --- | --- |
| Proposes | The rows of a file, in order |
| Uses feedback | No |
| Deterministic | Yes. The file sets the points |
| Checkpoint | The row index, the unfinished points and a fingerprint of the file |
| Budget keys | The number of rows in the file |
| Related pages | [Random](random.md), [Outputs](../running/outputs.md), [The Sampling Block](../core/samplers.md) |
