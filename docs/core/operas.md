---
page_type: reference
applies_to: Jarvis-HEP 2.1.5
sources:
  - tex: 14-operas
  - cmd: Jarvis man operas
  - cmd: jopera -h
  - code: Jarvis-HEP/jarvishep2/runtime/worker.py
---

# Operas in the Task Card

An opera is a Python function that the Worker calls directly, for each point. It has no subprocess, no input file and no working directory. Use an opera for a small, fast step: an interpolation, a surrogate model, a formula, or a step between two calculators. Use a [calculator](calculator.md) for an external program.

Each entry in `Operas.Modules` is one step. Its inputs are the observables of the point. Its outputs become new observables.

## Keys

This entry is from a live run. The function `ring` is in the file `myops.py`:

```python
def ring(x, y, shift=0.0, **kw):
    r = (x * x + y * y) ** 0.5
    return {"res": {"r": r, "rs": r + shift}, "extra": 1.0}
```

```yaml
Operas:
  Modules:
    - name: Ring
      operator: myops.ring
      call_mode: call
      timeout_sec: 30
      kwargs: {shift: 0.5}
      input:
        - {name: y, expression: "2*y"}
      output:
        - {name: rs, entry: res.rs}
```

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `name` | string | none | Yes | The name of the step in the execution plan |
| `operator` | string | none | Yes | The function: a Python dotted path, or a name in the Jarvis-Operas registry |
| `call_mode` | `call` or `acall` | `call` | No | `acall` is for an `async def` function |
| `timeout_sec` | number > 0 | none | No | The time limit of one call, in seconds |
| `kwargs` | mapping | `{}` | No | Fixed keyword arguments |
| `input` | list | none | No | Values to add to the arguments. Each entry is `{name, expression}` or `{name, entry}` |
| `output` | list | `[]` | No | The values to keep. Each entry is `{name, entry}` |
| `required_modules` | list | `[]` | No | Modules that must run first, in addition to the modules that Jarvis-HEP finds from `input` and `selection`. Operas, calculators and `LibDeps` modules are valid |
| `selection` | expression | none | No | If it is false for a point, the step does not run for that point |
| `unit_policy` | `canonical` or `strict` | none | No | Makes the step a unit module. See [Units](../package/units.md) |

!!! warning "CAUTION"
    The time limit of an opera is `timeout_sec`. The time limit of a calculator is `timeout`. Each block refuses the other name with `JV2-SCH-001`, for example `Additional properties are not allowed ('timeout' was unexpected)`.

## Find the function

Each Worker finds the function one time, when it starts. It tries two ways, in this order:

1. A Python dotted path, for example `mypackage.models.evaluate`.
2. A name in the Jarvis-Operas registry, for example `helper.eggbox2d`. See [Function Catalog](../package/functions.md).

`Jarvis validate` does not import the function. If a Worker does not find it, the run stops before the first point, with exit code 1:

```text
Run failed: Worker 0 initialization failed: ValueError: Cannot resolve Operas operator 'myops.ring': No module named 'myops'. Not found in Jarvis-Operas registry either. Use a registered name (e.g. helper.eggbox2d) or a Python dotted path.
```

!!! warning "CAUTION"
    A Python file next to the card is not on the import path of the Workers. The run above failed for this reason. Do one of these:

    - Set `PYTHONPATH` to the directory of the file before `Jarvis run`.
    - Install your code as a package.
    - Load the file into the registry with `Jarvis operas load`. See [Jarvis-Operas](../package/jarvis-operas.md).

## Inputs and outputs

The Worker calls the function with keyword arguments:

- Each observable of the point: the parameters, the calculator outputs and `uuid`.
- The names in `input`. A name that is already an observable gets the new value. In the example, the function gets 2 × `y`. The observable `y` of the point does not change.
- The `kwargs`.
- A `logger`.

A function that names its parameters gets only those parameters. If a required parameter has no value, the point fails with `TypeError`. A function with `**kw` gets all values, and also `observables`, the full mapping.

