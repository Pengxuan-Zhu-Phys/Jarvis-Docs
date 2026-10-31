---
page_type: example
applies_to: Jarvis-PLOT 2.1.13
sources:
  - code: Jarvis-Docs/docs/jarvisplot/pub/gm95excess/GM95excess-total.yaml
---

# Example: GM95 Excess

This example shows the figures of a published study of the 95 GeV excesses in the Georgi-Machacek model. Six scenes draw the same profile likelihood maps for six parts of the χ².

The scenes and the figures were made with Jarvis-PLOT 1.x in February 2026. This page keeps them as they were made.

## The publication

Qin Chang, Xiaokang Du and Pengxuan Zhu, "Unified interpretation of 95 GeV di-photon and di-tau Excesses in the Georgi-Machacek Model".

- arXiv: [2509.26155](https://arxiv.org/abs/2509.26155)
- INSPIRE-HEP: [record](https://inspirehep.net/arxiv/2509.26155)
- Contacts:
    - Xiaokang Du, corresponding author ([xkdu@hnas.ac.cn](mailto:xkdu@hnas.ac.cn))
    - Pengxuan Zhu ([pengxuan.zhu@adelaide.edu.au](mailto:pengxuan.zhu@adelaide.edu.au))

## The scene files

The six scenes are on this site. Each scene profiles one χ² column of the scan:

- `total`: `X2tot`, the total χ².
- `total-kappa`: `X2tot` and `X2kappa`.
- `X295`: the χ² of the 95 GeV excesses.
- `X2EW`: the χ² of the electroweak constraints.
- `X2Higgs`: the χ² of the Higgs data.
- `X2kappa`: the χ² of the Higgs coupling modifiers.

<table class="gm95-yaml-table">
  <colgroup>
    <col />
    <col />
  </colgroup>
  <thead>
    <tr><th>Group</th><th>YAML</th></tr>
  </thead>
  <tbody>
    <tr><td>total</td><td><a href="../gm95excess/GM95excess-total.yaml">total.yaml</a></td></tr>
    <tr><td>total-kappa</td><td><a href="../gm95excess/GM95excess-total-kappa.yaml">total-kappa.yaml</a></td></tr>
    <tr><td>X295</td><td><a href="../gm95excess/GM95excess-95.yaml">X295.yaml</a></td></tr>
    <tr><td>X2EW</td><td><a href="../gm95excess/GM95excess-EW.yaml">X2EW.yaml</a></td></tr>
    <tr><td>X2Higgs</td><td><a href="../gm95excess/GM95excess-Higgs.yaml">X2Higgs.yaml</a></td></tr>
    <tr><td>X2kappa</td><td><a href="../gm95excess/GM95excess-kappa.yaml">X2kappa.yaml</a></td></tr>
  </tbody>
</table>

The data of the scan is not on this site. Each `DataSet[].path` is an absolute path on the computer of the authors.

## Run a scene

1. Change `DataSet[].path` to your own data.
2. Check the scene:

    ```bash
    jplot doctor GM95excess-total.yaml
    ```

3. Draw the figures:

    ```bash
    jplot GM95excess-total.yaml
    ```

!!! note "NOTE"
    Jarvis-PLOT 2.1.13 can need changes to these scenes. Correct each key that `jplot doctor` reports. See [Plot Troubleshooting](../faq-troubleshooting.md).

## Figure gallery

The gallery has 72 PNG images. Each observable has two rows of three groups. Click an image to open it at full size.

### BRB0BRBXGamma

<table class="gm95-grid">
  <colgroup><col /><col /><col /></colgroup>
  <thead><tr><th>total</th><th>total-kappa</th><th>X295</th></tr></thead>
  <tbody><tr><td><a class="gm95-imglink" href="../gm95excess/total/BRB0BRBXGamma_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/total/BRB0BRBXGamma_ProfLogL.png" alt="total-BRB0BRBXGamma" /></a></td><td><a class="gm95-imglink" href="../gm95excess/total-kappa/BRB0BRBXGamma_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/total-kappa/BRB0BRBXGamma_ProfLogL.png" alt="BRB0BRBXGamma" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X295/BRB0BRBXGamma_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X295/BRB0BRBXGamma_ProfLogL.png" alt="BRB0BRBXGamma" /></a></td></tr></tbody>
</table>

<table class="gm95-grid">
  <colgroup><col /><col /><col /></colgroup>
  <thead><tr><th>X2EW</th><th>X2Higgs</th><th>X2kappa</th></tr></thead>
  <tbody><tr><td><a class="gm95-imglink" href="../gm95excess/X2EW/BRB0BRBXGamma_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2EW/BRB0BRBXGamma_ProfLogL.png" alt="BRB0BRBXGamma" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X2Higgs/BRB0BRBXGamma_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2Higgs/BRB0BRBXGamma_ProfLogL.png" alt="BRB0BRBXGamma" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X2kappa/BRB0BRBXGamma_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2kappa/BRB0BRBXGamma_ProfLogL.png" alt="BRB0BRBXGamma" /></a></td></tr></tbody>
</table>

### Excess

<table class="gm95-grid">
  <colgroup><col /><col /><col /></colgroup>
  <thead><tr><th>total</th><th>total-kappa</th><th>X295</th></tr></thead>
  <tbody><tr><td><a class="gm95-imglink" href="../gm95excess/total/Excess_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/total/Excess_ProfLogL.png" alt="total-Excess" /></a></td><td><a class="gm95-imglink" href="../gm95excess/total-kappa/Excess_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/total-kappa/Excess_ProfLogL.png" alt="Excess" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X295/Excess_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X295/Excess_ProfLogL.png" alt="Excess" /></a></td></tr></tbody>
</table>

<table class="gm95-grid">
  <colgroup><col /><col /><col /></colgroup>
  <thead><tr><th>X2EW</th><th>X2Higgs</th><th>X2kappa</th></tr></thead>
  <tbody><tr><td><a class="gm95-imglink" href="../gm95excess/X2EW/Excess_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2EW/Excess_ProfLogL.png" alt="Excess" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X2Higgs/Excess_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2Higgs/Excess_ProfLogL.png" alt="Excess" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X2kappa/Excess_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2kappa/Excess_ProfLogL.png" alt="Excess" /></a></td></tr></tbody>
</table>

### Kappa

<table class="gm95-grid">
  <colgroup><col /><col /><col /></colgroup>
  <thead><tr><th>total</th><th>total-kappa</th><th>X295</th></tr></thead>
  <tbody><tr><td><a class="gm95-imglink" href="../gm95excess/total/Kappa_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/total/Kappa_ProfLogL.png" alt="total-Kappa" /></a></td><td><a class="gm95-imglink" href="../gm95excess/total-kappa/Kappa_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/total-kappa/Kappa_ProfLogL.png" alt="Kappa" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X295/Kappa_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X295/Kappa_ProfLogL.png" alt="Kappa" /></a></td></tr></tbody>
</table>

<table class="gm95-grid">
  <colgroup><col /><col /><col /></colgroup>
  <thead><tr><th>X2EW</th><th>X2Higgs</th><th>X2kappa</th></tr></thead>
  <tbody><tr><td><a class="gm95-imglink" href="../gm95excess/X2EW/Kappa_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2EW/Kappa_ProfLogL.png" alt="Kappa" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X2Higgs/Kappa_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2Higgs/Kappa_ProfLogL.png" alt="Kappa" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X2kappa/Kappa_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2kappa/Kappa_ProfLogL.png" alt="Kappa" /></a></td></tr></tbody>
</table>

### ST

<table class="gm95-grid">
  <colgroup><col /><col /><col /></colgroup>
  <thead><tr><th>total</th><th>total-kappa</th><th>X295</th></tr></thead>
  <tbody><tr><td><a class="gm95-imglink" href="../gm95excess/total/ST_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/total/ST_ProfLogL.png" alt="total-ST" /></a></td><td><a class="gm95-imglink" href="../gm95excess/total-kappa/ST_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/total-kappa/ST_ProfLogL.png" alt="ST" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X295/ST_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X295/ST_ProfLogL.png" alt="ST" /></a></td></tr></tbody>
</table>

<table class="gm95-grid">
  <colgroup><col /><col /><col /></colgroup>
  <thead><tr><th>X2EW</th><th>X2Higgs</th><th>X2kappa</th></tr></thead>
  <tbody><tr><td><a class="gm95-imglink" href="../gm95excess/X2EW/ST_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2EW/ST_ProfLogL.png" alt="ST" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X2Higgs/ST_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2Higgs/ST_ProfLogL.png" alt="ST" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X2kappa/ST_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2kappa/ST_ProfLogL.png" alt="ST" /></a></td></tr></tbody>
</table>

### mH5mh3

<table class="gm95-grid">
  <colgroup><col /><col /><col /></colgroup>
  <thead><tr><th>total</th><th>total-kappa</th><th>X295</th></tr></thead>
  <tbody><tr><td><a class="gm95-imglink" href="../gm95excess/total/mH5mh3_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/total/mH5mh3_ProfLogL.png" alt="total-mH5mh3" /></a></td><td><a class="gm95-imglink" href="../gm95excess/total-kappa/mH5mh3_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/total-kappa/mH5mh3_ProfLogL.png" alt="mH5mh3" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X295/mH5mh3_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X295/mH5mh3_ProfLogL.png" alt="mH5mh3" /></a></td></tr></tbody>
</table>

<table class="gm95-grid">
  <colgroup><col /><col /><col /></colgroup>
  <thead><tr><th>X2EW</th><th>X2Higgs</th><th>X2kappa</th></tr></thead>
  <tbody><tr><td><a class="gm95-imglink" href="../gm95excess/X2EW/mH5mh3_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2EW/mH5mh3_ProfLogL.png" alt="mH5mh3" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X2Higgs/mH5mh3_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2Higgs/mH5mh3_ProfLogL.png" alt="mH5mh3" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X2kappa/mH5mh3_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2kappa/mH5mh3_ProfLogL.png" alt="mH5mh3" /></a></td></tr></tbody>
</table>

### mH5sinHxBR

<table class="gm95-grid">
  <colgroup><col /><col /><col /></colgroup>
  <thead><tr><th>total</th><th>total-kappa</th><th>X295</th></tr></thead>
  <tbody><tr><td><a class="gm95-imglink" href="../gm95excess/total/mH5sinHxBR_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/total/mH5sinHxBR_ProfLogL.png" alt="total-mH5sinHxBR" /></a></td><td><a class="gm95-imglink" href="../gm95excess/total-kappa/mH5sinHxBR_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/total-kappa/mH5sinHxBR_ProfLogL.png" alt="mH5sinHxBR" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X295/mH5sinHxBR_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X295/mH5sinHxBR_ProfLogL.png" alt="mH5sinHxBR" /></a></td></tr></tbody>
</table>

<table class="gm95-grid">
  <colgroup><col /><col /><col /></colgroup>
  <thead><tr><th>X2EW</th><th>X2Higgs</th><th>X2kappa</th></tr></thead>
  <tbody><tr><td><a class="gm95-imglink" href="../gm95excess/X2EW/mH5sinHxBR_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2EW/mH5sinHxBR_ProfLogL.png" alt="mH5sinHxBR" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X2Higgs/mH5sinHxBR_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2Higgs/mH5sinHxBR_ProfLogL.png" alt="mH5sinHxBR" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X2kappa/mH5sinHxBR_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2kappa/mH5sinHxBR_ProfLogL.png" alt="mH5sinHxBR" /></a></td></tr></tbody>
</table>

### mHmh

<table class="gm95-grid">
  <colgroup><col /><col /><col /></colgroup>
  <thead><tr><th>total</th><th>total-kappa</th><th>X295</th></tr></thead>
  <tbody><tr>
  <!-- <td><div class="gm95-missing">Missing image</div></td> -->
  <td><a class="gm95-imglink" href="../gm95excess/total/mHmh_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/total/mHmh_ProfLogL.png" alt="mHmh" /></a></td>
  <td><a class="gm95-imglink" href="../gm95excess/total-kappa/mHmh_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/total-kappa/mHmh_ProfLogL.png" alt="mHmh" /></a></td>
  <td><a class="gm95-imglink" href="../gm95excess/X295/mHmh_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X295/mHmh_ProfLogL.png" alt="mHmh" /></a></td>
  </tr></tbody>
</table>

<table class="gm95-grid">
  <colgroup><col /><col /><col /></colgroup>
  <thead><tr><th>X2EW</th><th>X2Higgs</th><th>X2kappa</th></tr></thead>
  <tbody><tr><td><a class="gm95-imglink" href="../gm95excess/X2EW/mHmh_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2EW/mHmh_ProfLogL.png" alt="mHmh" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X2Higgs/mHmh_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2Higgs/mHmh_ProfLogL.png" alt="mHmh" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X2kappa/mHmh_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2kappa/mHmh_ProfLogL.png" alt="mHmh" /></a></td></tr></tbody>
</table>

### pAlphaMHin

<table class="gm95-grid">
  <colgroup><col /><col /><col /></colgroup>
  <thead><tr><th>total</th><th>total-kappa</th><th>X295</th></tr></thead>
  <tbody><tr><td><a class="gm95-imglink" href="../gm95excess/total/pAlphaMHin_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/total/pAlphaMHin_ProfLogL.png" alt="total-pAlphaMHin" /></a></td><td><a class="gm95-imglink" href="../gm95excess/total-kappa/pAlphaMHin_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/total-kappa/pAlphaMHin_ProfLogL.png" alt="pAlphaMHin" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X295/pAlphaMHin_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X295/pAlphaMHin_ProfLogL.png" alt="pAlphaMHin" /></a></td></tr></tbody>
</table>

<table class="gm95-grid">
  <colgroup><col /><col /><col /></colgroup>
  <thead><tr><th>X2EW</th><th>X2Higgs</th><th>X2kappa</th></tr></thead>
  <tbody><tr><td><a class="gm95-imglink" href="../gm95excess/X2EW/pAlphaMHin_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2EW/pAlphaMHin_ProfLogL.png" alt="pAlphaMHin" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X2Higgs/pAlphaMHin_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2Higgs/pAlphaMHin_ProfLogL.png" alt="pAlphaMHin" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X2kappa/pAlphaMHin_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2kappa/pAlphaMHin_ProfLogL.png" alt="pAlphaMHin" /></a></td></tr></tbody>
</table>

### pL2L4

<table class="gm95-grid">
  <colgroup><col /><col /><col /></colgroup>
  <thead><tr><th>total</th><th>total-kappa</th><th>X295</th></tr></thead>
  <tbody><tr><td><a class="gm95-imglink" href="../gm95excess/total/pL2L4_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/total/pL2L4_ProfLogL.png" alt="total-pL2L4" /></a></td><td><a class="gm95-imglink" href="../gm95excess/total-kappa/pL2L4_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/total-kappa/pL2L4_ProfLogL.png" alt="pL2L4" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X295/pL2L4_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X295/pL2L4_ProfLogL.png" alt="pL2L4" /></a></td></tr></tbody>
</table>

<table class="gm95-grid">
  <colgroup><col /><col /><col /></colgroup>
  <thead><tr><th>X2EW</th><th>X2Higgs</th><th>X2kappa</th></tr></thead>
  <tbody><tr><td><a class="gm95-imglink" href="../gm95excess/X2EW/pL2L4_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2EW/pL2L4_ProfLogL.png" alt="pL2L4" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X2Higgs/pL2L4_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2Higgs/pL2L4_ProfLogL.png" alt="pL2L4" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X2kappa/pL2L4_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2kappa/pL2L4_ProfLogL.png" alt="pL2L4" /></a></td></tr></tbody>
</table>

### pL3L5

<table class="gm95-grid">
  <colgroup><col /><col /><col /></colgroup>
  <thead><tr><th>total</th><th>total-kappa</th><th>X295</th></tr></thead>
  <tbody><tr><td><a class="gm95-imglink" href="../gm95excess/total/pL3L5_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/total/pL3L5_ProfLogL.png" alt="total-pL3L5" /></a></td><td><a class="gm95-imglink" href="../gm95excess/total-kappa/pL3L5_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/total-kappa/pL3L5_ProfLogL.png" alt="pL3L5" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X295/pL3L5_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X295/pL3L5_ProfLogL.png" alt="pL3L5" /></a></td></tr></tbody>
</table>

<table class="gm95-grid">
  <colgroup><col /><col /><col /></colgroup>
  <thead><tr><th>X2EW</th><th>X2Higgs</th><th>X2kappa</th></tr></thead>
  <tbody><tr><td><a class="gm95-imglink" href="../gm95excess/X2EW/pL3L5_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2EW/pL3L5_ProfLogL.png" alt="pL3L5" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X2Higgs/pL3L5_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2Higgs/pL3L5_ProfLogL.png" alt="pL3L5" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X2kappa/pL3L5_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2kappa/pL3L5_ProfLogL.png" alt="pL3L5" /></a></td></tr></tbody>
</table>

### pSinTHMhin

<table class="gm95-grid">
  <colgroup><col /><col /><col /></colgroup>
  <thead><tr><th>total</th><th>total-kappa</th><th>X295</th></tr></thead>
  <tbody><tr><td><a class="gm95-imglink" href="../gm95excess/total/pSinTHMhin_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/total/pSinTHMhin_ProfLogL.png" alt="total-pSinTHMhin" /></a></td><td><a class="gm95-imglink" href="../gm95excess/total-kappa/pSinTHMhin_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/total-kappa/pSinTHMhin_ProfLogL.png" alt="pSinTHMhin" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X295/pSinTHMhin_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X295/pSinTHMhin_ProfLogL.png" alt="pSinTHMhin" /></a></td></tr></tbody>
</table>

<table class="gm95-grid">
  <colgroup><col /><col /><col /></colgroup>
  <thead><tr><th>X2EW</th><th>X2Higgs</th><th>X2kappa</th></tr></thead>
  <tbody><tr><td><a class="gm95-imglink" href="../gm95excess/X2EW/pSinTHMhin_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2EW/pSinTHMhin_ProfLogL.png" alt="pSinTHMhin" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X2Higgs/pSinTHMhin_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2Higgs/pSinTHMhin_ProfLogL.png" alt="pSinTHMhin" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X2kappa/pSinTHMhin_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2kappa/pSinTHMhin_ProfLogL.png" alt="pSinTHMhin" /></a></td></tr></tbody>
</table>

### pmHmh

<table class="gm95-grid">
  <colgroup><col /><col /><col /></colgroup>
  <thead><tr><th>total</th><th>total-kappa</th><th>X295</th></tr></thead>
  <tbody><tr>
  <!-- <td><div class="gm95-missing">Missing image</div></td> -->
  <td><a class="gm95-imglink" href="../gm95excess/total/pmHmh_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/total/pmHmh_ProfLogL.png" alt="pmHmh" /></a></td>
  <td><a class="gm95-imglink" href="../gm95excess/total-kappa/pmHmh_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/total-kappa/pmHmh_ProfLogL.png" alt="pmHmh" /></a></td>
  <td><a class="gm95-imglink" href="../gm95excess/X295/pmHmh_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X295/pmHmh_ProfLogL.png" alt="pmHmh" /></a></td></tr></tbody>
</table>

<table class="gm95-grid">
  <colgroup><col /><col /><col /></colgroup>
  <thead><tr><th>X2EW</th><th>X2Higgs</th><th>X2kappa</th></tr></thead>
  <tbody><tr><td><a class="gm95-imglink" href="../gm95excess/X2EW/pmHmh_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2EW/pmHmh_ProfLogL.png" alt="pmHmh" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X2Higgs/pmHmh_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2Higgs/pmHmh_ProfLogL.png" alt="pmHmh" /></a></td><td><a class="gm95-imglink" href="../gm95excess/X2kappa/pmHmh_ProfLogL.png" target="_blank" rel="noopener"><img src="../gm95excess/X2kappa/pmHmh_ProfLogL.png" alt="pmHmh" /></a></td></tr></tbody>
</table>

## Next steps

- [Research Examples](../../examples/examples.md): the other examples.
- [profile_2d](../figure-types/profile_2d.md): the profile figure of Jarvis-PLOT 2.1.13.
