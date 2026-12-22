# The electron as a knotted excitation · what spacing can tell us

**Norman P. Carberry’s Berger–Hopf Standard Model · 15 December 2026 · continued from `0dcb7060`**

[Whole system](BHSM_SYSTEM.md) · [Earlier round comparison](BHSM_BUBBLE.md) · [Field calculation](knot_spacing.md) · [Results](../artifacts/systems/knot_spacing.json) · [Replay](BHSM_CONTINUE.md#continue-with-the-knot-and-spacing-test)

**Author clarification.** Norman used “bubble” as an analogy for an excitation. He describes the electron as a knot and suggests looking at how electrons in magnetic materials affect spacing. The intended minimum concerns a three-dimensional excitation that can persist. No spherical wall, hollow interior, knot type, specific field carrying the knot or minimum distance follows from that description.

This clarifies the [earlier corpus review](BHSM_NORMAN_SCHOOL_FULL_CORPUS_RECONSTRUCTION.md#electron-muon-and-tau). In Project NightCrawler's *A Treatise of Hypothesis*, printed pp. 10–12, the proposal connects an electron's own electromagnetic excitation to the space maintained between resonating charges. Pages 13–14 discuss the surroundings of valence electrons and the gap between magnets. The knot wording above is Norman’s current clarification. The source's proposed resonance mechanism remains a hypothesis.

[Continue with measured materials and stacked carbon sheets](BHSM_MATERIALS.md) for the tests of this profile, site-dependent magnetic coupling and the two-interface displacement calculation.

## Which spacing?

Three independent lengths can enter one sample.

- **Within one excitation**, how far does the spatial distortion extend? A field profile can have a width without a sharp edge.
- **Between electrons**, how likely is it to find a second electron a given distance and direction from the first? This calls for a spin-resolved pair distribution and a specified electronic state.
- **Between magnetic sites**, how far apart are the atoms or layers, and how do these distances respond when their magnetic state changes? This can be checked against structure and force measurements.

The distance between macroscopic magnets is a fourth, external setting. A structural measurement alone cannot be read as a radius of the electron. A change in spacing under a field is especially useful because it probes how the magnetic state acts back on the material.

## What the old geometry can and cannot test

Keep the [previous transport and pressure tests](BHSM_BUBBLE.md) as results for specified profiles. The round three-sphere was the spatial background. The spherical cut counted charge. Neither established the electron's physical boundary. For the previously used purely azimuthal magnetic potential $A=f\,d\phi$, $A\wedge dA=0$ on each regular patch. For that global smooth field the magnetic helicity vanishes. This particular ansatz cannot test a nonzero magnetic helicity mechanism. Zero helicity alone does not classify the topology of a general field.

The existing [Hopf profile](hopf_zero.md) gives a different starting point with linked field lines. Its field on the round slice has uniform magnitude. Its flat version has a width, but its magnetic energy alone decreases with increasing width and it has [no far magnetic dipole](hopf_bending.md#reverse-the-field-equation). Neither property describes a complete isolated electron. A knot in a material field, linked magnetic lines, a winding of phase and an imposed spinor sign make different claims. The [rotation test](rotor_selection.md) still applies when interpreting spin.

## What two linked profiles tell us

Take two copies of the earlier flat field. Keep the width $L$ of each fixed. Change their separation $d$ and rotate their axes. The [exact field integral](knot_spacing.md) gives a striking result at $d=2L$.

| Both axes parallel to each other | Magnetic cross energy in units of twice the single-field energy | Field at the midpoint |
|---|---:|---|
| Along the line joining the centers | $+1/8$ | The two vectors add. |
| Across that line | $-1/16$ | The two vectors cancel. |

For the transverse pair the magnetic cross energy reaches its minimum at that spacing **only while those directions are held fixed**. Allow either axis to turn independently and the apparent equilibrium has a nonzero torque. Allow both axes to adjust and no preferred positive distance remains, even after including the electric energy of the two held charge distributions. The test makes no identification of $L$ with an experimental length.

A second calculation uses the spinors of these same profiles. At the midpoint of that transverse pair, their local spin states are orthogonal. For the parallel axial pair they coincide. The spin part of the exclusion test therefore changes even though the distance is identical. Antisymmetry is an input here. Local cancellation of the magnetic field does not imply that two electrons are excluded from the midpoint.

These are tests of prescribed fields and local spin directions. They omit the energy of the currents holding the fields, the interacting many-electron state, the host and its deformation. They provide no binding force for a real material yet.

## What to look for in other magnetic materials

| Material or geometry | What was observed | Use for BHSM |
|---|---|---|
| [Cobalt pairs on Cu₂N/Cu(100), Spinelli et al., Fig. 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC4674668/) | Two equal-length pairs, along the nitrogen and vacancy directions, differed by roughly an order of magnitude in fitted exchange coupling. The authors discuss the different bond paths. | Hold distance fixed and vary the path through the material. A scalar coupling depending only on distance fails this comparison. |
| [Iron pairs on Cu₂N, Bryant et al., Table I](https://arxiv.org/pdf/1305.1616) | Different placements of a neighboring iron atom changed the fitted directional preference of an individual site, in some cases by about 20%. | Measure the cost of rotating each site separately from the coupling between sites. A fixed direction requires physical support. |
| [Manganese on W(110), Hauptmann et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC7057993/) | Exchange forces varied with probe height, local spin configuration and whether the probe was above an atom or a hollow site. | Compare the derivative of the same interaction energy with the force. Include the probe in the comparison. |
| [Iron–rhodium, Arregi et al.](https://doi.org/10.1088/2515-7639/acce6f) | The magnetic transition involves about a 1% change in unit cell volume. Film strain and applied field affect domain growth. | Separate changes in phase fraction from reversible changes of spacing within one phase. A volume change is different from a bond length change. |
| [Iron–germanium, Zheng et al.](https://pubmed.ncbi.nlm.nih.gov/37993571/) | Microscopy identified three-dimensional hopfion rings coupled to skyrmion strings in magnetic plates. | Compare how a linked magnetization pattern persists in a host. This is a collective texture. The experiment does not identify an individual electron as a knot. |

The cobalt result is a demanding first comparison. The new field integral is directional, yet its rotationally averaged scalar coefficient is identical for equal lengths in empty space. It cannot explain the fitted material exchange simply by relabeling that coefficient. The host, allowed orientations and connecting paths must enter a quantitative comparison. No material data were fitted to the BHSM profile.

## A two-way test of the spacing proposal

Use the [existing energy response](BHSM_ENVIRONMENT.md) on one reversible branch. Let $F(\epsilon,B)$ be the energy per cell, or the appropriate free energy at fixed temperature, after internal relaxation. Include the host elasticity and use the same applied field convention and source work throughout. Let $\epsilon$ be one specified strain, $m=-F_B$ the conjugate magnetic moment and $X=-F_\epsilon$ the generalized force. Equal mixed derivatives give

$$
 \left.\frac{\partial m}{\partial\epsilon}\right|_B
 =\left.\frac{\partial X}{\partial B}\right|_\epsilon=g .
$$

With positive stiffness $C=F_{\epsilon\epsilon}$, differentiate $F_\epsilon=0$ at zero external load. The predicted consistency conditions are

$$
 \frac{d\epsilon_{\rm eq}}{dB}=\frac{g}{C},
 \qquad \chi_{\rm free}-\chi_{\rm clamped}=\frac{g^2}{C},
 \qquad \chi=\frac{dm}{dB}.
$$

Measure the moment under a small imposed strain and measure stiffness. Use those two readings to anticipate the field-induced strain and change in susceptibility on releasing that constraint. Keep the same temperature, bias, orientation, material state and other mechanical constraints. If field reversal symmetry forces $g=0$ at zero bias, use a reversible finite bias or examine the even response. Avoid hysteretic switching in this derivative test. The host stiffness belongs to the full system even when subtracting a magnetic reference.

This reciprocity is a consistency check shared with other conservative theories. A discriminating BHSM result would calculate $g$, the orientation dependence and the force from one admissible electronic and host state, then predict a second orientation or strain without refitting. The first missing input is what physical field carries the knot and how its current and stress connect to another site.
