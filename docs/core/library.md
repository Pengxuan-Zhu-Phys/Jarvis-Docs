---
page_type: reference
applies_to: Jarvis-HEP 2.1.2
sources:
  - tex: 15-libdeps
  - tex: 11-command-system
  - cmd: Jarvis man yaml.LibDeps --json
  - code: Jarvis-HEP/jarvishep2/library.py
  - code: Jarvis-HEP/jarvishep2/command_parser.py
---

# LibDeps

`LibDeps` is the list of the external tools of a card, with their paths. You write the path of a tool one time. All commands then use its name. To move the project to another machine, you change only `LibDeps`.

`LibDeps` gives three things: the path tokens `${LibDeps:<name>}`, a build step for each tool, and registered program names. Jarvis-HEP does all three one time at the start of `Jarvis run` and `Jarvis check`, before Redis and the Workers start.

## Keys

```yaml
LibDeps:
  path: "&J/External"
  make_parallel: 2
  Modules:
    - name: SPheno
      path: "&J/External/SPheno-4.0.5"
    - name: Tool
      installation:
        source: "&J/calc/addone.py"
        path: "&J/External/Tool"
        commands:
          - mkdir Tool
          - cp ${source} ${path}/addone.py
  registered_executables:
    - name: addone
      source: "${LibDeps:Tool}/addone.py"
```

The keys of `LibDeps`:

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `path` | string | the project root | No | The base directory of the tools |
| `make_parallel` | integer | `1` | No | The number of modules of one layer that build at the same time |
| `Modules` | list | `[]` | No | One entry for each tool |
| `registered_executables` | list | `[]` | No | Short program names that become absolute paths in each command |

The keys of one entry in `Modules`:

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `name` | string | none | Yes | The name in `${LibDeps:<name>}` |
| `path` | string | `<LibDeps.path>/<name>` | No | The directory of the tool |
| `source` | string | none | No | The source of the tool |
| `required_modules` | list | `[]` | No | Other `LibDeps` modules that must build first |
| `installation` | mapping | none | No | The build of the tool: `commands`, `path` and `source` |
| `installed` | boolean | none | No | Accepted, but it has no effect. The stamp decides about a new build |

## Path tokens

Each entry in `Modules` gives the token `${LibDeps:<name>}`. Jarvis-HEP finds its value in this order. The first key that is set gives the value:

1. `installation.path`
2. `installation.source`
3. `path`
4. `source`
5. `<LibDeps.path>/<name>`

Two more tokens read the `LibDeps` block itself:

- `${LibDeps:path}`: the base directory `LibDeps.path`, or the project root.
- `${LibDeps:make_parallel}`: the value of `LibDeps.make_parallel`.

The tokens are Phase-1 tokens. They work in each string of the card. See [Expressions and Tokens](symbol.md).

!!! warning "CAUTION"
    Do not use `${LibDeps:path}` in the `path` or `installation.path` of a module. The build uses the correct directory, but `${LibDeps:<name>}` keeps the token in its value. A registered program that uses it stops the run with `Unresolved static token remains after Phase 1`. Write the path with `&J/`, for example `"&J/External/Tool"`.

## Build a tool

A module with `installation` builds the tool from the commands. The first run builds it. The next runs use the same build.

The keys of `installation`:

| Key | Meaning |
| --- | --- |
| `commands` | A command string, or a list of commands. They run one after the other in a shell |
| `path` | The installation directory. The default is the module `path`, then `<LibDeps.path>/<name>` |
| `source` | The archive or directory that the commands read. It is part of the stamp |

In the commands:

- `${path}` is the installation directory, and `${source}` is the source. The other Phase-1 tokens also work.
- The first command runs in `LibDeps.path`.
- A command that is only `cd <dir>` changes the directory for the next string commands.
- An item can also be a mapping with `cmd` and `cwd`.
- Jarvis-HEP makes the parent directory of `installation.path`, not the directory itself. Thus a command such as `mkdir Tool` works.

