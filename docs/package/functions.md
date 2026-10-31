---
page_type: catalog
applies_to: Jarvis-Operas 1.5.1
sources:
  - tex: 42b-operas-catalog
  - cmd: jopera namespaces
  - cmd: jopera list
  - cmd: jopera info dmddxn.LZSI2024
---

# Function Catalog

These are the 90 functions that ship with Jarvis-Operas 1.5.1, in nine namespaces. You install and declare nothing to use them. Your installation is the authority: `jopera list` and `jopera info <name>` show what you have.

## Namespaces

| Namespace | Functions | What it gives | Returns | Declared units |
| --- | --- | --- | --- | --- |
| `pdg` | 12 | Particle-data constants | A number | One unit for each constant |
| `stat` | 1 | χ² of a residual vector and a covariance matrix | A number | Result: 1 |
| `math` | 2 | `add` and `identity` | A number or an array | None |
| `helper` | 2 | The EggBox benchmark surface | A number, or a mapping | rad → 1 |
| `dmddxn` | 27 | Exclusion curves for dark matter on nucleons | A number | GeV → cm² |
| `dmddxe` | 20 | Exclusion curves for dark matter on electrons | A number | MeV → cm² |
| `cmb` | 2 | Planck TT: a ΛCDM prediction and its likelihood | A mapping | μK² |
| `interp1` | 4 | Placeholder curves for tests | A number | None |
| `HTs` | 20 | The optional HiggsTools evaluator and its helpers | A mapping | None |

A function that returns a number goes in an expression. A function that returns a mapping can also be the `operator` of an `Operas.Modules` entry. See [Operas in the Task Card](../core/operas.md).

!!! warning "CAUTION"
    An expression does not convert units. Give each function the unit in its contract. Run `jopera info <name>` and read the panel `Unit contract` first. See [Units](units.md).

## pdg: constants

Write a constant without parentheses: `pdg.mh` is the Higgs mass. The values are the PDG 2024 values.

| Name | Value | Unit | What it is |
| --- | --- | --- | --- |
| `pdg.alphaEM` | 7.2973525693e-3 | 1 | Fine-structure constant |
| `pdg.alphaSMZ` | 0.118 | 1 | Strong coupling at the Z pole |
| `pdg.c` | 299792458 | m/s | Speed of light |
| `pdg.GF` | 1.1663787e-5 | GeV⁻² | Fermi constant |
| `pdg.hbarc` | 197.3269804 | MeV·fm | ħc |
| `pdg.me` | 5.1099895e-4 | GeV | Electron mass |
| `pdg.mmu` | 0.1056583755 | GeV | Muon mass |
| `pdg.mtau` | 1.77686 | GeV | Tau mass |
| `pdg.mW` | 80.377 | GeV | W pole mass |
| `pdg.mZ` | 91.1876 | GeV | Z pole mass |
| `pdg.mh` | 125.25 | GeV | Higgs mass |
| `pdg.mt` | 172.57 | GeV | Top-quark pole mass |

Example of a likelihood term:

```yaml
Sampling:
  LogLikelihood:
    - {name: LogL_mh, expression: "LogGauss(mh, pdg.mh, 0.17)"}
```

## stat, math and helper

| Name | Arguments | Result |
| --- | --- | --- |
| `stat.chi2_cov` | `residual`, `cov` | The χ² value rᵀC⁻¹r. It is not a log-likelihood: multiply it by −0.5 in a likelihood term |
| `math.add` | `a`, `b` | a + b, element by element |
| `math.identity` | `x` | `x` without a change |
| `helper.eggbox` | `x`, `y` in rad | z = (sin x cos y + 2)⁵ |
| `helper.eggbox2d` | `x`, `y` in rad | The mapping `{"z": z}`. Use it as an operator |

`stat.chi2_cov` matches lists and arrays by position. A live call:

```bash
jopera call stat.chi2_cov --arg 'residual=[1.0,-0.5]' --arg 'cov=[[2.0,0.1],[0.1,1.0]]'
```

The output is `0.8040201005025125`.

## dmddxn and dmddxe: direct-detection limits

Each function is one published exclusion curve: the 90% C.L. upper limit on the scattering cross section, as a function of the dark-matter mass. The curves come from the DirectDetectionPlots compilation. Each curve is a cubic interpolation in log-log space.

How to read a name: experiment, channel, year.

- In `dmddxn`, the channel is `SI` (spin-independent), `SDp` (spin-dependent, proton) or `SDn` (spin-dependent, neutron).
- In `dmddxe`, the channel is the mediator: `LM` (light) or `HM` (heavy).
- `Combined`, `AllLimits` and the source "envelope" mark a combination of several results.

