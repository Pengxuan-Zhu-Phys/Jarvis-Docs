---
page_type: reference
applies_to: Jarvis-HEP 2.1.5
sources:
  - tex: 42c-operas-units
  - cmd: Jarvis man operas
  - cmd: jopera call -h
  - code: Jarvis-Operas/jarvis_operas/units.py
---

# Units

A wrong unit gives no error. It gives a number that is wrong by a factor of 1000, or by 36 orders of magnitude. The expression `dmddxn.LZSI2024(m_chi)` does not show that the curve takes GeV and gives cm².

Jarvis-Operas writes the units of a function in a unit contract. Use the contract in three places: in an opera module of the task card, in `jopera call`, and in your own functions. An expression does not use the contract. Nothing converts a value in an expression.

## Keys

The contract of a function gives a unit, a shape and `nullable` for each input and each output. `jopera info` shows it:

```bash
jopera info pdg.mZ
```

```text
Unit contract 1.0
  SCOPE     PARAMETER / PATH      UNIT          SHAPE               NULLABLE
  output    "" (root)             GeV           scalar              false
```

The output path `""` is the full result. For a function that returns a mapping, the path names a field and starts with a slash, for example `/z`.

To make an opera module a unit module, add one of these keys:

| Key | Where | Type | Default | Meaning |
| --- | --- | --- | --- | --- |
| `unit` | An entry of `input` | string | none | The unit of the value that the entry reads. Jarvis-HEP converts it to the unit of the contract before the call |
| `unit` | An entry of `output` | string | the unit of the contract | The unit in which Jarvis-HEP keeps the value |
| `unit_policy` | The module | `canonical` or `strict` | `canonical` | What to do with an input that has no known unit |

A module without these keys works as [Operas in the Task Card](../core/operas.md) tells.

## A unit module

`helper.eggbox2d` takes `x` and `y` in rad. This module gives it two variables in degrees:

```yaml
Operas:
  Modules:
    - name: EggBox
      operator: helper.eggbox2d
      unit_policy: strict
      input:
        - {name: x, entry: x_deg, unit: deg}
        - {name: y, entry: y_deg, unit: deg}
      output:
        - {name: z, entry: z}
```

In a live run, each value of `z` was equal to the EggBox value of the angles in rad.

- The unit that the function expects comes only from its contract. Jarvis-HEP does not read a unit from a name: `x_deg` is only a name.
- Write the dimensionless unit as the string `"1"`, in quotes. A bare `1` is a number and gives `JV2-SCH-001`.
- Units are case-sensitive. Write `GeV`, not `gev`.

### The two policies

The policies are different only for an input that has no `unit` and no unit from an earlier unit module.

- `canonical`: Jarvis-HEP uses the unit of the contract. The audit gives the origin `assumed_canonical`.
- `strict`: the point fails. A live run with one input without `unit` gave:

```text
JV2-UNIT-003 $.Operas.Modules[0].input[1]: helper.eggbox2d: [missing_unit] A confirmed source unit is required for 'y'.
```

A parameter that keeps its Python default is canonical in both policies. `unit_policy` has no relation to `Jarvis validate --strict`.

### Rules for entries

In a unit module:

- An `entry` is a dotted path, or a JSON Pointer that starts with a slash, for example `/spectrum/mh`. In a pointer, write `~0` for `~` and `~1` for `/`.
- The `entry` of an output defaults to the name of the output. `entry: ""` keeps the full result of the function.
- An output has an `entry`, never an `expression`.
- An input has an `entry` or an `expression`, not both. An `expression` has no known unit. With `strict`, give it a `unit`.
- A name cannot be in `input` and in `kwargs` together.

