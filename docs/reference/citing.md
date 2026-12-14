---
page_type: operations
applies_to: Jarvis-HEP 2.1.5
sources:
  - cmd: Jarvis --refs
  - cmd: Jarvis download-manual -h
  - cmd: Jarvis --version --json
---

# Citing Jarvis and the PDF Manual

Use this page when you publish a result that uses Jarvis-HEP, or when you want the full manual as a PDF file. Jarvis-HEP prints its references, and it downloads the manual of each release.

## Cite Jarvis-HEP and the sampler

1. Print the references:

    ```bash
    Jarvis --refs
    ```

2. Cite the framework, reference [1].
3. Cite the reference of each sampler that your scans used.
4. Write the versions of the packages in the paper or in its data release. See [Record the versions](#record-the-versions).

The references of Jarvis-HEP 2.1.5:

```text
Framework
[1] Jarvis-HEP framework
    Jarvis-HEP: A lightweight Python framework for workflow composition and parameter scans in high-energy physics
    Erdong Guo, Paul Jackson, Jin-Min Yang, Pengxuan Zhu
    arXiv: 2604.25557

Built-in sampler methods
[2] Bridson / AdaptiveBridson
    Fast Poisson Disk Sampling in Arbitrary Dimensions
    Robert Bridson
    DOI: 10.1145/1278780.1278807

[3] MultiNest
    MULTINEST: an efficient and robust Bayesian inference tool for cosmology and particle physics
    F. Feroz, M. P. Hobson, M. Bridges
    arXiv: 0809.3437
    DOI: 10.1111/j.1365-2966.2009.14548.x

[4] Nested sampling
    Nested Sampling for General Bayesian Computation
    John Skilling
    DOI: 10.1214/06-BA127

[5] Dynesty
    dynesty: A Dynamic Nested Sampling Package for Estimating Bayesian Posteriors and Evidences
    Joshua S. Speagle
    arXiv: 1904.02180
    DOI: 10.1093/mnras/staa278

[6] MCMC family
    Equation of State Calculations by Fast Computing Machines
    Nicholas Metropolis et al.
    DOI: 10.1063/1.1699114

[7] MCMC family
    Monte Carlo Sampling Methods Using Markov Chains and Their Applications
    W. K. Hastings
    DOI: 10.1093/biomet/57.1.97

Random, Grid, and CSV are native Jarvis proposal/input strategies; no external sampler citation is required.
```

- `Random`, `Grid` and `CSV` need no sampler reference.
- For `Dynesty`, cite [4] and [5]. For `MultiNest`, cite [3] and [4].
- For an MCMC method, cite [6] and [7].
- For a sampler that you wrote, cite the method that it uses.
- The external tools of your workflow, for example SPheno or MadGraph, have their own references. Cite them too.

## Record the versions

A reader needs the versions to run your scan again. Print them:

```bash
Jarvis --version --json
```

```json
{
  "ok": true,
  "command": "version",
  "name": "Jarvis-HEP",
  "version": "2.1.5",
  "ecosystem": [
    {"name": "Jarvis-HEP", "version": "2.1.5"},
    {"name": "Jarvis-HEP-Sampler", "version": "1.2.2"},
    {"name": "Jarvis-Operas", "version": "1.6.1"},
    {"name": "Jarvis-PLOT", "version": "2.1.17"},
    {"name": "Jarvis-HEP-Portal", "version": "1.5.6"}
  ]
}
```

Save this output next to the outputs of the scan. See [Reproducibility](../advanced/reproducibility.md#the-bundle).

## Get the PDF manual

The PDF manual has each chapter of this site in more detail. Each release of Jarvis-HEP on GitHub has its manual.

```bash
Jarvis download-manual
```

The command writes `Jarvis-HEP-Manual.pdf` in the current directory. The options:

- `--release <tag>`: the release tag or the `X.Y.Z` version. The default is the latest stable release.
- `--output <path>`, `-o <path>`: the file, or an existing directory. The default is `Jarvis-HEP-Manual.pdf`.
- `--force`: replace an existing file after a successful download.
- `--timeout <seconds>`: the time limit of each network operation. The default is 30.
- `--json`: print the result or the error as JSON.
- `--debug`, `-d`: add the traceback to an error.

To get the manual of the release that you use:

```bash
Jarvis download-manual --release 2.1.5 -o manuals/
```

!!! note "NOTE"
    The command needs access to GitHub. On a cluster without internet access, download the manual on another computer and copy it.

## Next steps

- [Reproducibility](../advanced/reproducibility.md): what to keep with a published scan.
- [Command-Line Reference](../core/cli.md): all `Jarvis` commands.