!!! danger "WARNING"
    The two namespaces use different mass units. `dmddxn` takes the mass in GeV. `dmddxe` takes the mass in MeV. Both give the limit in cm². Multiply a cross section in pb by 1e-36 before you compare it with a limit.

A curve has values only in its mass range. Outside the range, the function gives `nan`:

```bash
jopera call dmddxn.LZSI2024 --kwargs '{"x": 30.0}'
jopera call dmddxn.LZSI2024 --kwargs '{"x": 1.0}'
```

```text
2.3174009372730062e-48
nan
```

!!! danger "WARNING"
    In a likelihood term, `nan` gives `LogL = -inf`. The point stays `Completed`, so no error shows. A scan whose mass range goes past the curve gives those points no weight. Use a curve whose range covers your parameter range.

Example of a hard cut. `sigma_SI` is in cm², `m_chi` is in GeV:

```yaml
Sampling:
  LogLikelihood:
    - name: LogL_dd
      expression: "-1e6 * Heaviside(sigma_SI - dmddxn.LZSI2024(m_chi))"
```

### dmddxn: dark matter on nucleons

| Function | Mass range (GeV) | Source |
| --- | --- | --- |
| `dmddxn.CDMSliteSDn2019` | 1.32 to 18.5 | arXiv:1808.09098 |
| `dmddxn.CDMSSDn2010` | 4.04 to 1e4 | arXiv:0912.3592 |
| `dmddxn.COSINE100SI2018` | 4.96 to 1e4 | journal article |
| `dmddxn.COUPPSDp2012` | 3.98 to 1e4 | arXiv:1204.3094 |
| `dmddxn.CRESSTSDn2022` | 0.161 to 6.01 | arXiv:2207.07640 |
| `dmddxn.CRESSTSDp2022` | 0.162 to 4.67 | arXiv:2207.07640 |
| `dmddxn.CRESSTSI2019` | 0.171 to 9.56 | arXiv:1904.00498 |
| `dmddxn.DarkSide50SI2022` | 1.17 to 10.8 | arXiv:2207.11966 |
| `dmddxn.DEAP3600SI2019` | 23.1 to 9.41e3 | arXiv:1902.04048 |
| `dmddxn.EDELWEISSSI2016` | 4 to 30 | arXiv:1607.03367 |
| `dmddxn.LZSDn2024` | 9.05 to 9.98e3 | arXiv:2410.17036 |
| `dmddxn.LZSDp2024` | 8.89 to 1.02e4 | arXiv:2410.17036 |
| `dmddxn.LZSI2024` | 9.01 to 1e16 | arXiv:2410.17036 |
| `dmddxn.NEWSGSDp2024` | 0.172 to 4.86 | arXiv:2407.12769 |
| `dmddxn.NEWSGSI2017` | 0.504 to 15.1 | arXiv:1706.04934 |
| `dmddxn.PandaXSDn2024` | 4.98 to 9.65e3 | arXiv:2408.00664 |
| `dmddxn.PandaXSDp2024` | 5.47 to 9.67e3 | arXiv:2408.00664 |
| `dmddxn.PandaXSI2024` | 3.16 to 1e7 | envelope |
| `dmddxn.PICASSOSDp2012` | 2.28 to 1.03e3 | arXiv:1202.1240 |
| `dmddxn.PICO60SDp2019` | 2.9 to 1e5 | arXiv:1702.07666 |
| `dmddxn.PICO60SI2019` | 2.76 to 1e5 | arXiv:1702.07666 |
| `dmddxn.XENON1TMigdalSDn2019` | 0.0879 to 1.99 | arXiv:1907.12771 |
| `dmddxn.XENON1TMigdalSI2019` | 0.104 to 4.91 | arXiv:1907.12771 |
| `dmddxn.XENONnTSDn2025` | 0.1 to 1e4 | envelope |
| `dmddxn.XENONnTSDp2025` | 10.1 to 1e4 | arXiv:2502.18005 |
| `dmddxn.XENONnTSDp2025Combined` | 0.1 to 1e4 | envelope |
| `dmddxn.XENONnTSI2025` | 0.1 to 1e4 | envelope |

### dmddxe: dark matter on electrons

