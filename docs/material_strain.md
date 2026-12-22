# How magnetic order and spacing change together in iron–rhodium

[Starting question](BHSM_KNOT_SPACING.md#which-spacing) · [Calculation](../src/bhsm/systems/material_strain.py) · [Checks](../tests/test_systems_material_strain.py)

**The lattice spacing and the fraction of material in the antiferromagnetic phase can change on the same measured timescale.** A separate experiment shows that a magnetic field and mechanical compression drive the transition in opposite directions. These observations constrain the response of an entire material. They leave open the shape and size of an individual electron.

The three studies below used bulk samples of nominal composition $\mathrm{Fe}_{49}\mathrm{Rh}_{51}$. The samples, preparation, measurement protocols and sources of uncertainty differ. We carry no fitted coefficient from these samples into the [held magnetic profiles](knot_spacing.md).

## Read the two changes from one diffraction sequence

In [the 2025 neutron study, Table 1 and Figs. 4–6](https://pubs.rsc.org/en/content/articlehtml/2025/tc/d5tc00193e), the order changes from predominantly antiferromagnetic (AFM) to predominantly ferromagnetic (FM) on heating. The reported cell volume increases by about 0.8%. For uniform cubic dilation this corresponds to

$$
 \frac{\Delta a}{a}=(1+\Delta V/V)^{1/3}-1\simeq 0.00266,
$$

or about **0.27% larger lattice spacing**. Phase coexistence means the macroscopic change can include populations of regions changing at different times. One cannot infer the change of each local bond from this equivalent uniform dilation.

The peaks in the rates of change of the lattice parameter and AFM fraction both fall at 334 K on heating and 328 K on cooling. Magnetization measured separately at 5 mT gives 333 and 323 K, with different scan conditions. At a 333 K hold, the same neutron sequence sampled every 12 s gives fitted relaxation times of $50\pm6$ s for lattice spacing and $50\pm5$ s for AFM fraction. Pairing the reported endpoints gives a difference between $-11$ and $+11$ s. This is a sensitivity check. The fits use the same diffraction patterns, their covariance is unknown, and a difference of decay times does not measure an onset delay. The refinements also constrain the magnetic moment in the coexistence region. A shared relaxation is consistent with these data. The causal order remains undetermined.

## Work backward from shifts of the phase transition

Take the specific Gibbs energy $G$ of the material in the applied-field ensemble, $b=\mu_0 H$ in tesla and positive hydrostatic pressure $p$ in pascals. Use one temperature $T$ and the same magnetic source convention for both phases. With entropy $s$, specific volume $v$ and magnetic moment per mass $m$, $dG=-s\,dT+v\,dp-m\,db$. Use FM minus AFM differences throughout. On an **equilibrium** coexistence surface, equality of the two energies implies

$$
 \Delta s\,dT=\Delta v\,dp-\Delta m\,db,\qquad
 \frac{dp}{db}\bigg|_T=\frac{\Delta m}{\Delta v}
 =-\frac{(\partial T/\partial b)_p}{(\partial T/\partial p)_b}.
$$

The last ratio eliminates the unknown entropy scale. The phase boundary in these experiments has hysteresis. The following estimates use the slopes of calorimetric **peaks** as proxies, conditional on the displacements of those peaks from coexistence varying negligibly with each drive. Their branch dependence tests that assumption.

[Stern-Taulats et al., 2014, pp. 5–6 and Fig. 3](https://arxiv.org/pdf/1405.7156#page=5) used separate pressure and field calorimetry specimens cut from one ingot. The reported transition entropy at ambient pressure and zero field, averaged over both directions, was $12.5\pm1$ J/(kg K). Applying this common value to each branch gives the following apparent jumps. Here 1 kbar is 100 MPa and 1 J/T is 1 A m².

| Direction | Measured K/kbar | Measured K/T | Apparent $\Delta v$ (cm³/kg) | Apparent $\Delta m$ (A m²/kg) | Local pressure offset (MPa/T) |
|---|---:|---:|---:|---:|---:|
| Cooling | +6.4 | −9.6 | 0.800 | 120 | +150 |
| Heating | +5.4 | −9.7 | 0.675 | 121.25 | +180 |

Compression favors the smaller-volume AFM phase and applied field favors the larger-moment FM phase. The entropy spread alone gives an 8% sensitivity in both apparent jumps. It cancels in their ratio. The branch difference in pressure offset, peak selection, separate cuts and missing slope covariances preclude a precise equilibrium determination. The offsets are ratios of separate local slopes, without a simultaneous hydrostatic-pressure and field scan. Converting a specific volume jump to a fractional change requires a matched reference density.

### Cross-check with the magnetization curves

An independent readout in [the same paper, Fig. 2, p. 8](https://arxiv.org/pdf/1405.7156#page=8) shows magnetization versus temperature at 1, 3 and 5 T. Intersect each plotted path with 60 emu/g, a fixed level inside each steep step. Infer a slope from 1 and 5 T and reserve 3 T as a check of straight-line interpolation.

| Direction | Crossing at 1 T (K) | 3 T (K) | 5 T (K) | Slope (K/T) | 3 T minus interpolation (K) |
|---|---:|---:|---:|---:|---:|
| Cooling | 299.24 | 280.11 | 261.06 | −9.545 | −0.04 |
| Heating | 313.15 | 293.97 | 274.33 | −9.705 | +0.23 |

These slopes agree with the calorimetric slopes to within 0.06 K/T in the displayed arithmetic. Moving the level among 45, 60 and 75 emu/g spans about −9.57 to −9.54 K/T on cooling and −9.77 to −9.67 K/T on heating. This checks the sign and scale of the field shift. It does not independently determine the entropy, latent volume, or phase purity.

For reproducibility, the local record uses only the plotted crossings. In arXiv:1405.7156v1, PDF SHA-256 `b0ea56ffc49b9758c2d378c59ee09891de6be0e2345f00c84323ec3e3b3f7b9c`, take the three colored vector paths at the top of page 8 in right-to-left order. Coordinates use PDF points measured from the top left. The horizontal tick centers 237.64952 and 390.44565 correspond to 240 and 340 K, and vertical positions 210.87549 and 95.70679 correspond to 0 and 120 emu/g. Interpolate each intersected segment linearly by sweep direction. The tests include bracketing points at 60 emu/g. The extra digits allow replay of figure arithmetic and do not specify measurement precision.

## Test the mechanical geometry independently

[Gràcia-Condal et al., 2018, pp. 3–5, Figs. 3–4](https://doi.org/10.1103/PhysRevMaterials.2.084413) varied a uniaxial compressive load and magnetic field using one specimen. The measured slopes were $+0.03\pm0.01$ K/MPa and $-10.0\pm0.4$ K/T. The central slopes give a field offset of about **0.30 T per 100 MPa of axial compression**. The thermal shift from this compression alone is $3.0\pm1.0$ K. A comparison of thermometric extrema under 100 MPa against earlier unloaded data gave $3.1\pm0.3$ K. The central difference is 0.1 K. These two criteria need not coincide exactly.

The simplest cross-study transfer would assign one third of the hydrostatic work to one axis for an isotropic small dilation with free lateral surfaces. The 2014 slopes would then imply shifts of 1.80–2.13 K for 100 MPa on one axis. They fall below the central 2018 result. The spread of the measured axial slope allows some overlap. Different sample histories, finite hysteresis and the use of distinct readouts prevent attributing the difference uniquely to anisotropy. The hydrostatic coefficient should not be reused as an axial coefficient.

## What a BHSM material calculation has to reproduce

A candidate energy has to favor opposite phases under pressure and applied field, predict a change in lattice spacing, and distinguish uniform compression from directional loading. The nearly coincident relaxation times also constrain a model of how the host returns to equilibrium. Even a scalar phase fraction changing in a mixture can move both readouts together. None of these tests decides whether a particular microscopic topology supplies the energy.

The [smooth strain identity](BHSM_KNOT_SPACING.md#a-two-way-test-of-the-spacing-proposal) requires derivatives **within** a reversible material branch. Discontinuous phase conversion probes differences **between** branches. The present data cannot be used to replace the mixed derivative or elastic stiffness in that identity. Those require matched small changes within a phase, with strain, field, temperature, loading geometry and preparation controlled.