The function must still return a mapping. A curve that returns a number, such as `dmddxn.LZSI2024`, cannot be a unit module. Use it in an expression, with the factor. See [Expressions: write the factor](#expressions-write-the-factor).

### What each point keeps

Each record in `DATABASE/` gets the field `_jarvis_units`. It is also a JSON column of `samples.csv`. It holds:

- The unit of each kept value, for example `{"/z": "1"}`.
- One entry for each unit call: the module, the operator, the policy and the audit of each factor.

The log of the point has one line for each call, which starts with `Operas unit projection:`.

A later unit module that reads a kept value uses its recorded unit. All other steps see a plain number in the kept unit: a module without units, a calculator, a selection and a likelihood.

## When Jarvis-HEP checks units

1. `Jarvis validate` examines the structure only. It does not import the function. An unknown symbol gives `JV2-UNIT-001`, for example `[unknown_unit] Unit symbol 'degree' is not registered`. Each unit module also gets the note `Unit structure checked; operator metadata and availability require run/check preflight.`
2. `Jarvis run` and `Jarvis check` examine each contract before Redis and the Workers start. The operator must be in the registry with a contract. A failure stops the command with exit code 2.
3. In each point, a conversion that fails makes the point fail with `JV2-UNIT-003`. The scan continues.

A Python path to a function without a contract stops `Jarvis run` with exit code 2:

```text
JV2-UNIT-002 $.Operas.Modules[0]: ... myops.ring: Operator 'myops.ring' was not found. [contract_missing]
```

## Resume a scan with units

A scan with a unit module resumes as each other scan, with each built-in method. First, Jarvis-HEP makes sure that the units did not change.

`Jarvis run` writes `DATABASE/unit_execution.json`. It is a fingerprint of the full `Operas` block, the contracts and the version of Jarvis-Operas. The checkpoint and each record in `DATABASE/` hold the same fingerprint. Before a resume, Jarvis-HEP compares all of them. A difference stops the run with exit code 2:

```text
JV2-UNIT-004 $.Operas: unit policy, bindings, contract, JO version or activation changed; this scan cannot resume. Use a new scan name, or move its DATABASE directory away and start fresh
```

A small change is sufficient: a change to a module without units, an upgrade of Jarvis-Operas, or a new `unit`. The first part of the message gives the reason. To continue, do one of these:

- Give the scan a new `Scan.name`.
- Move `outputs/<scan>/DATABASE/` to a different location and delete `checkpoints/<scan>/`. Then run the card again without `--resume`. The scan starts again with the same name.

!!! warning "CAUTION"
    Do not delete only the checkpoint. The new run then adds its records to the old `DATABASE/`. The two sets of records have different fingerprints, so the new run cannot resume.

## Expressions: write the factor

An expression, a selection and a likelihood see only numbers. A function in an expression gets the number that you write, and gives its result in the unit of its contract. Write the factor in the card:

```yaml
Sampling:
  LogLikelihood:
    # sigma_pb in pb; the curve gives cm^2; 1 pb = 1e-36 cm^2
    - name: LogL_dd
      expression: "-1e6 * Heaviside(1e-36 * sigma_pb - dmddxn.LZSI2024(m_chi))"
```

!!! danger "WARNING"
    Without the factor, the comparison is wrong by 36 orders of magnitude. The scan runs with no error, and it excludes each point. A mass in GeV in a `dmddxe` curve is 1000 times too large. Get each factor from `jopera call`, and write it in the card with a comment.

## Convert with jopera call

These options of `jopera call` and `jopera acall` use the contract. Each value is a JSON object:

- `--input-units '{"x": "TeV"}'`: the unit of the value that you give.
- `--output-units '{"": "pb"}'`: the unit that you want for the result. Use `""` for the full result, `/z` for a field.
- `--source-units '{...}'`: a unit from a trusted record. It must agree with `--input-units`.
- `--strict-units`: refuse the call if an input with a contract has no unit.
- `--unit-audit`: show the audit without a conversion.

The LZ limit at 30 GeV, in pb:

```bash
jopera call dmddxn.LZSI2024 --arg x=30 --output-units '{"": "pb"}' --json
```

```text
{
  "canonical_result": 2.3174009372730062e-48,
  "normalized_inputs": {"x": 30},
  "values": {"": 2.3174009372730063e-12},
  "units": {"": "pb"},
  "audit": [
    {"field": "x", "kind": "input", "source_unit": "GeV", "target_unit": "GeV",
     "factor": 1.0, "origin": "assumed_canonical", "contract_version": "1.0"},
    {"field": "", "kind": "output", "source_unit": "cm^2", "target_unit": "pb",
     "factor": 1e+36, "origin": "contract", "contract_version": "1.0"}
  ]
}
```

- `canonical_result` is the result of the function, without a change.
- `values` and `units` are the converted result.
- Each `factor` in `audit` is a number to write in a card. Here, cm² to pb is 1e36, so pb to cm² is 1e-36.
- `origin` tells how the unit is known: `assumed_canonical` (you gave none), `declared` (you gave it) or `contract` (an output).

The input and the output convert independently. With `--arg x=0.03 --input-units '{"x": "TeV"}'`, the input factor is 1000 with the origin `declared`.

## The unit symbols

Jarvis-Operas has 37 unit symbols. A conversion multiplies by a fixed factor in one dimension. A conversion between two dimensions is refused.

| Dimension | Symbols | Canonical |
| --- | --- | --- |
| Energy, mass, width | `eV`, `keV`, `MeV`, `GeV`, `TeV` | `GeV` |
| Cross section, area | `b`, `mb`, `ub`, `nb`, `pb`, `fb`, `m^2`, `cm^2`, `mm^2` | `pb` |
| Length | `m`, `cm`, `mm`, `um`, `fm` | `mm` |
| Angle | `rad`, `deg` | `rad` |
| Dimensionless | `1` | `1` |
| Energy squared | `eV^2`, `keV^2`, `MeV^2`, `GeV^2`, `TeV^2` | `GeV^2` |
| Inverse energy squared | `eV^-2`, `keV^-2`, `MeV^-2`, `GeV^-2`, `TeV^-2` | `GeV^-2` |
| Energy × length | `MeV·fm` (also `MeV*fm`) | `MeV·fm` |
| Speed | `m/s` | `m/s` |
| CMB temperature squared | `K^2`, `mK^2`, `uK^2` | `K^2` |

- Angle and dimensionless are two dimensions. A value in rad is not a plain number for the contract.
- A conversion that needs physics, for example natural units, is a function that you write. It is not a unit option.
- A value can be a number, an array or a list. A boolean, a complex number, a string or `nan` is refused.

## Units for your own function

Add `unit_contract` to the decorator:

```python
@oper(
    "Collab2025",
    summary="Collaboration 2025 sigma_SI upper limit.",
    unit_contract={
        "version": "1.0",
        "inputs": {"m_chi": {"unit": "GeV", "shape": "scalar"}},
        "outputs": {"": {"unit": "cm^2", "shape": "scalar"}},
    },
)
def collab2025(m_chi):
    ...
```

- `"version": "1.0"` is required. `inputs` and `outputs` are optional.
- An input key is a parameter of the function. An output key is a path.
- The default `shape` is `scalar_or_array`. The default `nullable` is `false`.

Jarvis-Operas examines the contract when it loads the file. An error stops the load:

```text
jopera error: Failed to load operators from '.../my_limits.py': [unknown_unit] Unit symbol 'cm2' is not registered.
```

After the load, each option of `jopera call` works on the function. The function itself always gets GeV and gives cm². The conversion occurs outside it. A unit option on a function without a contract fails with `contract_missing`.

## Failure modes

The codes of a task card:

| Code | Where | Meaning |
| --- | --- | --- |
| `JV2-UNIT-001` | validate, run preflight | A wrong binding or an unknown symbol |
| `JV2-UNIT-002` | run preflight | Jarvis-Operas is too old for units, or the operator has no usable contract |
| `JV2-UNIT-003` | A point | A conversion of this call failed. The point fails |
| `JV2-UNIT-004` | run, before a resume | The unit fingerprint changed, or it does not agree with the checkpoint or with the records |
| `JV2-UNIT-005` | validate, a point | A variable, observable or output has the reserved name `_jarvis_units` |

The code in brackets after the message comes from Jarvis-Operas. `jopera call` with units gives the same code and exit code 1:

| Code | Meaning |
| --- | --- |
| `missing_unit` | Strict mode, and an input has no known unit |
| `dimension_mismatch` | The two units measure different things, for example `Cannot convert 'cm^2' to 'GeV'` |
| `unknown_unit` | The symbol is not in the list, for example `gev` |
| `non_finite` | `nan` or infinity in a value to convert. A curve outside its range gives this |
| `unsupported_unit` | A compound unit that is not in the list |
| `source_conflict` | A given unit is different from the recorded unit |
| `type_error` | Not a real number or array |
| `shape_mismatch` | The value does not have the declared shape |
| `contract_missing` | Units were requested for a function without a contract |
| `invalid_contract` | The contract has an error |
| `output_path_missing` | A declared output path is not in the result |
| `unsupported_backend` | The backend does not support units |

!!! danger "WARNING"
    `non_finite` from a limit curve is not a limit of zero. Treat each of these codes as a failure.

## Not in this block

- **The other keys of an opera module** are in [Operas in the Task Card](../core/operas.md).
- **The unit of each shipped function** is in the [Function Catalog](functions.md).
- **Unit calls from Python** (`call_units` and `prepare` on the registry) are in the [Jarvis-Operas README](https://github.com/Pengxuan-Zhu-Phys/Jarvis-Operas/blob/main/README.md).