| Function | Mass range (MeV) | Source |
| --- | --- | --- |
| `dmddxe.AllLimitsHM2024` | 0.1 to 1e3 | envelope |
| `dmddxe.AllLimitsLM2024` | 0.1 to 1e3 | envelope |
| `dmddxe.CDEXHM2022` | 73.6 to 9.6e3 | arXiv:2206.04128 |
| `dmddxe.CDEXLM2022` | 73.5 to 9.54e3 | arXiv:2206.04128 |
| `dmddxe.CDMSHVeVHM2023` | 0.535 to 958 | arXiv:2302.02372 |
| `dmddxe.CDMSHVeVLM2023` | 0.526 to 1e3 | arXiv:2302.02372 |
| `dmddxe.DAMICMHM2025Combined` | 0.1 to 1e3 | envelope |
| `dmddxe.DAMICMLM2025Combined` | 0.1 to 1e3 | envelope |
| `dmddxe.DarkSide50HM2022` | 13.3 to 966 | arXiv:2207.11968 |
| `dmddxe.DarkSide50LM2022` | 14.4 to 982 | arXiv:2207.11968 |
| `dmddxe.EDELWEISSHM2020` | 0.571 to 97.5 | journal article |
| `dmddxe.EDELWEISSLM2020` | 0.504 to 92.9 | journal article |
| `dmddxe.PandaXHM2021` | 5.03 to 969 | journal article |
| `dmddxe.PandaXLM2021` | 5.1 to 992 | journal article |
| `dmddxe.SENSEIHM2024Combined` | 0.1 to 1e3 | envelope |
| `dmddxe.SENSEILM2024Combined` | 0.1 to 1e3 | envelope |
| `dmddxe.XENON10LM2017` | 5.17 to 1.04e3 | journal article |
| `dmddxe.XENON1THM2019` | 19.6 to 1.01e3 | arXiv:1907.11485 |
| `dmddxe.XENON1TSolarReflectionHM2022` | 0.00101 to 1e3 | journal article |
| `dmddxe.XENON1TSolarReflectionLM2022` | 0.041 to 3.15 | journal article |

## cmb: Planck TT

The two functions return mappings. Use each one as an `Operas.Modules` entry, in a chain:

1. `cmb.tt_cosmopower` predicts the TT power spectrum `model_cl`, in μK², for ΛCDM. Its inputs are `omegabh2`, `omegach2`, `thetaMC`, `tau`, `ns`, `As` and `h`.
2. `cmb.loglike` compares `model_cl` with the bundled Planck TT data. Its output is `loglike`.

```yaml
Operas:
  Modules:
    - name: TT
      operator: cmb.tt_cosmopower
      output:
        - {name: model_cl, entry: model_cl}
    - name: TTlike
      operator: cmb.loglike
      required_modules: [TT]
      output:
        - {name: loglike, entry: loglike}
```

The seven inputs come from the `Variables` with the same names. The grid has 111 multipole bins and does not change. `cmb.loglike` accepts exactly 111 values.

## interp1: placeholder curves

The four `interp1` functions show the four interpolation modes: linear or logarithmic in x and in y. Each one uses four points for x from 1 to 4. Use them only to learn how a curve function works. Do not use them in a physics result.

`jopera interp list` and `jopera interp validate` show the manifest of the shipped curves. Jarvis-Operas compiles the curves into `~/.jarvis-operas/curve-cache/` at the first use. `jopera init` does this before the first use.

## HTs: HiggsTools

`HTs.evaluate` runs the HiggsTools evaluator on a prediction that you give: HiggsBounds limits and HiggsSignals fits. The other 19 functions are helpers for Python code. Jarvis-Operas does not install HiggsTools or its datasets. You need the `higgstools` Python package and local HB and HS dataset directories.

`HTs.evaluate` returns a mapping, so use it as an `Operas.Modules` entry. The keys of the result:

| Key | Meaning |
| --- | --- |
| `status` | `ok`, `invalid_input`, `unavailable` or `evaluation_error`. An excluded point is also `ok` |
| `direct_exclusion` | `allowed`, and the selected limits |
| `signal_measurements` | The `chisq` and the `loglike` of HiggsSignals |
| `provenance`, `warnings`, `errors` | The evaluator and datasets that were used, and the messages |

The evaluator finds the datasets in this order:

1. The arguments `hb_dataset_path` and `hs_dataset_path`.
2. The fields of the observables.
3. The environment variables `HIGGSTOOLS_HBDATASET` and `HIGGSTOOLS_HSDATASET`.
4. `dataset_defaults`.

## Your own functions

A namespace that you load yourself joins this list. See [Use the Jarvis-Operas Registry](jarvis-operas.md#add-your-own-functions).
