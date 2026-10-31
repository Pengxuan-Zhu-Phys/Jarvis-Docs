---
page_type: example
applies_to: Jarvis-PLOT 2.1.13
sources:
  - code: Jarvis-Docs/docs/jarvisplot/pub/SUSYRun2/SUSYRun2_EWMSSM.yaml
---

# Example: SUSYRun2 (EWMSSM)

This example shows the figures of a global fit of the electroweakinos of the MSSM to the LHC Run 2 data. One scene draws profile likelihood maps, the composition of the neutralinos, and ternary composition plots.

The scene and the figures were made with Jarvis-PLOT 1.x in February 2026. This page keeps them as they were made.

## The scene file

- File: [SUSYRun2_EWMSSM.yaml](SUSYRun2/SUSYRun2_EWMSSM.yaml). It is on this site.
- Data: one HDF5 file, `./datas/EWMSSMpp_lightweight_for_PengXuan.hdf5`. The data is not on this site.
- The scene uses the transforms `filter`, `profile` and `add_column`, and the methods `voronoi`, `fill`, `plot` and `scatter`.

## Run the scene

1. Put the scene file next to the `datas/` directory of the HDF5 file.
2. Check the scene:

    ```bash
    jplot doctor SUSYRun2_EWMSSM.yaml
    ```

3. Draw the figures:

    ```bash
    jplot SUSYRun2_EWMSSM.yaml
    ```

    To draw the figures without the GAMBIT logo, add `--print`:

    ```bash
    jplot SUSYRun2_EWMSSM.yaml --print
    ```

!!! note "NOTE"
    Jarvis-PLOT 2.1.13 can need changes to this scene. Correct each key that `jplot doctor` reports. See [Plot Troubleshooting](../faq-troubleshooting.md).

## Figure gallery

### Global Profile Maps

<table>
  <tr>
    <td><a href="../SUSYRun2/pm1m2_ProfLogL.png" target="_blank" rel="noopener"><img src="../SUSYRun2/pm1m2_ProfLogL.png" alt="pm1m2_ProfLogL" /></a><br/><code>pm1m2_ProfLogL</code></td>
    <td><a href="../SUSYRun2/pm1mu_ProfLogL.png" target="_blank" rel="noopener"><img src="../SUSYRun2/pm1mu_ProfLogL.png" alt="pm1mu_ProfLogL" /></a><br/><code>pm1mu_ProfLogL</code></td>
    <td><a href="../SUSYRun2/pm2mu_ProfLogL.png" target="_blank" rel="noopener"><img src="../SUSYRun2/pm2mu_ProfLogL.png" alt="pm2mu_ProfLogL" /></a><br/><code>pm2mu_ProfLogL</code></td>
  </tr>
  <tr>
    <td><a href="../SUSYRun2/pmutb_ProfLogL.png" target="_blank" rel="noopener"><img src="../SUSYRun2/pmutb_ProfLogL.png" alt="pmutb_ProfLogL" /></a><br/><code>pmutb_ProfLogL</code></td>
    <td><a href="../SUSYRun2/mN2mN1_ProfLogL.png" target="_blank" rel="noopener"><img src="../SUSYRun2/mN2mN1_ProfLogL.png" alt="mN2mN1_ProfLogL" /></a><br/><code>mN2mN1_ProfLogL</code></td>
    <td><a href="../SUSYRun2/mC1mN1_ProfLogL_filtered.png" target="_blank" rel="noopener"><img src="../SUSYRun2/mC1mN1_ProfLogL_filtered.png" alt="mC1mN1_ProfLogL_filtered" /></a><br/><code>mC1mN1_ProfLogL_filtered</code></td>
  </tr>
</table>

### Composition Maps

