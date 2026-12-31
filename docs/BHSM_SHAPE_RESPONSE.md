# How far do the same dynamics reach?

[System](BHSM_SYSTEM.md) · [Previous Berger and Hopf checks](BHSM_BERGER_HOPF.md) · [Numerical record](../artifacts/systems/shape_response.json) · [Verify](../scripts/bhsm_shape_response.py) · [Continue](BHSM_CONTINUE.md#continue-with-shape-response)

**BHSM has a shared mass and pressure term. The current equations stop short of a common law for the two geometries.** The charged state deforms its surroundings. Its mass also affects how much energy it takes to change the internal Berger shape. The family calculation holds that shape fixed, so knowing the force alone cannot tell us how far the shape moves.

Starting at `5458ae39`, we asked what a common mechanism would have to do. It would need to sustain unequal internal lengths, account for the relative masses, and prevent a small bend of the charge boundary from growing. The earlier calculation supplied the charged state, pressure, both angular directions and five deformations. We tested the requirements against those same fields.

## What is connected

| Link | What the calculation establishes |
|---|---|
| Internal shape to mass | The [family operator](../theory/ae3_c2_hopf_semigroup_transport.md) weights each charged-lepton slot differently. A small fractional change in the internal length ratio changes the electron-to-tau mass ratio nine times as strongly as the muon-to-tau ratio in logarithms. |
| Mass to the surrounding geometry | The [mass contribution](shape_trace.md) equals energy density minus the three directional pressures at rest. The gravitational scale equation gives the same value. The particle and its compensation add to this source even though their net charge vanishes. |
| Moving surroundings to mass energy | The changing spatial scale, local clock and charged state all change that mass contribution. Its variation is also the force the occupied pair would exert on a variable internal shape. The first bend gives a local signal whose angular average vanishes. The first change to the average force is quadratic. |
| Pressure to internal shape | A [separate geometric calculation](shape_geometry.md) identifies the required pressure difference along the internal directions. A changing parent can keep its internal fiber round. No variation of the attached family action yet turns the measured spatial stresses into those internal pressures. |

At the stored equilibrium the dimensionless uniform force from the signed pair is $+1.17368\times10^{-7}$. Its first change is $-1.55545\times10^{-8}\epsilon^2$, where $\epsilon$ is the growing amplitude per axis. A freely variable shape would already need a balancing contribution at rest. A response driven solely by this incremental force with positive static compliance would initially **reduce** the transverse-to-axial ratio and increase both light mass ratios. The archived comparison needs both mass ratios to decrease. This sign test assumes the other forces stay fixed and the response follows the force. It does not cover delayed dynamics, another source of pressure or a new equilibrium.

## Work backward from the mass corrections

A single shift in the internal shape fails the two ratios together. We allowed the shape to vary in time and tested a common positive average of the mass factors. The [Operation Muon bounds](shape_history.md) use the archived comparison only after the spatial calculation. The [all-direction spatial bound](shape_stretch.md) includes the local bends as well as the two uniform Berger deformations.

| Peak absolute change in log length ratio | Limit |
|---|---:|
| Spatial deformation through second order at amplitude 0.010 | At most 0.00012236 |
| Internal shape needed for the two ratios with the original spectral normalization and a positive average | At least 0.18618 |
| Internal shape needed in a separate fixed-volume model with a dimensional width and logarithmic averaging | At least 0.10916 |

Even the most favorable instantaneous direction in the first two orders falls short by a factor exceeding **1,500** under the original normalization. A direct copy of the local spatial length ratio cannot explain the mass corrections in this comparison. An amplifying interaction, different conditions at formation or a change in how physical masses are read from the fields would be different hypotheses. These bounds do not estimate the actual size of the internal motion.

## Test recovery independently

A uniform internal shape cannot follow the first angular bend at linear order on this symmetric state. A local field could. We calculated a return through the radial part of the existing neutral Higgs field, including the effect of the moving metric on that field. The [stability test](shape_feedback.md) establishes a minimum size for an analytic correction to remove the saved growing mode from a small frequency disk. The radial exchange in the stated comparison is far below it. The test concerns one contribution to the finite equations. A new equilibrium or an additional mode with a nearby resonance requires a separate calculation.

The conclusion is conditional. The smooth state still has a growing direction. Formation, stabilization at larger amplitude, the physical particle masses and a universal response remain open. The earlier five histories stay at trip 1432.

The [subsequent recall on compression](BHSM_FLOW_RECALL.md) recovers the earlier formation and restoration results. The curvature manuscript already gives a candidate location from the density gradient. Applying it here requires identifying the physical profile and testing its relation to the charge boundary.

## What a closing equation would have to supply

The most useful next calculation is the **internal pressure difference of the charged state and its compensating environment** in one action with a common clock and measure. It must specify how the internal length ratio enters the mass operator, include the balancing stress in the unexcited reference, and return the resulting change to the spatial and charged equations. Check whether the same variation gives the measured mass derivative and an independent pressure response. The [provisional pressure equation](shape_geometry.md) provides a consistency test for a proposed identification. Its coefficients belong to a different geometry. A common number for the two shape parameters or a response fitted to the mass ratios would bypass this test.
