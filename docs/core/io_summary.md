---
page_type: reference
applies_to: Jarvis-HEP 2.1.5 with Jarvis-HEP-Portal 1.5.6
sources:
  - tex: 13b-portal-formats
  - cmd: jportal man
  - cmd: Jarvis portal -h
  - cmd: Jarvis man calculator.execution.input --type SLHA --json
  - code: Jarvis-Portal/src/jarvis_portal/adapters/slha.py
  - code: Jarvis-Portal/src/jarvis_portal/adapters/mssm_slha1.py
  - code: Jarvis-Portal/src/jarvis_portal/adapters/dat.py
  - code: Jarvis-Portal/src/jarvis_portal/adapters/xslha.py
  - cmd: Jarvis man calculator.execution
  - cmd: Jarvis man calculator.execution.input --type JSON --json
  - cmd: Jarvis man calculator.execution.output --type JSON --json
---

# File Formats

Jarvis-HEP uses Portal to prepare calculator inputs and read results from output files.
Choose the file format with `type` in each `execution.input` or `execution.output` entry.

| Format | Input actions | Output values |
| --- | --- | --- |
| [JSON](#json) | `Dump` | A key or dotted path through objects |
| [Wolfram](#wolfram) | `Dump` | A dotted path through Associations and lists |
| [CSV](#csv-tsv-and-dat) | `Dump` | A cell or a whole column |
| [TSV](#csv-tsv-and-dat) | `Dump` | A cell or a whole column |
| [DAT](#csv-tsv-and-dat) | `Dump` | A cell or a whole column |
| [SLHA](#slha) | `File`, `Replace`, `SLHA`, `WriteBlock`, `ConvertToSLHA1` | Block entries, decay widths and branching ratios |
| [xSLHA](#xslha) | Output only | Extended spectrum entries, including one-loop decays |
| [Text](#text) | `Replace`, `File` | Input only |

Run `Jarvis portal man` for the formats available to Jarvis-HEP V2. Run `Jarvis portal man slha` for its SLHA examples.

## Keys

The keys of each file entry:

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `name` | string | none | Yes | The label of the entry. The name of an output entry, or of a saved input entry, becomes an observable that holds the path of the file copy |
| `path` | string | none | Yes | The file. Phase-2 tokens are replaced. `@Sdir` is the directory of the point |
| `type` | string | none | Yes | The format name from the table above. Use the case shown in the table |
| `save` | boolean | `false` | No | Keeps a copy of the file with the point. See [Calculators](calculator.md#save) |
| `actions` | list | none | Input only | The write actions. They run in the order of the list |
| `variables` | list | none | Output only | One entry for each value to read |

### Validate a file entry

Run `Jarvis validate task.yaml` to check the file entries in a task card.
Each invocation uses the formats and schemas from the installed Portal.
All eight built-in formats supply rules for their supported directions.
For example, `Dump` in an SLHA input produces an error at `actions[0].type` when it is the first action.
A DAT input variable without a destination column also fails validation.

Use `Jarvis man calculator.execution.input --type SLHA` to inspect the rules and examples for that direction.
If a third-party adapter supplies no schema, Jarvis checks the common fields and reports the limit.
File contents and expression results depend on the sample. Portal checks the final DAT table when it writes the file.

### Write a value

For a `Dump` action, give each variable a `name`.

- With an `expression`, Portal writes the result of the expression. The result also becomes an observable with that name, if the point does not have one. The expression can use Operas functions. See [Expressions and Tokens](symbol.md).
- Without an `expression`, Portal writes the observable with that name.

Each name in the expression must hold a number. If not, the point fails with `Dump expression '...' misses parameters: [...]`. `Dump` writes numbers as they are. `Replace` and `SLHA` write them in the form `7.00000000E+00`.

### Read a value

Each entry in `variables` names the observable to fill. It also gives the place of the value in the terms of the format. [When something is missing](#when-something-is-missing) gives the result when the value is not in the file.

## JSON

The file holds one JSON object. An input entry reads the file if it exists, sets the values of its `Dump`, and writes the full object back. It keeps the keys that it does not name. `entry` is a dotted path through nested objects. Portal makes the missing levels. Without `entry`, the value goes to the top level under its `name`.

```yaml
input:
  - name: inp
    path: "@Sdir/input.json"
    type: JSON
    actions:
      - type: Dump
        variables:
          - {name: xx, expression: "x * Pi"}
          - {name: tag}                   # copies the observable tag
          - {name: cx, expression: "x + y", entry: "test.config.x"}
          - {name: nope}                  # no such observable
output:
  - name: oup
    path: "@Sdir/output.json"
    type: JSON
    variables:
      - {name: z}                         # the top-level key z
      - {name: chi2, entry: "fit.chi2"}
```

With x = 5, y = 4.27 and tag = 3, the file `{"mode": 1, "xx": 0}` becomes:

```json
{
    "mode": 1,
    "xx": 15.707963267948966,
    "tag": 3,
    "test": {
        "config": {
            "x": 9.27
        }
    },
    "nope": "MISSING_VALUE"
}
```

The output file `{"z": 32.5, "Time": 0.95, "fit": {"chi2": 1.5, "ok": true}}` gives z = 32.5 and chi2 = 1.5.

- A value that is a list or an object is read as a whole. `entry` goes through objects only, not into lists.
- The top level must be an object. Each other document fails the point.

## Wolfram

The file holds one Wolfram Language Association, `<|"key" -> value, ...|>`, with nested Associations and lists. `entry` is a dotted path as for `JSON`. A whole number is a list position from `0`. For example, `Channels.0.BR` is the `"BR"` of the first element of `"Channels"`.

When Portal writes, it makes the missing levels. It makes a list longer with `Null` up to the position. It writes the file with an indent of two spaces.

```yaml
output:
  - name: result
    path: "@Sdir/output.wl"
    type: Wolfram
    variables:
      - {name: BR_bb, entry: "Channels.0.BR"}
      - {name: Width}
```

## CSV, TSV and DAT

These are one table with three separators: a comma, a tab, or one or more spaces and tabs. The entries of these formats have three more keys:

| Key | Type | Default | Meaning |
| --- | --- | --- | --- |
| `header` | boolean | `true` | The first line holds the column names. With `false`, each line is data |
| `columns` | list | none | The column names, for a file without a header line or a file that does not exist yet |
| `comment` | string | `#` | `DAT` only. Portal skips the lines that start with it |

`column` is a name or a position from `0`. `row` is a data row from `0`. The header line is not a row.

```yaml
input:
  - name: params
    path: "@Sdir/input.csv"
    type: CSV
    actions:
      - type: Dump
        variables:
          - {name: mass, expression: "x * 25", column: mass}
          - {name: g2, expression: "x * 0.06", column: coupling, row: 1}
output:
  - name: fit
    path: "@Sdir/output.csv"
    type: CSV
    variables:
      - {name: chi2, row: 0}             # the column chi2, first row
      - {name: masses, column: mass}     # the full column
      - {name: ll, column: 2, row: 1}    # third column, second row
```

With x = 5, the input file before and after:

```text
mass,coupling          mass,coupling
0.0,0.0                125.0,0.0
                       ,0.3
```

The output file below gives chi2 = 1.5, masses = [125.0, 126.0] and ll = −1.05:

```text
chi2,mass,fit_loglike
1.50,125.0,-0.75
2.10,126.0,-1.05
```

- **Write.** Each `Dump` variable needs a `column`. The default `row` is `0`. Portal adds a missing column or row, with empty cells around the new value. A column name needs `header: true` or `columns`.
- **Read.** The default `column` is the `name` of the variable. With `row`, Portal reads one cell. Without `row`, it reads the full column: one row gives a number, more rows give a list. A cell that looks like a number becomes a number.
- **DAT.** Portal writes one space between cells and removes comment lines and alignment. Each cell must contain a single field without whitespace.
  Portal checks the table after the last `Dump` action. Later actions can fill gaps left by earlier actions.
  Fill every cell and, with `header: true`, give every column a name. Supply zero explicitly if the calculator needs zero.
  A gap in the final table raises `ValueError` before Portal creates or overwrites the file.

## SLHA

An SLHA card holds named blocks of indexed values and `DECAY` tables.

To read, give `block` and `entry`. `entry` is a number for a block with one index, or a list for more indices, for example `[1, 1]` in `NMIX`. In `DECAY`, a number reads the total width. A list `[parent, daughter, ...]` reads the branching ratio of that channel, with the daughters in any order.

```yaml
output:
  - name: spectrum
    path: "@Sdir/SPheno.spc"
    type: SLHA
    variables:
      - {name: mN1, block: MASS, entry: 1000022}
      - {name: N11, block: NMIX, entry: [1, 1]}
      - {name: WN2, block: DECAY, entry: 1000023}
      - {name: BRN2gam, block: DECAY, entry: [1000023, 22, 1000022]}
```

```text
Block MASS
   1000022   1.00000000E+02   # Chi(1)
   25        1.25000000E+02   # hh(1)
Block NMIX
  1  1   9.00000000E-01   # N_11
DECAY   1000023     2.78107992E-14   # neutralino2 decays
     5.39016778E-03    2     1000022        22   # BR(N2 -> N1 gam)
     9.94609832E-01    3     1000022        -5         5
```

This card gives mN1 = 100, N11 = 0.9, WN2 = 2.78107992e-14 and BRN2gam = 0.00539016778.

### Write an SLHA input

Portal runs the actions in list order and writes the result to `path`.

| Action | When to use it |
| --- | --- |
| `File` | Load an upstream card. Set `source` to the observable that holds its path. A leading `File` can supply a new destination. |
| `Replace` | Fill a numeric placeholder everywhere it occurs. This preserves the surrounding text and comments. |
| `SLHA` | Set an individual `entry` in an existing `block`. Portal changes only that value. |
| `WriteBlock` | Create or replace a whole named block. An existing block keeps its `Q` scale unless you supply `scale`. |
| `ConvertToSLHA1` | Convert an MSSM spectrum from SLHA2 to SLHA1 with `model: MSSM`. |

Without an upstream file, the first edit reads the card at `path`. For example, this fragment fills three placeholders in an existing template.

```yaml
input:
  - name: flexin
    path: "@Sdir/LesHouches.in"
    type: SLHA
    actions:
      - type: Replace
        variables:
          - {name: M1, placeholder: ">>M1<<"}
          - {name: M2, placeholder: ">>M2<<", expression: "2000"}
          - {name: Tb, placeholder: ">>TB<<", expression: "tb"}
```

An `SLHA` action keeps all other entries, the comments and the `DECAY` tables:

- The case of a block name has no effect: `minpar` and `MINPAR` are the same block.
- Portal adds an entry that the block does not have. Omit `entry` for a block that holds a single scalar.
- The block must exist. If it does not, the point fails. Use `WriteBlock` to make a new block.
- The card does not need a `MASS` block. Thus the action also works on the input card of a spectrum generator.

A spectrum can hold the same block at more than one `Q` scale. An `SLHA` action on that block fails with `ambiguous block name`. Use `WriteBlock`, and give the `scale` of the block to replace.

### Prepare a spectrum for micrOMEGAs

To add the Higgs mixing angle to a SPheno spectrum, read `HMIX[11]` as `alphaH` in the upstream module.
Jarvis-HEP then runs that module first, because this entry reads its outputs `spectrum` and `alphaH`. This input fragment loads the `spectrum` file and writes the angle to `BLOCK ALPHA`.

```yaml
input:
  - name: relic_input
    path: "@Sdir/relic_input.slha"
    type: SLHA
    actions:
      - {type: File, source: spectrum}
      - type: WriteBlock
        block: ALPHA
        variables:
          - {name: alphaH}
```

For `alphaH = -0.125`, the new block contains one line with the value `-1.25000000E-01`.
Omit `entry` for a single scalar. For indexed entries, use an integer or a list such as `[1, 2]`.
Supply each value with a runtime `name`, a literal `value`, or an `expression`.

For a FlexibleSUSY SLHA2 spectrum, use this action list in the same input entry.

```yaml
actions:
  - {type: File, source: spectrum}
  - {type: ConvertToSLHA1, model: MSSM}
```

The conversion supports real MSSM spectra that conserve R-parity, CP and flavour.
It relabels sfermion masses, writes the stop, sbottom and stau mixing matrices, and keeps signed neutralino masses.
A sfermion of the first two generations gets the label of its larger component, left or right. SLHA1 has no mixing matrix for these sfermions, so the conversion omits their mixing.
A running block such as `GAUGE` can occur at more than one `Q` scale. The conversion keeps each of them.
The SLHA2 conversion writes spectrum blocks only. Read decay data from the upstream file if you need them.

### xSLHA

`xSLHA` is for output only. It reads the extended SLHA files of the SPheno versions that SARAH generates. It takes `block` and `entry` as `SLHA` does, and the block names can be in each case. It also reads `DECAY1L`, the one-loop decay tables, in the same way as `DECAY`.

For a complex entry named `mix`, Portal returns two observables, `Re[mix]` and `Im[mix]`.

## Text

Use `Text` for each plain-text input file: a command file, a namelist, or a card in another format. `Text` is for input only. It has two actions:

- **`Replace`** works as in `SLHA`. The file must be at `path`. The value must be a number.
- **`File`** copies the `source` file byte for byte to `path`, and makes the directories. The actions after it do not run. If Portal does not find the source, it writes a warning in the log of the point and continues with the next action.

```yaml
input:
  - name: hdecay_input
    path: "@Sdir/hdecay.in"
    type: Text
    actions:
      - type: Replace
        variables:
          - {name: mh, placeholder: ">>>HIGGS_MASS<<<"}
          - {name: gh, placeholder: ">>>WIDTH<<<", expression: "mh / 25000"}
```

With mh = 125, the template before and after:

```text
MASS  = >>>HIGGS_MASS<<<          MASS  = 1.25000000E+02
WIDTH = >>>WIDTH<<<               WIDTH = 5.00000000E-03
```

## When something is missing

| Missing | `JSON`, `Wolfram`, tables | `SLHA`, `xSLHA` | `Text` |
| --- | --- | --- | --- |
| A value, when Portal reads | Left out | The point fails. A `DECAY` channel that is not in the table reads `0` | Not used |
| The file, when Portal reads | An error in the log of the point. Each value is left out | The point fails | Not used |
| The file, when Portal writes | Created for valid input | SLHA needs an existing card or a leading `File` with a valid source | `Replace` needs a template. `File` can create the destination |
| An observable, when Portal writes | Written as `MISSING_VALUE` | `Replace` leaves the placeholder. `SLHA` and `WriteBlock` need a finite number | Written as `MISSING_VALUE` |

A value that is left out is not an error. An expression that needs the value fails the point. See [LogLikelihood](likelihood.md).

## Test an entry without a scan

`Jarvis portal` runs file entries with the V2 formats in the table above.
The standalone `jportal` uses the V1 formats: JSON, Wolfram, CSV, TSV, DAT and Text. Use `Jarvis portal` for SLHA and xSLHA.

1. Run the calculator one time by hand, and keep its output file.
2. Write a file `io.yaml`. It holds the lists `input` and `output`, and `observables`: the values that input entries can write.

    ```yaml
    observables: {mh: 125.0}
    input:
      - name: hdecay_input
        path: hdecay.in
        type: Text
        actions:
          - type: Replace
            variables:
              - {name: mh, placeholder: ">>>HIGGS_MASS<<<"}
              - {name: gh, placeholder: ">>>WIDTH<<<", expression: "mh / 25000"}
    ```

3. Run the entries:

    ```bash
    Jarvis portal io.yaml
    ```

4. Read the output. It is one JSON object with each value that was read, and each value that an expression wrote:

    ```json
    {
      "gh": 0.005
    }
    ```

5. When the values are correct, copy the entries into the card.

The command changes the files as a scan does. It has these limits:

- Relative paths start from the directory of `io.yaml`. Tokens such as `@Sdir` are not replaced, so write plain paths.
- Expressions know numbers, the `observables`, `Pi` and `+ - * / ** %`. Functions work only in a scan or in `Jarvis check`.
- Two values with the same name stop the run with `Duplicate observable name`.

## Failure modes

- **An unknown or misspelled `type`.** `JV2-SCH-002` with the list of formats, for example `unsupported input format 'Json'; Portal supports: CSV, DAT, JSON, SLHA, TSV, Text, Wolfram`. If a format is not in the list, update Jarvis-HEP-Portal.
- **An action of another format.** `Jarvis validate` reports the invalid action for a built-in format. Use the format table to select a supported action.
- **A `Dump` expression with a name that holds no number.** The point fails with `Dump expression '...' misses parameters: [...]`.
- **A missing SLHA value or file.** The point fails. See [When something is missing](#when-something-is-missing).
- **An incomplete `DAT` table.** The error gives the zero-based row and column of an empty cell, or reports an empty header name.

## Not in this block

- **The commands and the order of the modules** are in [Calculators](calculator.md) and [Commands and the Workflow](workflow.md).
- **The tokens in `path`** are in [Expressions and Tokens](symbol.md).
- **Python functions that read observables directly** are [Operas](operas.md). They need no file.
