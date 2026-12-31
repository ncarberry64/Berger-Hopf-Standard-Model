# Where the parent takes the energy and where it returns

[Whole system](BHSM_SYSTEM.md) · [Intrinsic electric twist](BHSM_MIXED_FLOW.md) · [Reproduce](BHSM_CONTINUE.md#continue-with-pressure-and-energy-return) · [Results](../artifacts/systems/parent_return.json)

**The parent can carry energy away from the contact and redistribute pressure while preserving the excitation’s electric handedness. The finite parent can also send that energy back before the charged state has recovered.** Both happen in the same calculation. This distinction provides a test of the support Norman P. Carberry describes as continuous induction.

The starting point is `ba7e437d`. The [saved comparison](mixed_induction.md) supplies the orientation, mass parameter and two disturbance energy budgets. The old electromagnetic field was uniform through the comparison surface. Its frequency is incompatible with the field equation through depth. Here the radial field replaces it and the rotating state is solved with that change. The parent geometry in the calculations describes the spacetime side of the differential. No rounded shape is assigned to pure energy.

[Continue with independent motion of the charged state through depth](BHSM_DEPTH_RESPONSE.md). That comparison changes the preparation and checks its energy cost.

## What recovery would require

Start with an excitation in electric contact, with twist already part of its geometry. After a local disturbance, check three things together.

* **Energy.** The region outside the contact must accept any energy the local state loses. Follow what crosses back and what the field exchanges with matter. Neither a temporary outward pulse nor a zero total charge implies recovery.
* **Pressure.** A normal push at one depth, an axial load on the surrounding surface and a change of material width are different responses. Each has to satisfy its own force equation with the same source.
* **Pattern.** Compare the returning electric and magnetic fields with the prepared state, allowing it to have advanced in phase. Check their orientation and strengths between samples. Keeping the sign of the twist alone allows a persistent distortion.

## Follow the energy through the parent

The [coupled calculation](return_contact.md) evolves the occupied state and its reference, the electromagnetic field, the other neutral field and the scalar that sets the mass. The scalar phase supplies the opposite projected neutral charge. The background metric and the material profile are held fixed for this test. The computation follows both sides of the parent with 32 depth modes per field component.

Launch a smooth impulse concentrated near the median, with the energy of one of the saved one-percent disturbances. The impulse changes the velocity of the field. No independent current is imposed. Use a cut one quarter of the angular distance to the pole. Initially it contains 99.92% of the added energy. The table averages two impulses of equal energy in opposite directions so the linear interference with the prepared field cancels. The second saved energy gives the same percentages at the precision shown.

| Time in round trips | Net energy sent past the cut | Inner change in radial pressure | Initial rotation error remaining |
|---:|---:|---:|---:|
| 0 | 0% | +0.999 | 100% |
| 0.375 | 77.94% | +0.117 | 81.51% |
| 0.9375 | 7.36% | +0.776 | 96.04% |
| 1.25 | 80.40% | +0.005 | 81.25% |
| 2 | 54.45% | −0.070 | 85.08% |

A round trip is the travel time from the median to a pole and back in the fixed metric. Energy and integrated pressure use the energy added at launch as one unit. Transfer is cumulative and signed. Pressure is the integrated radial **field** stress inside the cut relative to the undisturbed rotation. Negative values mean a reduction from the prepared pressure. The rotation error is the failure of the projected velocity to equal that of a circular field at its current phase.

![Net outward energy rises and falls while the error remains high. Radial pressure changes sign.](../artifacts/systems/parent_return.png)

At the first outward sample the two signed runs separately transfer about −1.29 and +2.85 times the small added energy, because their interaction with the original field differs. The 77.94% is their mean. The measured flux, source work and change of field energy agree in the pair to within four ten-millionths of the impulse energy at the checked times. Energy outside the cut is still in the parent. This calculation has no absorbing boundary.

## Why the disturbance survives

**The charged state reads a particular combination of the field.** The lowest depth mode accounts for about 96.8% of the squared weight in that reading. A pulse can move through deeper layers while the strongest contribution to the local motion persists. Through the two round trips, analytic estimates using the finite mode coefficients keep the electric twist nonzero throughout the inner region. They also rule out complete field return, even allowing a different phase and rotation axis. The smallest sampled rotation error about the original axis is about 79.1% of its initial value.

**The pressures can change without balancing.** In the same projection the angular stress equals a magnetic term plus a total time derivative, up to direction-independent pressure. Over a periodic return the derivative drops out. To eliminate the axial excess using these fields alone, the component along the axis would have to carry one third of the time-averaged squared angular magnetic field. The prepared state stores nearly all of it transversely. Through the two trips the mean axial pressure excess remains above 1.84 in the comparison units. The [pressure identity](return_contact.md#an-angular-pressure-identity) gives the load a changing shape or other material stress would have to offset. It does not require isotropy of a general moving parent.

**The energy scale matters.** If the transverse magnetic contribution stayed fixed, balancing the prepared rotation by an increased axial field alone would require 0.504 units of additional stored magnetic energy. That is over 1,200 times the larger impulse. The small disturbance cannot pay for that change by itself. Redirecting energy already present in the parent or carrying the load mechanically remains possible. This [restricted storage estimate](return_contact.md#how-much-of-the-parent-must-already-participate) is separate from the work exchanged on each turn.

## What the other parent equations can supply

These are separate comparisons. Their energies and percentages cannot be added. Each leaves different degrees of freedom free to respond.

| Question | Result | Limitation |
|---|---|---|
| [What if the whole radial field is squeezed?](return_radial.md) | Replacing the local field shifts the frequency from 2.00158 to 2.10330. After a reciprocal 1% squeeze, the larger of the two projected field vector errors stays above 0.23% of its reference strength for six turns, even at the best phase. | The bound includes all even radial modes for the common field. The support and scalar are fixed. This is a different preparation from the local impulse. |
| [Can the shape absorb the load?](return_shear.md) | Unequal pressure first drives a transverse change of shape. Its extra oscillation energy almost vanishes again near time 2.222 in the original comparison. At six turns its feedback improves both field strengths and worsens their alignment. | This is the derivative at weak gravitational coupling. The total work includes interference with the moving reference. There is no fitted physical coupling. |
| [Does the material width respond?](return_material.md) | The same field that drives the current pushes the width in opposite directions for the two squeezes. With the smooth depth profile the width oscillation stores about 0.026% of the added energy at its sampled peak. | The projected width balance still leaves a local force near the pole. Under the stated common-phase assumptions, replacing one smooth depth profile by another cannot cancel the new load. |

## Hindsight and the next physical test

The earlier proposal that a parent continuously sustains an oriented excitation survives these tests as a hypothesis. The calculations narrow the missing response. Local relaxation needs a destination for the disturbance energy over the recovery time, a way to exchange power with the dominant depth mode, and a directional reaction that satisfies the local material equation. A fitted loss term would conceal the destination of the energy.

The next calculation should release the **normal distribution of the charged state** along with the material and metric. Its independent depth motion and phases must generate their own current and stress in the same variation. First check the force near each shrinking end and the projected pressure identity. Then repeat the opposite impulses, keeping the phase, the outward and returning work and the handedness of the contact continuous. A broader parent may transport energy into other modes, but that transfer must be demonstrated.

This work gives a conditional mechanism for transport and a finite-time obstruction to recovery in the indicated models. The prepared state is a charge-balanced relative occupation, extended in the angular directions. A physical localized electron, a regular parent satisfying every constraint and self-sustained recovery remain open. No formal release status or frozen prediction changes.
