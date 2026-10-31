# ToyMCMC

## Purpose

ToyMCMC is an alias method that uses the baseline chain-sampling runtime.

## Full `Sampling` Section Keys

- `Sampling.Method` (required): must be `ToyMCMC`.
- `Sampling.Variables` (required for ToyMCMC): this is the shared sampler variable block. See
  [Scan Parameters (Sampler Variables Schema)](../core/variables.md) for its fields,
  distributions, and parameter rules. ToyMCMC adds no variable-specific keys.
- `Sampling.LogLikelihood` (required for ToyMCMC): shared array of `{name, expression}` entries.
  See [LogLikelihood](../core/likelihood.md) for the common entry schema.
- `Sampling.selection` (optional, string)
- `Sampling.Bounds` (required):
  - `num_chains` (integer)
  - `num_iters` (integer)
  - `proposal_scale` (positive number, or a list of one value / one value per chain; all values must be identical)
  - `seed` (optional, non-negative integer)

## Full Skeleton

```yaml
Sampling:
  Method: "ToyMCMC"
  Variables:
    - name: p1
      description: toy parameter
      distribution:
        type: Flat
        parameters:
          min: -5
          max: 5
  LogLikelihood:
    - name: L_total
      expression: "-0.5*(p1/1.5)^2"
  Bounds:
    num_chains: 4
    num_iters: 2000
    proposal_scale: 0.2
```

## Example

```yaml
Sampling:
  Method: "ToyMCMC"
  Variables:
    - name: x
      description: toy variable
      distribution:
        type: Flat
        parameters:
          min: -5
          max: 5
  LogLikelihood:
    - name: L_toy
      expression: "-0.5*(x/1.5)^2"
  Bounds:
    num_chains: 4
    num_iters: 2000
    proposal_scale: 0.2
```