<table>
  <tr>
    <td><a href="../SUSYRun2/mN2mN1_binoComp.png" target="_blank" rel="noopener"><img src="../SUSYRun2/mN2mN1_binoComp.png" alt="mN2mN1_binoComp" /></a><br/><code>mN2mN1_binoComp</code></td>
    <td><a href="../SUSYRun2/mN2mN1_winoComp.png" target="_blank" rel="noopener"><img src="../SUSYRun2/mN2mN1_winoComp.png" alt="mN2mN1_winoComp" /></a><br/><code>mN2mN1_winoComp</code></td>
    <td><a href="../SUSYRun2/mN2mN1_hinoComp.png" target="_blank" rel="noopener"><img src="../SUSYRun2/mN2mN1_hinoComp.png" alt="mN2mN1_hinoComp" /></a><br/><code>mN2mN1_hinoComp</code></td>
  </tr>
  <tr>
    <td><a href="../SUSYRun2/mN2mN1_N2binoComp.png" target="_blank" rel="noopener"><img src="../SUSYRun2/mN2mN1_N2binoComp.png" alt="mN2mN1_N2binoComp" /></a><br/><code>mN2mN1_N2binoComp</code></td>
    <td><a href="../SUSYRun2/mN2mN1_N2winoComp.png" target="_blank" rel="noopener"><img src="../SUSYRun2/mN2mN1_N2winoComp.png" alt="mN2mN1_N2winoComp" /></a><br/><code>mN2mN1_N2winoComp</code></td>
    <td><a href="../SUSYRun2/mN2mN1_N2hinoComp.png" target="_blank" rel="noopener"><img src="../SUSYRun2/mN2mN1_N2hinoComp.png" alt="mN2mN1_N2hinoComp" /></a><br/><code>mN2mN1_N2hinoComp</code></td>
  </tr>
  <tr>
    <td><a href="../SUSYRun2/mC1mN1_binoComp.png" target="_blank" rel="noopener"><img src="../SUSYRun2/mC1mN1_binoComp.png" alt="mC1mN1_binoComp" /></a><br/><code>mC1mN1_binoComp</code></td>
    <td><a href="../SUSYRun2/mC1mN1_winoComp.png" target="_blank" rel="noopener"><img src="../SUSYRun2/mC1mN1_winoComp.png" alt="mC1mN1_winoComp" /></a><br/><code>mC1mN1_winoComp</code></td>
    <td><a href="../SUSYRun2/mC1mN1_hinoComp.png" target="_blank" rel="noopener"><img src="../SUSYRun2/mC1mN1_hinoComp.png" alt="mC1mN1_hinoComp" /></a><br/><code>mC1mN1_hinoComp</code></td>
  </tr>
  <tr>
    <td><a href="../SUSYRun2/mC1mN1_N2binoComp.png" target="_blank" rel="noopener"><img src="../SUSYRun2/mC1mN1_N2binoComp.png" alt="mC1mN1_N2binoComp" /></a><br/><code>mC1mN1_N2binoComp</code></td>
    <td><a href="../SUSYRun2/mC1mN1_N2winoComp.png" target="_blank" rel="noopener"><img src="../SUSYRun2/mC1mN1_N2winoComp.png" alt="mC1mN1_N2winoComp" /></a><br/><code>mC1mN1_N2winoComp</code></td>
    <td><a href="../SUSYRun2/mC1mN1_N2hinoComp.png" target="_blank" rel="noopener"><img src="../SUSYRun2/mC1mN1_N2hinoComp.png" alt="mC1mN1_N2hinoComp" /></a><br/><code>mC1mN1_N2hinoComp</code></td>
  </tr>
</table>

### Profile Maps Under Component Constraints

