# Does continuous induction restore the electron knot?

[Systems map](BHSM_SYSTEM.md) · [Induction](BHSM_INDUCTION.md) · [Calculated results](../artifacts/systems/restoration.json) · [Continue](BHSM_CONTINUE.md#continue-with-restoration)

**We found a restoring response in the equations. We also found how a disturbed pattern can lose the mathematical protection of its winding.** The distinction matters for Norman P. Carberry's proposal that the parent continually transfers organization to the excitation. A system can correct the amount of motion in each mode while parts of the pattern still cancel locally.

The study starts at `603272ef`. It reads the saved induction, parent response, finite surface and contact records. No external electron measurement sets the strength of the feedback. The calculation concerns conditional preparations. In particular the opposite-side example has two occupied states, two missing states and zero total charge. Identifying a physical electron remains open.

## Start with the outcome we need

If the parent sustains a disturbed knot, the charged pattern must stay in contact and keep its structure while it recovers. Any work it receives must come from somewhere. To distinguish continued support from a pattern that merely survives its launch, disturb the pattern twice. In one comparison the parent repeats its previous motion. In the other its shape responds to the disturbance. Measure the difference, including the field that both sides share.

| Disturbance | What the equations give | Limit |
|---|---|---|
| [Move the contact away from the middle](induction_normal.md) | The parent geometry raises the energy, and the surrounding fields retain a memory of the displacement. In the constrained model the remaining offset stays below 6% of the original displacement after release. | This is a bound in a separate fixed enclosure. Its contact has no independent kinetic term. It gives no physical return time. |
| [Change the relative phase](induction_phase.md) | Opposite shifts give opposite transfers of electric energy and charge. They give the same initial change in the shape of the gravitational source. | That part of the geometry alone cannot distinguish which way to correct the phase. |
| [Change the mix of the two spatial modes](induction_winding.md) | The electric field weakly opposes the disturbance at first, even on a static sphere. | Different windings can have exactly the same electric density and initial electric field. |
| [Let the shape react to that change](induction_shear.md) | The angular stress changes the shape. The changed shape alters the mode phases and the common vector potential. Together they initially push the weights toward the undisturbed motion. | This is an early-time result for one component of the four-dimensional metric. The strength of the physical parent coupling is unknown. |
| [Follow the winding directly](induction_node.md) | Near one edge of the allowed mix, a local amplitude reaches zero in initially linked states on the round control. The shape contribution by itself narrows the separation between the two critical mixtures. | This leaves the fate of the central preparation and the subsequent winding open. |

## What the feedback actually does

Let $p$ be the share of the lower spatial mode, $s=2p-1$ and $\tau$ the conformal time used in the earlier moving-surface comparison. In the calculation with the parent allowed to change shape, the leading correction relative to replaying the undisturbed shape is
$$
 s_{\rm live}-s_{\rm replay}
 \simeq -0.00140724\,\gamma\,s(1-s^2)\tau^4 .
$$
Here $\gamma=\kappa R_0/V_0$ is positive in the conditional Einstein comparison. The sign opposes either small disturbance. One third comes from how the shape changes matter evolution. Two thirds come from the induced vector potential. The early energy lost to the change in shape equals the change in its kinetic energy at this order. No extra force or damping coefficient was inserted.

What this test measures is the return of a projected weight in a fixed frame and gauge. The winding needs both rest blocks of the occupied state to remain invertible at every point. A zero anywhere interrupts that definition. The test for zeros is independent of electric gauge.

## Where recovery can fail

* **Close to equal weights**, the saved round calculation extends to $|s|\le\mu_0/30$. This allows changes of $p$ up to about $7.43\times10^{-6}$ either way. Both blocks stay invertible through at least $1/2000$ of a prescribed cycle.
* **At launch**, the exact linked interval is approximately $-0.00005944407<s<0.00005947235$. Changing $p$ by about $0.0000297$ reaches an edge. These numbers describe the mix of two chosen modes. They are not measured properties of an electron.
* **Near the lower edge**, one can choose initially linked weights that reach a zero at arbitrarily short positive times on the round control. Each time corresponds to a different initial weight. A time expansion of the full spatial equations locates these zeros. There is no inferred lifetime for the equal-weight state.
* **At fixed total energy**, putting the released energy into a transverse electric field gives a separate family of initial states crossing the boundary. This is an accessibility test. It supplies no trajectory across it.

## What is still needed

The [joint recovery study](BHSM_RECOVERY.md) adds the neutral constraint and the responding scalar geometry to the launch test. It also compares the two material derivatives needed for finite pressure and stationary width.

The parent must protect the two local amplitudes while supplying the reaction to pressure. Use the actual charge distribution, including its higher modes, to evolve the scalar geometry, directional deformation and normal material response together. Track the smallest singular values of both occupied blocks over the entire surface, the charge in the winding region, work on both sides of the contact and the two pole stresses. Repeat with the parent response held to its undisturbed history. A smaller weight error alone is insufficient evidence of stability.

The [18 formal requirements](../artifacts/BHSM_PHYSICAL_COMPLETENESS_MATRIX.json) remain open. The reference action, frozen predictions and prior calculations are unchanged.
