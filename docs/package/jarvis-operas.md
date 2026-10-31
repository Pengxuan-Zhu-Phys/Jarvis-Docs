---
page_type: operations
applies_to: Jarvis-Operas 1.5.1
sources:
  - tex: 42-jarvis-operas
  - cmd: jopera -h
  - cmd: jopera help
  - code: Jarvis-Operas/jarvis_operas/persistence.py
  - code: Jarvis-Operas/jarvis_operas/namespace_policy.py
---

# Use the Jarvis-Operas Registry

Jarvis-Operas is a registry of Python functions. Each function has a full name, `<namespace>.<name>`, for example `math.add`. A task card uses these names in `Operas.Modules` and in expressions. Jarvis-HEP, Jarvis-PLOT and the `jopera` command read the same registry.

Use this page to find a function, to call it by hand, and to add your own functions. `Jarvis operas <command>` is the same command as `jopera <command>`.

## Find a function

The registry has namespaces. Each namespace holds a group of functions. To see the namespaces:

```bash
jopera namespaces
```

The output from a live run, shortened:

```text
NAMESPACE   FUNCTIONS  DESCRIPTION
HTs                20  Optional HiggsTools evaluator
dmddxn             27  Dark-matter–nucleon direct-detection experimental upper-limit curves
helper              2  HEP scan helper functions
math                2  Numeric helper functions
pdg                12  PDG particle-data constants (namespace.constant form)
stat                1  Statistical functions
```

The commands to look deeper:

- `jopera list`: all functions.
- `jopera list --namespace math`: the functions of one namespace.
- `jopera info math.add`: the signature, the description and the unit notes of one function.
- `jopera help`: examples of each command.

The [Function Catalog](functions.md) gives the shipped namespaces.

## Call a function by hand

Call a function before you use it in a card. Then you know its arguments and its result.

```bash
jopera call math.add --kwargs '{"a": 1, "b": 2}'
```

The options of `jopera call`:

- `--kwargs '<json>'`: all arguments as one JSON object.
- `--arg name=value`: one argument. Use it one time for each argument. The value is read as JSON when possible.
- `--json`: the output in JSON.
- `--user-ops <file>`: load a Python file for this call only.

`jopera acall` has the same options. It calls the function through the event loop.

A missing argument stops the call with the name of the argument:

```text
jopera error: Operator 'my_shapes.Ring' failed on backend='numpy': ring() missing 1 required positional argument: 'y'
```

## Add your own functions

A Python file next to the card is not on the import path of the Workers. Load the file into the registry one time. Then each Worker finds your function by its name.

1. Write the file. Mark each function with `@oper("<name>")`:

    ```python
    """my_shapes.py"""
    from jarvis_operas import oper


    @oper("Ring")
    def ring(x, y, shift=0.0, **kw):
        r = (x * x + y * y) ** 0.5
        return {"res": {"r": r, "rs": r + shift}}


    @oper("Radius")
    def radius(x, y):
        return float((x * x + y * y) ** 0.5)
    ```

2. Load the file:

    ```bash
    jopera load my_shapes.py
    ```

    The output gives the full names:

    ```text
    [
      "my_shapes.Radius",
      "my_shapes.Ring"
    ]
    ```

3. Call one function to make sure that it works:

    ```bash
    jopera call my_shapes.Radius --arg x=3 --arg y=4
    ```

    The output is `5.0`.

4. Use the full name in the card, for example `operator: my_shapes.Ring`. See [Operas in the Task Card](../core/operas.md).

A live scan with `operator: my_shapes.Ring` completed each point without `PYTHONPATH`.

A file can also give its functions without the decorator. Put a mapping `__JARVIS_OPERAS__ = {"<name>": <function>}` at the end of the file.

!!! tip "TIP"
    Keep each function pure: the same inputs give the same result. Load large data files in the function at the first call, not at import. Then each Worker starts fast.

### The namespace

The namespace is the name of the file, without `.py`. To use a different namespace, add `--namespace <name>`.

These namespaces are protected: `math`, `stat`, `helper`, `cmb`, `HTs`, `pdg`, `interp`, `core`, `user`, and each shipped interpolation namespace. A file with a protected name does not load:

```text
jopera error: Failed to load operators from '.../pdg.py': namespace 'pdg' is protected and cannot be used for CLI load namespace override
```

Rename the file, or give `--namespace`.

### After you change the file

The registry keeps its own copy of the file. A change to your file has no effect until you load it again.

!!! warning "CAUTION"
    A new load replaces the full namespace. A function that you remove from the file is also removed from the registry. A card that uses it then stops at the start with `Cannot resolve Operas operator`.

A file with a Python error does not load, and the registry does not change. The message gives the line:

```text
jopera error: Failed to load operators from '.../broken.py': invalid syntax (broken.py, line 1).
```

### Load for one process only

`jopera load <file> --session-only` loads the file and keeps nothing. Use it to test a file. A scan does not see these functions, because each Worker reads the saved registry.

## Where the registry is

By default, the registry is in `~/.jarvis-operas/`:

- `sources.json`: the list of loaded files.
- `overrides.json`: the override rules.
- `user_sources/`: the copies of the loaded files.

To use a different registry, for example for a test, set these variables before each command and before `Jarvis run`:

- `JARVIS_OPERAS_PERSIST_FILE=<dir>/registry.json`: `sources.json` and `overrides.json` go into `<dir>`.
- `JARVIS_OPERAS_USER_SOURCE_DIR=<dir>/user_sources`: the copies of the files go here.

`jopera info <name>` shows the paths in use.

## Commands for curve data

Two commands are for authors of interpolation data, not for scans:

- `jopera init --manifest <file>`: compiles a curve manifest into the local cache.
- `jopera interp list` and `jopera interp validate`: list and examine the interpolation namespaces.

Use `jopera init -h` and `jopera interp -h` for the options.

## Next steps

- [Operas in the Task Card](../core/operas.md): use a function as a step of the workflow.
- [Function Catalog](functions.md): the shipped functions.
- [Units](units.md): unit contracts of functions.
- [Expressions and Tokens](../core/symbol.md): call a function in an expression.