!!! danger "WARNING"
    List each calculator or opera output that the function reads in `input`. Jarvis-HEP finds the order of the modules from `input` and `selection`, not from the parameters of the Python function. If `input` names only `x` and the function also reads `chi2`, the opera can run before the module that writes `chi2`.

The `input` list does not limit the arguments. It only adds names. Each entry has one of two forms:

- `{name, expression}`: a value from an expression. See [Expressions and Tokens](symbol.md).
- `{name, entry}`: a copy of an observable at a dotted path, with a new name.

A plain string, such as `- x`, is not an entry. It gives `JV2-SCH-001` with `'x' is not of type 'object'`.

The function must return a mapping. Each entry in `output` copies one value, at a dotted path of the mapping, to an observable. In the example, `rs` is kept. `res.r` and `extra` are not in `output`, so they are dropped.

!!! danger "WARNING"
    An opera without `output` keeps nothing. Each name that a later step needs is then missing, and each point fails. In a live run without `output`, each point had `LogL = -inf` and the status `Failed`. If an opera "runs but gives nothing", add `output` first.

A function that returns a number, not a mapping, fails each point. The log of the Worker gives:

```text
Operas call failed:
   module   -> Ring
   operator -> myops.bare
   error    -> TypeError: Operas module 'Ring' requires dict output, got <class 'float'>
```

Call a function that returns a number in an expression, not as an opera.

An `input` or `output` entry can also have a `unit`, for example `{name: x, entry: x_deg, unit: deg}`. One `unit` key or a `unit_policy` makes the step a unit module. See [Units](../package/units.md).

## acall and timeout_sec

`call_mode: acall` is for an `async def` function. The Worker waits for it on its own event loop.

`timeout_sec` is the time limit of one call. At the limit, the point fails. But Jarvis-HEP cannot stop the Python code, because a thread cannot stop safely. A function that hangs keeps its thread. If a step can wait for an external resource, give it its own time limit, or make it a calculator. A calculator timeout stops the full process group.

## Opera or calculator

| | Opera | Calculator |
| --- | --- | --- |
| Runs as | A Python call in the Worker | An external process |
| Time for each point | Microseconds to milliseconds | Seconds to minutes |
| Isolation | None. It shares the Worker process | The point directory, or `clone_shadow` |
| Limit on runs at the same time | None. One after the other in each point | `Calculators.Pools` |
| The timeout stops the code | No | Yes |
| Files | None | Input and output files |

Operas and calculators share the same layers. An opera runs after the modules that write its inputs. A calculator can use an opera output in the same way. An opera without an `input` list runs after the calculators, unless a later module needs its output. See [Commands and the Workflow](workflow.md#the-plan-of-each-point).

## Failure modes

- **An unknown `call_mode`.** `JV2-SCH-001` and `JV2-OPR-001`, for example `'acal' invalid; expected one of: call, acall`.
- **`timeout` in place of `timeout_sec`.** `JV2-SCH-001` with `'timeout' was unexpected`.
- **A plain string in `input`.** `JV2-SCH-001` with `'x' is not of type 'object'`.
- **An unknown name in `required_modules`, a cycle, or one name from two modules.** `JV2-MOD-010`. See [Commands and the Workflow](workflow.md#from-modules-to-layers).
- **The Worker does not find the function.** The run stops with `Cannot resolve Operas operator`. Set `PYTHONPATH`, install the package, or load the file.
- **The function does not return a mapping.** Each point fails with `requires dict output`.
- **No `output`, or a wrong `entry`.** The value is missing. Each expression that needs it fails the point.
- **A required parameter has no value.** The point fails with `TypeError`. If another module writes the value, add it to `input`.

## Not in this block

- **External programs** are [Calculators](calculator.md).
- **Functions in expressions,** for example `LogGauss`, are in [Expressions and Tokens](symbol.md) and the [Function Catalog](../package/functions.md).
- **The `jopera` command and the registry** are on [Jarvis-Operas](../package/jarvis-operas.md).
- **Units** are on [Units](../package/units.md).
