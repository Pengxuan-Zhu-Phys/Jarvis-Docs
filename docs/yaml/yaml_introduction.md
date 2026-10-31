---
page_type: tutorial
applies_to: Jarvis-HEP 2.1.2
sources:
  - tex: 05-task-yaml
  - cmd: Jarvis validate -h
  - code: Jarvis-HEP/jarvishep2/cardload/yaml_loader.py
  - code: Jarvis-HEP/jarvishep2/cardload/task_config.py
---

# YAML Primer

This page is for a user who has not written YAML before. A task card is a YAML file, so you must read and write YAML to use Jarvis-HEP. At the end, you can write mappings, lists and values, and you can find the five common mistakes. The work takes about 20 minutes.

YAML is a text format for data. Indentation shows the structure. Jarvis-HEP reads each task card with a safe YAML loader (a PyYAML `SafeLoader` that also rejects duplicate keys).

## Before you start

- Use a text editor that inserts spaces when you press the Tab key. YAML does not accept tab characters for indentation.
- Jarvis-HEP is installed, so you can check a file:

    ```bash
    Jarvis validate -h
    ```

## Write a mapping

A *mapping* is a set of `key: value` pairs. Put one space after the colon.

1. Write a mapping with one key:

    ```yaml
    Scan:
      name: quickstart
    ```

2. Indent a child key with spaces. Use the same number of spaces for all keys at the same level. Two spaces is the convention in Jarvis-HEP cards.

`Scan` is a key whose value is another mapping. `name` is a key in that mapping. In Python, this file is `{"Scan": {"name": "quickstart"}}`.

## Write a list

A *list* has one item on each line. Each item starts with `-` and a space.

1. Write a list of mappings. Each item has its own keys:

    ```yaml
    Variables:
      - name: x
        distribution: {type: Flat, parameters: {min: 0.0, max: 1.0}}
      - name: y
        distribution: {type: Flat, parameters: {min: 0.0, max: 1.0}}
    ```

2. Indent the keys of an item to the column of the first key after `-`.

The text in braces `{ }` is a *flow mapping*: a mapping on one line. `{min: 0.0, max: 1.0}` is the same as two indented lines. A flow list uses brackets: `[x, y]`.

## Write values

YAML gives each value a type:

```yaml
count: 20          # integer
ratio: 0.5         # float
enabled: true      # boolean
label: first scan  # string
version: "1.0"     # string, because of the quotes
empty: {}          # empty mapping
```

A `#` starts a comment. YAML ignores the rest of the line.

## Quote special text

Some characters have a special meaning at the start of a YAML value. Put the value in double quotes if it starts with `&`, `@`, `*`, `!`, `%`, `{`, `[` or a quote.

These values in a task card need quotes:

```yaml
path: "&J/deps/EggBox"          # & starts a YAML anchor
input: "@Sdir/input.json"       # @ is reserved in YAML
expression: "LogGauss(z, 100, 10)"
```

Also quote a value that contains `: ` or ` #`. Quotes do no harm on other strings, so quote each expression.

## Find mistakes

Run `Jarvis validate` after each change. It reads the card and reports problems. It does not start a scan.

```bash
Jarvis validate quickstart.yaml
```

These are the common mistakes and the codes that `Jarvis validate` reports:

| Mistake | Example | Code |
| --- | --- | --- |
| A tab character in the indentation | `<Tab>seed: 7` | `JV2-YAML-001` |
| No space after the colon | `Method:Random` | `JV2-YAML-001` |
| The same key two times in one mapping | two `name:` lines under `Scan` | `JV2-YAML-003` |
| A curly quote or other non-ASCII character | `“z”` copied from a chat window | `JV2-ENC-001` |
| A word that YAML reads as a boolean | `name: yes` | `JV2-SCH-001` |

!!! danger "WARNING"
    Quote the words `yes`, `no`, `on` and `off` when you mean text. YAML reads them as `true` or `false`. If the key accepts a boolean, the card is valid and the value is wrong.

## Reuse a block

An *anchor* `&name` marks a value. An *alias* `*name` repeats it. This fragment gives `y` the same distribution as `x`:

```yaml
Variables:
  - name: x
    distribution: &unit {type: Flat, parameters: {min: 0.0, max: 1.0}}
  - name: y
    distribution: *unit
```

A YAML merge key `<<: *name` copies a mapping. A key that you write next to the merge replaces the copied key.

## What happened

You wrote the three YAML structures that a task card uses: mappings, lists and values. Jarvis-HEP loads a card in five layers: parse, character check, defaults, schema and contracts. The first failing layer tells you the kind of fix. A `JV2-YAML-*` code is a syntax problem. A `JV2-SCH-*` code is a wrong key or type.

## Next steps

- [Quick Start: Your First Scan](../tutorial/Common_workflow.md) runs a complete card.
- [The Task Card](../core/yaml_overview.md) lists the root keys of a card.
- [Validate a Task Card](../core/validation.md) explains the validation report and its codes.