<table>
  <tr>
    <td><a href="../SUSYRun2/mN2mN1_BinoN1_ProfLogL.png" target="_blank" rel="noopener"><img src="../SUSYRun2/mN2mN1_BinoN1_ProfLogL.png" alt="mN2mN1_BinoN1_ProfLogL" /></a><br/><code>mN2mN1_BinoN1_ProfLogL</code></td>
    <td><a href="../SUSYRun2/mN2mN1_WinoN1_ProfLogL.png" target="_blank" rel="noopener"><img src="../SUSYRun2/mN2mN1_WinoN1_ProfLogL.png" alt="mN2mN1_WinoN1_ProfLogL" /></a><br/><code>mN2mN1_WinoN1_ProfLogL</code></td>
    <td><a href="../SUSYRun2/mN2mN1_HinoN1_ProfLogL.png" target="_blank" rel="noopener"><img src="../SUSYRun2/mN2mN1_HinoN1_ProfLogL.png" alt="mN2mN1_HinoN1_ProfLogL" /></a><br/><code>mN2mN1_HinoN1_ProfLogL</code></td>
  </tr>
  <tr>
    <td><a href="../SUSYRun2/mN2mN1_BinoN1_HinoN2_ProfLogL.png" target="_blank" rel="noopener"><img src="../SUSYRun2/mN2mN1_BinoN1_HinoN2_ProfLogL.png" alt="mN2mN1_BinoN1_HinoN2_ProfLogL" /></a><br/><code>mN2mN1_BinoN1_HinoN2_ProfLogL</code></td>
    <td><a href="../SUSYRun2/mN2mN1_BinoN1_HinoN2_pure_ProfLogL.png" target="_blank" rel="noopener"><img src="../SUSYRun2/mN2mN1_BinoN1_HinoN2_pure_ProfLogL.png" alt="mN2mN1_BinoN1_HinoN2_pure_ProfLogL" /></a><br/><code>mN2mN1_BinoN1_HinoN2_pure_ProfLogL</code></td>
    <td><a href="../SUSYRun2/mN2mN1_BinoN1_WinoN2_ProfLogL.png" target="_blank" rel="noopener"><img src="../SUSYRun2/mN2mN1_BinoN1_WinoN2_ProfLogL.png" alt="mN2mN1_BinoN1_WinoN2_ProfLogL" /></a><br/><code>mN2mN1_BinoN1_WinoN2_ProfLogL</code></td>
  </tr>
  <tr>
    <td><a href="../SUSYRun2/mC1mN1_BinoN1_ProfLogL.png" target="_blank" rel="noopener"><img src="../SUSYRun2/mC1mN1_BinoN1_ProfLogL.png" alt="mC1mN1_BinoN1_ProfLogL" /></a><br/><code>mC1mN1_BinoN1_ProfLogL</code></td>
    <td><a href="../SUSYRun2/mC1mN1_WinoN1_ProfLogL.png" target="_blank" rel="noopener"><img src="../SUSYRun2/mC1mN1_WinoN1_ProfLogL.png" alt="mC1mN1_WinoN1_ProfLogL" /></a><br/><code>mC1mN1_WinoN1_ProfLogL</code></td>
    <td><a href="../SUSYRun2/mC1mN1_HinoN1_ProfLogL.png" target="_blank" rel="noopener"><img src="../SUSYRun2/mC1mN1_HinoN1_ProfLogL.png" alt="mC1mN1_HinoN1_ProfLogL" /></a><br/><code>mC1mN1_HinoN1_ProfLogL</code></td>
  </tr>
  <tr>
    <td><a href="../SUSYRun2/mC1mN1_BinoN1_HinoN2_ProfLogL.png" target="_blank" rel="noopener"><img src="../SUSYRun2/mC1mN1_BinoN1_HinoN2_ProfLogL.png" alt="mC1mN1_BinoN1_HinoN2_ProfLogL" /></a><br/><code>mC1mN1_BinoN1_HinoN2_ProfLogL</code></td>
    <td><a href="../SUSYRun2/mC1mN1_BinoN1_HinoN2_pure_ProfLogL.png" target="_blank" rel="noopener"><img src="../SUSYRun2/mC1mN1_BinoN1_HinoN2_pure_ProfLogL.png" alt="mC1mN1_BinoN1_HinoN2_pure_ProfLogL" /></a><br/><code>mC1mN1_BinoN1_HinoN2_pure_ProfLogL</code></td>
    <td><a href="../SUSYRun2/mC1mN1_BinoN1_WinoN2_ProfLogL.png" target="_blank" rel="noopener"><img src="../SUSYRun2/mC1mN1_BinoN1_WinoN2_ProfLogL.png" alt="mC1mN1_BinoN1_WinoN2_ProfLogL" /></a><br/><code>mC1mN1_BinoN1_WinoN2_ProfLogL</code></td>
  </tr>
</table>

### Ternary Composition Profiles

<table>
  <tr>
    <td><a href="../SUSYRun2/N1_comps_prof.png" target="_blank" rel="noopener"><img src="../SUSYRun2/N1_comps_prof.png" alt="N1_comps_prof" /></a><br/><code>N1_comps_prof</code></td>
    <td><a href="../SUSYRun2/N2_comps_prof.png" target="_blank" rel="noopener"><img src="../SUSYRun2/N2_comps_prof.png" alt="N2_comps_prof" /></a><br/><code>N2_comps_prof</code></td>
    <td><a href="../SUSYRun2/N3_comps_prof.png" target="_blank" rel="noopener"><img src="../SUSYRun2/N3_comps_prof.png" alt="N3_comps_prof" /></a><br/><code>N3_comps_prof</code></td>
  </tr>
  <tr>
    <td><a href="../SUSYRun2/N4_comps_prof.png" target="_blank" rel="noopener"><img src="../SUSYRun2/N4_comps_prof.png" alt="N4_comps_prof" /></a><br/><code>N4_comps_prof</code></td>
    <td></td>
    <td></td>
  </tr>
</table>

## Next steps

- [Research Examples](../../examples/examples.md): the other examples.
- [profile_2d](../figure-types/profile_2d.md): the profile figure of Jarvis-PLOT 2.1.13.
- [Axes](../axes-rect-ternary.md): the ternary axes.