The modules build in layers from their `required_modules`, in the same way as the calculators. See [Commands and the Workflow](workflow.md#from-modules-to-layers). The log of each module is `logs/<scan>/library-<name>.log`:

```text
$ mkdir Tool
[cwd] /home/you/project/External
$ cp /home/you/project/calc/addone.py /home/you/project/External/Tool/addone.py
[cwd] /home/you/project/External
```

A command that fails stops the run, and the message names this log.

### Use the build again

After a successful build, Jarvis-HEP writes `.jarvis_install_stamp.json` into the installation directory. The stamp holds a fingerprint of the path, the source (with its size and time) and the commands. On the next run, a module with the same fingerprint is not built again. The log of the scan then gives:

```text
LibDeps Tool: reusing installation from /home/you/project/External/Tool
```

If you change a command or the source, the module builds again.

### Build all tools again

Jarvis-HEP keeps the file `<LibDeps.path>/jarvis_install.json`. To build each module again:

1. Open `jarvis_install.json`.
2. Set `"reinstall": true`.
3. Run the scan again.

Each module builds again, and Jarvis-HEP sets the value back to `false`.

### Skip the build

`Jarvis run --skip-library-installation` and `Jarvis check --skip-library-installation` build nothing. Each installation directory must exist. A missing directory stops the run before Redis starts.

!!! note "NOTE"
    The `LibDeps` build runs one time for each run, for the full scan. A tool that two runs at the same time cannot share goes in the `installation` of a calculator with `clone_shadow: true`. See [Calculators](calculator.md#clone_shadow-and-installation).

## registered_executables

A registered name changes a long path into one word. After this registration, `addone` in a command becomes the absolute path of `addone.py`:

```yaml
LibDeps:
  registered_executables:
    - name: addone
      source: "${LibDeps:Tool}/addone.py"
      resolution: direct_path
Calculators:
  Modules:
    - name: StepA
      execution:
        commands:
          - cmd: python3 addone @Sdir/a_in.json @Sdir/a_out.json
```

| Key | Type | Default | Required | Meaning |
| --- | --- | --- | --- | --- |
| `name` | string | none | Yes | The word to replace in commands |
| `source` | string | none | Yes | The file. Phase-1 tokens work. The file must exist after the `LibDeps` build |
| `resolution` | string | `direct_path` | No | `direct_path` writes the absolute path. `symlink` makes a link `<project-root>/deps/registered/<name>` and writes that path |

- Jarvis-HEP replaces the name only as a full word. A longer word, such as `myaddone.py`, does not change.
- If two names overlap, for example `spheno` and `spheno_hp`, the longer name is replaced first.
- Use `symlink` for a tool that finds its files relative to the path that starts it.

!!! tip "TIP"
    Use registered names, not absolute paths or links that you make by hand. Jarvis-HEP checks at load that each file exists. Thus a wrong path stops the run in seconds, not after one hour.

## Failure modes

- **A module without `name`.** `JV2-SCH-001`.
- **An unknown name in a token, for example `${LibDeps:SPHENO}`.** `Jarvis validate` accepts it. The run stops at the start with `Unknown LibDeps reference '${LibDeps:SPHENO}'`. Run `Jarvis check` before a production run to find this error.
- **`${LibDeps:path}` in a module path.** The run stops with `Unresolved static token remains after Phase 1`. Write the path with `&J/`.
- **An unknown name in `required_modules`, two modules with the same name, or a cycle.** The run stops before the first build.
- **A build command fails.** The run stops. Read `logs/<scan>/library-<name>.log`.
- **The file of a registered name does not exist.** The run stops with `FileNotFoundError` before a Worker starts.
- **An unquoted `&J/` path.** YAML reads `&J` as an anchor, and `Jarvis run` stops. Quote each string that starts with `&`.

## Not in this block

- **The commands that run for each point** are in [Calculators](calculator.md).
- **The CERN ROOT prefix, `@{ROOT path}`,** comes from `EnvReqs.CERN_ROOT`. See [EnvReqs](environment.md).
- **The other tokens** are in [Expressions and Tokens](symbol.md).
