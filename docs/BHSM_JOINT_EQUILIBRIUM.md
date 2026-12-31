# Can the seed, the flow and the parent restore a shared equilibrium?

[System](BHSM_SYSTEM.md) · [Continue](BHSM_CONTINUE.md#continue-with-joint-equilibrium) · [Values and profiles](../artifacts/systems/joint_equilibrium.json) · [Reproduce](../scripts/bhsm_joint_equilibrium.py)

**Follow-up.** The [evolving flow calculation](BHSM_EVOLVING_FLOW.md) finds that all six size disturbances below fail an additional angular pressure equation. The scalar growth rates remain diagnostics of that projection. Full stability is unresolved.

**They can balance in the model. Every balance tested here has at least one growing disturbance.** The clearest local warning comes from a bend. At the crest of an outward bend, the place where the charge changes sign moves inward. The separation oscillates and grows.

The [previous calculation](BHSM_ENCAPSULATION.md) showed that a surface with tension must change the shape of the parent even at rest. Here the seed is represented by the existing charged excitation and its compensating vacancy. The local spacetime flow is modeled by paths that carry pressure and angular momentum. The parent responds through its spatial scale and clock. This is a test of those representations within BHSM. The charged state and the law of reflection are inputs. Formation of an electron from an unprepared environment remains open.

## Work backward from what the balance requires

A surface carrying tension changes the slope of the parent geometry. That change forces the pressure **along** the surface to differ on the two sides, even though the pressure **across** it agrees. A single smooth population passing freely through the contact cannot supply this difference. The existing reflecting model allows different populations on either side.

We solved the shape and charged field together, worked out what the flow must carry, then sent the reconstructed paths through the pressure and momentum calculation. All seven required components agree to within $3\times10^{-13}$ at the sampled points. The paths continue moving through a stationary pattern.

| Earlier comparison setting | Resting balance | What happens after a small disturbance |
|---|---|---|
| 1, strongest tension | Would require negative pressure from the paths | Excluded for this background |
| 4 | Two positive flow patterns tested | The parent changes size and a local bend grows in both |
| 16, weakest tension | Four positive flow patterns tested | The parent changes size in all four. Local bending remains unresolved |
| Smooth charge boundary without separate tension | Existing passing flow | A distortion of the charge boundary grows slowly |

The numbers 1, 4 and 16 label comparison settings. Each uses its own inferred surface tension and cosmological coefficient. The model has yet to determine which boundary and flow a forming excitation would encounter.

![The two stationary parent profiles have a change of slope at the contact. For the two flows at setting 4 the amplitude of separation more than doubles in six optical time units.](../artifacts/systems/joint_equilibrium.png)

## Follow the same flow forward

**The first pressure response cancels the curvature force.** Moving through the existing pressure gradient gives exactly the opposite of the bare curvature term for the first bend. The remaining response depends on which paths arrive, how long they take to return and how the charged state and parent react. Two different patterns carrying the same resting stress give different growth rates. The amplitude of the separation doubles in about **4.33 or 5.28 optical time units** at setting 4. This calculation includes repeated returns and applies no external drive.

**Most of the size change belongs to the parent.** All six positive populations admit a growing size disturbance. For a small 1% increase in parent size along that motion, the contact would increase by about 1.018% at setting 4 or 1.005% at setting 16. This is a linear illustration. A change in the size of the whole environment alone cannot establish a loss of local binding.

**A charge boundary can move even with the same total charge in each half to first order.** In a separate comparison, we let the zero of charge density mark the boundary of the existing smooth state. A circle there changes its measured circumference. Its distortion doubles in about 3,830 optical time units. This test assigns no independent tension to that marker.

These times are rates in a restricted linear model. They give no physical electron lifetime. We checked changes in resolution, a coordinate displacement, the time slice used to compare charge and contact, and the geometry equations omitted when choosing coordinates. The full gravitational dynamics and nonlinear recovery remain open.

## What to carry forward

The next discriminating test is whether formation on a **moving parent** selects a flow that keeps the charge and its surroundings together. Use the parent size as a separate observable. Measure local separation and shape relative to it, and check the missing gravitational momentum and shape equations. Choosing among resting flows by the stability one wants would hide the unresolved physics.

- [Derive the common stationary state and reconstruct the flow](equilibrium_junction.md)
- [Derive the scale balance and follow a bend through all returns](equilibrium_response.md)
- [Test the smooth charge boundary](equilibrium_marker.md)
- [Reuse the saved results](BHSM_CONTINUE.md#continue-with-joint-equilibrium)
