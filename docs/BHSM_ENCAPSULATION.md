# How would the seed and its surroundings stay together?

[System](BHSM_SYSTEM.md) · [Next calculation](BHSM_CONTINUE.md#continue-with-encapsulation) · [Values](../artifacts/systems/encapsulation.json) · [Reproduce](../scripts/bhsm_encapsulation.py)

The [joint equilibrium study](BHSM_JOINT_EQUILIBRIUM.md) now includes the stress of the resting contact and tests the resulting parent and charge together. The rates below belong to the earlier smooth background.

**A stable particle could keep oscillating. The more important test is whether its charge and its surrounding differential stay together when disturbed.** In the first calculation that lets the charged state, returning paths and parent geometry all respond to the same bend, we find motions in which the proposed surface pulls away from the charge. This rules out treating that surface as an established electron boundary.

Norman P. Carberry's proposed particle combines the seed, the local spacetime differential and the parent surface. We used the existing opposed charged pair for the excitation, the returning optical paths for the local flow and the responding scale and clock for the parent. A thin reflecting surface through the point where the density changes sign is one way to test contact. The physical identification of that surface remains open.

## What stable encapsulation would require

1. A change in size must remain bounded. If the parent selects a particular size and cycle, the flow must also explain how the particle returns to that cycle.
2. A bend in either angular direction must keep the charged pattern and the contact together. Equal total charge before and after the bend does not settle this question.
3. Rotating an entire isolated configuration together should cost no energy. A calculation that gives a force for this motion can overstate how strongly it resists a real distortion.

![The size error keeps oscillating in a uniform bath. The zero of charge density moves less than 0.4 percent as far as the growing surface bend in the charged comparisons.](../artifacts/systems/encapsulation.png)

## What the existing interactions supply

**Size.** In the [uniform reflecting comparison](encapsulation_size.md), pressure above a calculable threshold bounds the size error. The returning paths remember where the surface was displaced. They also carry a collective oscillation that never fades in this model. At the two higher pressure settings, a unit initial error gives long-term mean errors of 1.618 and 1.106. We derived the three conditions on the initial flow that would recover the original size and speed. A temporary push on the surface alone cannot reset the mean. If the particle is a sustained cycle, a separate selection mechanism must explain which mean and oscillation persist.

**Bending and charge.** We extended the [charged and gravitational response](selection_joint.md) to the first bend and included repeated reflections. The very same paths supply pressure to the surface and a source for the changing geometry. In [six calculations](encapsulation_contact.md#measured-response) we found growing relative motion. The point where the signed charge density crosses zero moves only 0.016% to 0.381% as far as the bending surface. Those numbers are model diagnostics. The actual edge of a particle could differ from both markers.

**Parent reaction.** Increasing the number of spatial profiles seemed to make the parent better at resisting a bend. The [rotation check](encapsulation_rotation.md) revealed why this cannot be assumed. The displaced surface responds to its own field, and the field of the original surface must also be included. In a separate uniform, weakly coupled comparison, including both leaves a finite restoring contribution. It is too small at weak coupling to overcome the original instability. The numerical rates for the charged state remain sensitive to how the stationary surface is represented.

## What changes for BHSM

**The proposed thin surface fails an equilibrium check before we even bend it.** Its tension requires a [change in the slope of the surrounding geometry](encapsulation_contact.md#the-stationary-contact-imposes-a-jump) across the surface. The saved geometry is smooth there. Equal pressure on the two sides cannot repair that mismatch.

The missing calculation is the **equilibrium about which we perturb**. The charged solution existed before we placed a reflecting surface in it. Its static geometry does not include the resting stress of that proposed surface. The next test should derive the contact from the same stationary energy and pressure balance as the charged state, then perturb that joint solution. A physically selected contact must pass both the common rotation and relative motion tests. No extra magnetic event, timed force or selected incoming pattern was assumed.

The calculation starts at `c6bc81b7`. It reuses the stationary branch, the previous pressure settings and the [grounding checkpoint](BHSM_GROUNDING.md). The [five histories at trip 1432](../artifacts/systems/grounding_history.json) do not contain the missing angular disturbances, so none were advanced. The radial, coupled angular and static rotation calculations have different assumptions. They provide tests for a future common solution. They do not establish formation, a physical electron radius or stability of the full system.
