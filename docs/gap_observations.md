# What a magnetic energy gap lets us test

[Gap flow](BHSM_GAP_FLOW.md) · [Reversible response](gap_reciprocity.md) · [Earlier device comparison](graphene_registry.md#a-separate-magnetic-scale) · [Calculation](../src/bhsm/systems/gap_observations.py) · [Tests](../tests/test_systems_gap_observations.py)

**The distance between sheets and the energy gap of an insulator have different roles.** Imagine moving one sheet while the device stays insulating and the same magnetic state persists. At two fixed chemical potentials inside the gap, the difference in orbital magnetization can stay exactly constant even as the magnetization at each setting changes. The same constraint applies to a derivative of the mechanical force.

## A zero to test on one branch

Take a two-dimensional equilibrium Chern insulator connected to a particle reservoir. At fixed projected area let $\omega$ be the grand potential per unit area, $z$ the interlayer separation in metres, $B$ the perpendicular field in tesla and $\mu$ the chemical potential in joules. Define

$$
 M=-\omega_B,\qquad P=-\omega_z,\qquad n=-\omega_\mu .
$$

$M$ is orbital moment per area in amperes, $P$ is internal opening pressure in pascals and $n$ counts particles per area. Use the same energy reference throughout. The chemical potential controls total particle number. An interlayer voltage coupled to the charge imbalance is a different control. Gate voltage must be converted to chemical potential before interpreting a derivative.

In the zero-temperature insulating limit choose the sign of the integer $C$ by the Středa relation

$$
 M_\mu=n_B=\frac{C}{\Phi_0},\qquad \Phi_0=h/e,\quad e>0 .
$$

Here $h$ is Planck's constant. [Ceresoli et al., Eqs. 49–50](https://arxiv.org/pdf/cond-mat/0512142#page=8) give the two-dimensional relation in their units and orientation. [Tschirhart et al., p. 4](https://arxiv.org/pdf/2006.08053#page=4) use the integrated form in graphene. The equivalent current change for a uniform sheet bordering vacuum is the change in $M$. For two adjacent domains the boundary responds to the difference of their magnetizations. This equilibrium circulation gives no net current into a terminal or through a closed surface.

On a smooth branch with constant $C$, the most general local potential with this mixed derivative has the form

$$
 \omega=f(B,z)+g(\mu,z)-C\mu B/\Phi_0 .
$$

Differentiating gives

$$
 P_B=M_z=-f_{Bz},\qquad \boxed{\partial_\mu P_B=\partial_z M_\mu=0}.
$$

The **pressure response to field can be nonzero**. Its value is insensitive to chemical potential inside the common gap. A slope of 1 nA per nm in $M$ corresponds to 1 Pa per tesla in $P$. For a sheet slide, replacing $z$ by a lateral displacement changes the conjugate pressure to a shear stress. These conclusions require the same smooth branch and fixed mechanical coordinates in all partial derivatives. They are conditional on ordinary Chern response. BHSM has yet to derive that branch for the carbon sample.

### How to distinguish two measurements

1. Select two calibrated chemical potentials that remain strictly inside the insulating gap at every spacing. Verify the same Hall plateau and magnetic preparation. Measure their magnetization difference and the field derivative of the internal pressure at each setting. A change of 1 meV with $C=+1$ gives a sheet magnetization change equivalent to **38.74 nA** at either spacing. The two pressure slopes must agree in this limit. Reverse the sign when measuring the external holding pressure.
2. Instead follow both moving energy edges $\mu_\pm(z)$ from within the gap. Now the magnetization change is $C(\mu_+-\mu_-)/\Phi_0$ and its spacing derivative is $C(\mu_+'-\mu_-')/\Phi_0$. The endpoint contribution can be nonzero. For example, if an idealized gap widens linearly from $[-1,1]$ to $[-1,2]$ meV, the full change rises from 77.48 to 116.22 nA for $C=+1$. The interior pair $(-0.5,0.5)$ meV retains the same 38.74 nA change.

The example is synthetic. Finite temperature, domain switching, changing filling at fixed gate bias, mechanical relaxation or loss of a common gap require separate checks. Neither the unknown background $f$ nor the absolute pressure follows from topology.

## Check against the saved magnetic device

Use the [saved area](../artifacts/systems/materials.json) of approximately 130 nm² for the bilayer near filling three. [Serlin et al., Fig. 2D](https://arxiv.org/pdf/1907.00261#page=3) report a $C=1$ state and a Hall deviation activation fit of $26\pm4$ K, about 1.90–2.59 meV using the printed endpoints. [Tschirhart et al., Fig. 2 and p. 4](https://arxiv.org/pdf/2006.08053#page=3) use a transport gap of 2.5 meV in this sample. Their density scan at 44 mT and 2.2 K differs from the earlier peak image at 22 mT. With [SI constants and the CODATA Bohr magneton](https://physics.nist.gov/cuu/pdf/wallet_2022.pdf), that energy window gives

$$
 |\Delta M|\simeq96.85\ {\rm nA},\qquad
 A|\Delta M|/\mu_B\simeq1.36 .
$$

This reproduces their rounded conversion of 1.4 per cell. The indirect magnetic linecut suggests a larger change, roughly 3 Bohr magnetons per cell or more. Reaching 3 by the same ideal conversion would require about 5.52 meV. The discrepancy is unresolved. Disorder can reduce a transport estimate and a changing domain pattern can invalidate the linecut proxy. The scan does not independently measure an equilibrium edge current or a pressure derivative.

## Which deformations are reversible?

[Inbar et al., Fig. 4](https://www.nature.com/articles/s41586-022-05685-y#Fig4) measured a **different** 2.7° bilayer at 300 K. They [cycled the applied pressure reversibly](https://arxiv.org/pdf/2208.05492#page=9) and tracked tunnelling spectra with a rotating graphene probe. At 0.01, 0.40 and 0.68 GPa the flat bands moved toward zero bias while the remote bands moved away. A single positive scale factor multiplying all energies about zero cannot produce those opposite trends. Using the [reported 17% loss of flat-band width at the M point](https://weizmann.elsevierpure.com/files/112548636/si_Nature_TheQuantumTwisting_AM202.pdf#page=20) and taking the first frame as baseline gives an approximate normalized secant of $-0.17/0.67\simeq-0.25$ per GPa. The measured width is distinct from the insulating energy gap above. No measured separation derivative or magnetization accompanies that pressure scan.

[Brandon et al.](https://www.nature.com/articles/s41565-026-02306-x) found a different regime in **four** graphene sheets. Gate-driven sliding switched between Bernal-dominant and mixed rhombohedral–Bernal structures. The same gate voltage could yield magnetic or nonmagnetic transport signatures depending on history. A first-order switch cannot serve as the small reversible displacement in the derivative test.

The missing comparison is a measurement of the two pressure slopes and the orbital response on **one** reversible, gap-preserving path with calibrated chemical potentials. A disagreement first tests the branch and measurement assumptions. It would require an independent derivation to attribute a residual to spacetime flow.
