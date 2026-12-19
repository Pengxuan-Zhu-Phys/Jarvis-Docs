---
page_type: home
applies_to: Jarvis-HEP 2.1.5
sources:
  - cmd: Jarvis --version --json
  - tex: 01-introduction
  - tex: 02-installation
---

# Jarvis-HEP

![Jarvis-HEP](assets/title_docs.png)

<p align="center">
<img alt="arXiv 2604.25557" src="https://img.shields.io/badge/arXiv-2604.25557-yellow?style=plastic&logo=arxiv&logoColor=red">
<img alt="GitHub Release" src="https://img.shields.io/github/v/release/Pengxuan-Zhu-Phys/Jarvis-HEP?style=plastic&logo=github&logoColor=white">
<img alt="PyPI - Version" src="https://img.shields.io/pypi/v/Jarvis-HEP?style=plastic&logo=pypi&logoColor=white">
<img alt="PyPI - License" src="https://img.shields.io/pypi/l/Jarvis-HEP?style=plastic&logo=pypi&logoColor=white">
</p>

Jarvis-HEP is a Python framework for likelihood-based parameter scans in high-energy physics. You write one YAML file, the *task card*. The task card says what to scan. Jarvis-HEP chooses the points, runs your physics programs for each point, scores each point and stores every result.

## The five packages

The command `pip install Jarvis-HEP` installs all five packages. The table lists the versions for this guide. Your installed versions can differ.

| Package | Version | What it gives you |
| --- | --- | --- |
| Jarvis-HEP | 2.1.5 | The scan framework and the `Jarvis` command |
| Jarvis-HEP-Sampler | 1.2.2 | A kit to write your own sampler, and the `jsampler` command |
| Jarvis-Operas | 1.6.1 | Python functions that run inside a scan, and the `jopera` command |
| Jarvis-PLOT | 2.2.1 | Figures from a YAML file, and the `jplot` command |
| Jarvis-HEP-Portal | 1.5.6 | Input and output file formats for external programs, and the `jportal` command |

Run `Jarvis --version` to see your versions. The [plot gallery](jarvisplot/gallery.md) and [research examples](examples/examples.md) identify the versions that produced the figures.

## Start here

1. [Installation](tutorial/Installation.md): install the package and the Redis server program.
2. [Quick Start: Your First Scan](tutorial/Common_workflow.md): run a scan of 20 points in less than ten minutes.
3. [Core Concepts](tutorial/concepts.md): learn the parts of a scan and their names.
4. [Your First Calculator](tutorial/eggbox.md): connect an external program to a scan.
5. [Choosing a Sampler](samplers/index.md): select the method that finds your points.

## Get help

- Each `Jarvis` command prints its help with `-h`. `Jarvis man <topic>` prints the reference for a task-card key.
- [Troubleshooting](reference/troubleshooting.md) lists symptoms, causes and fixes.
- Report a bug on [GitHub](https://github.com/Pengxuan-Zhu-Phys/Jarvis-HEP/issues).
- The PDF manual gives more background. See [Citing Jarvis and the PDF Manual](reference/citing.md).

## License

All Jarvis packages have the [MIT license](https://choosealicense.com/licenses/mit/).
