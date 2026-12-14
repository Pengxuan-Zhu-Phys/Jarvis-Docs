---
page_type: reference
applies_to: Jarvis-PLOT 2.1.17
sources:
  - tex: 45-plot-scene
  - cmd: jplot man data-columns --json
  - cmd: jplot data -h
---

# DataSet

The block `DataSet` is a list of tables. Each entry gives one table a name. A layer reads the table with `data: [{source: <name>}]`. The table can be a file from a scan, a file from another tool, or numbers that Jarvis-PLOT makes from a recipe.

## Keys

| Key | Required | Meaning |
| --- | --- | --- |
| `name` | yes | The name that layers use |
| `type` | yes | `csv`, `parquet`, `hdf5`, `generated`, `pd.DataFrame` or `pd.Series` |
| `path` | for a file type | The file. For `csv`, also a list of files with the same columns. Not allowed for the other types |
| `generate` | for `generated` | The recipe. Not allowed for the other types |
| `transform` | no | Steps that change the table before each layer reads it. See [Transforms](transforms.md) |
| `dataset` | no, `hdf5` only | The HDF5 group that holds the columns |
| `columns` | no, `hdf5` only | The rename list, the load list and the `isvalid` policy |

The types:

| `type` | What it is |
| --- | --- |
| `csv` | A text table. The first line has the column names |
| `parquet` | A Parquet table |
| `hdf5` | An HDF5 file with one dataset for each column |
| `generated` | A table that Jarvis-PLOT makes from `generate` |
| `pd.DataFrame`, `pd.Series` | An empty table in memory |

To read the shards of a large scan as one table, give `csv` a list:

```yaml
DataSet:
  - name: scan
    type: csv
    path: [./DATABASE/samples.0001.csv, ./DATABASE/samples.csv]
```

An unknown key stops the check with `JP-SCH-001`. The message lists the allowed keys.

- A relative `path` starts from the workdir: the folder of the scene, or `project.workdir`. See [The Plot Scene](yaml-schema.md#project).
- Jarvis-PLOT reads only the columns that the figures use. The log gives a line such as `reading 3 of 11 columns`. To read all columns, set the environment variable `JP_DATASET_COLUMN_PRUNE=0`.

## Read the data before you write

Most errors in a scene are wrong column names. Read the real names before you write an expression. `jplot data` reads a file and writes nothing:

- `jplot data describe <file>`: each column with its type, its range and its role (`parameter` or `log_likelihood`). For HDF5, also the tree of groups.
- `jplot data head <file> -n 5`: the first rows.
- `jplot data eval '<expr>' --data <file>`: the result of one expression on the real data.
- `jplot data suggest-axes <file>`: a scale and limits for each column.

```bash
jplot data describe data/points.csv
```

```text
csv  /home/you/pq/data/points.csv  rows=500  cache=miss
  x  float64  [0.0102842153230992, 4.995129411619688]  role=parameter
  y  float64  [0.0186468114319393, 4.9959965913922915]  role=parameter
  LogL  float64  [-11.119632768647634, -0.0043839976766792]  role=log_likelihood
```

```bash
jplot data eval 'exp(LogL)' --data data/points.csv
```

```text
expr='exp(LogL)'  n=500  finite=500  range=[1.481852058507636e-05, 0.9956255980135195]
  sample: [0.8545811393135039, 2.254261630177807e-05, ...]
```

On a terminal, the output is short text. In a pipe, or with `--json`, each verb gives one JSON object with `ok`, `data`, `diagnostics` and `error`.

## HDF5 files

Jarvis-HEP writes its HDF5 file as one dataset of records. Draw a Jarvis-HEP scan from `samples.csv`. The type `hdf5` is for files with one dataset for each column, for example the output of GAMBIT.

```yaml
DataSet:
  - name: scan
    path: ./gm.hdf5
    type: hdf5
    dataset: data
    columns:
      isvalid_policy: clean
      rename:
        - {source: data/MSSM/m_A, target: mA}
        - {source: data/MSSM/tanb, target: tanb}
        - {source: data/LogLike, target: LogL}
```

| Key | Meaning |
| --- | --- |
| `dataset` | The group that holds the columns |
| `columns.rename` | Pairs of `source` (the full path in the file) and `target` (the name in expressions) |
| `columns.load_whitelist` | The datasets to load: a list of paths, or `only_in_list` for the datasets in `rename` |
| `columns.isvalid_policy` | `clean` (default) or `raw` |

- Without the block `columns`, an expression can use the last part of a path. `m_A` is then `data/MSSM/m_A`, if only one dataset has this name. The log can give `JP-VIZ-001 zero points` for such a layer, although the figure shows the points.
- With `rename`, give a pair for each column that the scene uses. In a test, a layer that used a column without a pair failed with `name 'tanb' is not defined`. `jplot doctor` does not find this error.
- GAMBIT writes a flag `<name>_isvalid` next to each column. With `clean`, Jarvis-PLOT removes the rows where a flag of a loaded column is false, and removes the flag columns. With `raw`, it keeps all rows and flags. In a test file of 2000 rows with 100 invalid rows, `clean` gave 1900 rows and `raw` gave 2000.

## Generated data

A theory curve, a reference line or a grid is not in a file. A `generated` table has no `path`. Its `generate.columns` make the columns in order:

```yaml
DataSet:
  - name: theory
    type: generated
    generate:
      columns:
        x: {linspace: [0, 10, 400]}
        y: {expr: "sin(x) * exp(-0.12 * x)"}
```

Each column uses one operation:

| Operation | Arguments | Result |
| --- | --- | --- |
| `linspace` | start, stop, number | Numbers at equal intervals |
| `logspace` | start, stop, number | Powers of ten at equal intervals of the exponent |
| `arange` | stop, or start, stop, step | Numbers from a step |
| `full` | count, value | The same value, repeated |
| `values` | a list | The numbers that you write |
| `expr` | an expression | A formula over the columns above it |

- A column can also be a number, a string or a list. A single value repeats to the length of the other columns.
- All columns that are not single values must have the same length.
- An `expr` can use only the columns above it.
- The `transform` list of the entry runs after the columns are made.

A layer can also make a table for itself only: write `generate` in place of `source` in its `data` entry. See [Figures and Layers](figures-layers.md).

## Failure modes

| Symptom | Cause | Remedy |
| --- | --- | --- |
| `JP-SCH-001` | An unknown key in an entry | Use only the keys in the table above |
| `JP-DAT-004` `data file not found` | The path does not exist | Correct the path. It starts from the workdir |
| `JP-DAT-006` | `path` is a list and the type is not `csv` | Give one file for each entry. Add one entry for each file, and give the layer all names: `data: [{source: [s1, s2]}]` |
| `name '<column>' is not defined` | A column name that is not in the file, or an HDF5 column without a `rename` pair | Run `jplot data describe`. Add the `rename` pair |
| `JP-VIZ-001` zero points | The filter or the transforms removed all rows | Test the filter with `jplot data eval` |
