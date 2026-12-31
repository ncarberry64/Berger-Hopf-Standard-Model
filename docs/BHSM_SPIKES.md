# How flow through gaps can form a local differential

[Whole system](BHSM_SYSTEM.md) · [Author’s description](BHSM_LOCAL_GEOMETRY.md) · [Reproduce the work](BHSM_CONTINUE.md#continue-with-spikes-gaps-and-electric-contact) · [Calculated results](../artifacts/systems/spikes.json)

**A sharp obstruction can organize the surrounding flow into locally rounded contours. Keeping a charged knot together requires further responses.** In the comparison below, the force around one tip changes direction relative to the contour. The electric current needed for a previously calculated return also has a twist and a transfer of charge that a single potential flow cannot supply.

**[Later clarification](BHSM_MIXED_FLOW.md)** places the electric twist in the geometry of the excitation itself. The test below constrains the current a given history requires. It leaves open how the excitation forms with that orientation.

This study starts at `1a3533d8`. It reuses the earlier route ambiguity, the saved inverse solution with winding preserved, and a separate polarization control. It derives new conditional results. The pure-energy arrangement that selects the physical paths and the sustained electron state remain open.

## Start with the energy arrangement

> Spacetime is the suit energy wears on the hypersphere surface
>
> — Norman P. Carberry

The parent and knot can each have spikes and gaps. A loop in a plane is one allowed example. Pure energy has no spacetime interior in this account. The first information needed from the arrangement is **which paths are possible**. A blocked direction diverts the incident flow. A gap can connect two regions or lead back toward the entrance. Relative placement matters. All lengths, velocities, density, time and force in this study refer to the accessible spacetime side.

The [prior reconstruction rule](BHSM_N3_FIREWALL_CORE_CHILD_OWNERSHIP_V17_98.md) carries discrete incidence, orientation and bundle information. The [earlier core work](BHSM_NORMAN_CORE_SURFACE_AMENDMENT_20261022.md#2-available-abstract-structure-and-its-limits) allows composition only where the endpoints agree. This restricts possible paths, but leaves their physical openings, field conditions and exterior drive unspecified. Treating the existing one-dimensional material label as distance along every route would fail on a positive directed loop. The [path consistency test](spike_period.md#which-quantities-can-be-inherited) explains why.

## Follow the allowed paths forward

We take the [existing obstacle comparison](obstacle_flow.md), apply the same far current to two sharp obstructions and solve for the current on the accessible side. No transmission fraction is fitted. The old [planar example](BHSM_LOCAL_GEOMETRY.md#what-a-gap-can-carry) allowed an arbitrary choice of return. Here the added assumptions are a stationary scalar potential, impermeable faces, a supplied opening and a specified incoming flow.

![Calculated paths through and around two obstructions, with the near-tip contours enlarged](../artifacts/systems/spike_flow.png)

- **The flow divides.** In the example shown, the central gap occupies one quarter of the strip width and carries 43.12% of the incoming current. The other 56.88% goes around. Closing the gap sends all of it around in this model. These are dimensionless test cases.
- **The local pattern rounds.** At a sharp end the leading squared current is proportional to inverse distance, independent of direction. At the smallest tested contour the radius differs from its leading circular value by about 1% across the sampled directions. This is a local result before averaging. The arcs end on the two faces and the ideal sharp tip has unbounded intensity with finite integrated energy. See the [derivation and limits](spike_flow.md).
- **The energy favors one placement.** Moving the two obstructions symmetrically away from equal spacing raises the quadratic energy near the center when their lengths are fixed. If allowed to shorten, both tend to shorten. The calculation gives a restoring sign for spacing only. A finite size needs another contribution.
- **Global circulation changes the split.** An independent circulation around the blocked regions can remove the concentration at either the inner or the outer ends. A single such circulation cannot remove both. Its sign changes how much passes through at the same added energy. See the [circulation test](spike_period.md).

## Check whether the differential can sustain itself

The intensity contours look circular, but the normal component of the [calculated stress](spike_skin.md) changes sign around each tip and the tangential force is significant. Treating intensity as uniform pressure would miss this. For a smooth, resolved contact the total normal stress has to balance across both sides. On the separate regular thin-interface branch, a positive constant net normal load with balanced tangential stress gives a circle. The inverse shape equation shows how even a load with fine structure can yield a fairly smooth local outline. Neither branch has yet obtained its complete load from this flow.

## Work backward from a knot that retains its winding

The [saved inverse calculation](redistribution_current.md) provides one exacting target. It grants a returning electromagnetic field. In that field the occupied pattern keeps relative winding −1 for the entire prescribed cycle. The original charged states finish in a different distribution. This is a neutral comparison with two occupied states and two deficits. It does not establish an isolated electron.

**Direction matters.** On more than 99.9% of the angular comparison volume the required extra electric current has a strictly signed local twist at the end of this cycle. A single scalar-weighted potential flow has zero such twist even if it winds around an opening. Two routes can reproduce the leading pattern locally when they overlap and their relative weights change in a third direction. A planar underlying loop remains possible. The transfer into the three-dimensional current would have to supply that directional information. See the [local test](spike_knot.md).

**Charge must cross.** On a closed measuring section the signed density is zero throughout this example. Common motion of positive and negative charge contributes zero net current there. The electromagnetic curl from a regular metric shift has zero total flux through it too. Yet the extra source must cross strongly in one direction during the first field reversal and in the other direction later. This rules out a common shift alone with the specified charge and field histories. If a section ends at a gap, include the edge flux and all return paths.

**Two counterstreams can carry the required source kinematically.** An explicit split into opposite charges moving in opposite directions conserves each population separately and respects the local speed limit. For the lowest tested longitudinal reversal the additional unsigned charge inventory must exceed 85.30 in normalized units. The construction uses less than 89.38. These quantities are specific to this rapid return, with no interpretation as electron counts. The derivation and the required charge per unit open area are in the [contact calculation](spike_contact.md).

The construction starts with balanced extra carriers and leaves a charge displacement. It requires their presence and infers their motion from the desired field. The [separate saved material response](closure_response.md) preserves winding with a different field history. This shows why the inventory bound cannot be applied to every possible mechanism of electron persistence.

## What would establish the physical link?

1. From one parent and knot arrangement, derive the accessible paths, including any rim currents, circulation and finite behavior at the ends. Use the same exterior preparation for different alignments.
2. Evolve the actual charged populations and field through those paths. Check the signed crossing, local twist and opposing material momentum. Vary that same state to calculate pressure. The strip flow fraction, angular charge and metric shift have different units and cannot be substituted for one another.
3. Perturb the contact and compare the live parent with the same parent replaying its undisturbed history. Check both occupied block singular values, the charge in the winding region, energy and momentum on both sides and restoration relative to the moving reference.

A direct single-potential transfer fails already at step two for the saved target. A route-dependent electrical response with both charge signs now has explicit tests to meet. No physical lifetime, electron size or promotion of the 18 formal requirements follows.
