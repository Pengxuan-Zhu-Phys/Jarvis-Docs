---
page_type: operations
applies_to: Jarvis-HEP 2.1.5
sources:
  - tex: 34-project-cli
  - cmd: Jarvis project -h
  - cmd: Jarvis project pack -h
  - code: Jarvis-HEP/jarvishep2/cli/project.py
---

# Standalone Projects

A project folder holds all that a scan needs: the cards, the data and the runtime defaults. You start a scan from a working layout, and you send the full folder to a colleague. `Jarvis project` makes a project, packs it into an archive, and gets examples from the official catalog. It also encrypts private projects.

## Start a new project

```bash
Jarvis project create MyScan
cd MyScan
Jarvis run bin/quickstart_bridson_operas.yaml
```

The output of `create`:

```text
[Jarvis] Project scaffold created at: /home/you/MyScan
[Jarvis] Created folders: bin, data, deps
[Jarvis] Try: Jarvis run bin/quickstart_bridson_operas.yaml
```

The new folder:

```text
MyScan/
├── jarvis.project.yaml        # descriptor (project root marker)
├── .jarvis-project.json       # machine marker
├── README.md
├── bin/                       # six quickstart_*.yaml cards
│   └── sampling/              # MultiNest and Dynesty fragments
├── data/                      # points.csv
└── deps/                      # environment_default.yaml (EnvReqs defaults)
```

- The two markers set the project root. `&J/` in a card is this folder. See [Core Concepts](../tutorial/concepts.md#the-project-root).
- Each card in `bin/` reads `deps/environment_default.yaml` through `EnvReqs.Check_default_dependencies`. Thus all cards share one runtime profile.
- The cards in `bin/` are the templates of `Jarvis agent template`. See [The AI Agent Interface](agent.md#get-a-card-that-works).
- `outputs/`, `logs/`, `images/` and `checkpoints/` appear at the first run.

## Pack a project

```bash
Jarvis project pack MyScan
```

The archive goes next to the project folder, with the name `<project>_<profile>_<MMDDHH>_<NN>.tar.gz`. The hour is in UTC. For example: `MyScan_share_103017_01.tar.gz`.

Select the content with one profile:

- `--share` (the default): `bin/`, `data/`, `deps/`, `outputs/`, `images/`, the two markers and `README.md`. No logs, no checkpoints.
- `--repro`: each entry at the top level that is not hidden. This is sufficient to run the project on a different machine.
- `--full`: all files under the project root.

`--share` and `--repro` leave out two parts that each computer makes again:

- `deps/build/`: the libraries that Jarvis-HEP built from `LibDeps`. See [LibDeps](../core/library.md).
- `.jarvis2/` and `.redis/`: the runtime record and the Redis data of each scan.

Each profile also removes common unwanted files: `.git/`, `__pycache__`, tool caches, `.DS_Store`, and files that end in `.pyc`, `.pyo`, `.tmp` or `.lock`.

### What the archive holds

Each file is under the project folder. The folder `.jarvis-pack/` records the pack:

- `manifest.json`: the versions and the counts.
- `checksums.sha256`: the SHA-256 of each file.
- `included_files.txt`: the files in the pack.
- `excluded_files.txt`: each file that was not packed, with the reason, for example `share-dir-filter	logs/a.log`.

If a card uses a sampler that you wrote, the pack always includes its source, in `.jarvis-pack/samplers/`. The receiver must load it with `Jarvis sampler load`. See [Write and Load Your Own Sampler](../samplers/external.md).

### Add your own rules

Add a `pack` block to `jarvis.project.yaml`:

```yaml
pack:
  exclude: [data/raw/]               # each profile
  share:
    exclude: [bin/]                  # this profile only
    include: [bin/quickstart_random.yaml]
```

- Write each path relative to the project root.
- A path that ends in `/` is a directory with all its content. Each other path is one file.
- `exclude` at the top applies to each profile. `exclude` under a profile applies only to that profile.
- `include` under a profile takes a file back from the two `exclude` lists. It cannot add a file that the profile removes, for example `logs/` in `--share`.

### Examine the content before you pack

```bash
cd MyScan
Jarvis project pack . --man
```

`--man` writes only a manifest, `pack_<date>_<NNN>.yaml`, in the current directory. It lists `include`, `exclude` and the archive name in `output`:

```yaml
pack_id: pack_20261031_001
mode: share
output: MyScan_share_103017_01.tar.gz
include:
- .jarvis-project.json
- README.md
- bin/quickstart_random.yaml
exclude:
- bin/sampling/
- deps/build/
- logs/a.log
```

You cannot use `--man` together with `--encrypt`.

Edit the manifest. Then give it to `pack` in place of the project:

```bash
Jarvis project pack MyScan/pack_20261031_001.yaml
```

The archive goes next to the manifest. The line `Archive` of the output gives its path. Keep the manifest as a record of what left the machine.

## Get an example from the catalog

The official catalog is one JSON file in the `Jarvis-Examples` repository.

- `Jarvis project browse`: all entries, with `NAME`, `ACCESS`, `KEY`, `CATEGORY` and `SUMMARY`.
- `Jarvis project info <name>`: one entry, with its entry card.
- `Jarvis project fetch <name>`: download and unpack a project.

The output of `Jarvis project info EggBox`:

```text
SUMMARY       EggBox sampling examples with Calculator and Opera scan cards
              and the DNN and SliceMCMC plugins.
CATEGORY      sampling
ACCESS        public
KEY REQUIRED  no
ENTRYPOINT    bin/Example_Bridson_Opera.yaml
COMPATIBILITY Includes deps/DNN.py and deps/SliceMCMC.py. Only the DNN cards
              require PyTorch (torch >= 2.0).
```

Jarvis-HEP reads the catalog in this order:

1. The remote URL, or `JARVIS_OFFICIAL_LIBRARY_INDEX_URL`.
2. The last copy that it read, in `~/.jarvis/cache/`.
3. A copy in the installation.

Thus `browse` also works without a network, but the list can be old.

## Get a restricted project

An entry with `ACCESS` `restricted` is an encrypted archive, `*.tar.gz.jenc`. You get the key from the owner by a different channel.

```bash
Jarvis project fetch SecretName --key 'YOUR_KEY'
```

To keep the key out of the shell history, set it one time for each shell:

```bash
export JARVIS_PROJECT_FETCH_KEY='YOUR_KEY'
Jarvis project fetch SecretName
```

- `fetch` downloads, decrypts and unpacks in one step.
- Without a key, it stops before the download. It prints the command and the key hint of the catalog.
- A wrong key gives `decrypt failed (wrong key or corrupt archive)`.

## Publish a restricted project

1. Pack and encrypt in one step:

    ```bash
    Jarvis project pack MyPrivate --repro --encrypt --key 'YOUR_KEY'
    ```

    The output is one file, `<archive>.tar.gz.jenc`. No archive without encryption stays on the disk.

    Always write `--encrypt`. With `--key` alone, `pack` stops and writes no archive. To encrypt an archive that exists, use `Jarvis project encrypt <archive>.tar.gz --key 'YOUR_KEY'`.

2. Upload the `.jenc` file.
3. Add the entry to the catalog JSON with `access: restricted` and `requires_key: true`.
4. Send the key in private.

!!! danger "WARNING"
    `Jarvis project encrypt` keeps the archive that you give it. Do not upload the `.tar.gz`. Delete it after you examine the `.jenc` file.

The encryption is AES-256-CBC with PBKDF2, compatible with OpenSSL. It uses `openssl` if it is installed, and the Python package `cryptography` if not. The encryption protects only the content. The names, summaries and URLs of the catalog are public. All users share one key.

!!! warning "CAUTION"
    Keep each key as a password. Do not commit it. To change a key, encrypt the archive again and update the catalog entry.

## Next steps

- [Check a Calculator Module](check.md): test a card of the new project.
- [Scan Outputs](outputs.md): the folders that a run adds to the project.
- [Write and Load Your Own Sampler](../samplers/external.md): load a sampler that came with a pack.
