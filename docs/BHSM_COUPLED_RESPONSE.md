# Does the excitation recover when the parent can shear?

[System](BHSM_SYSTEM.md) · [Continue](BHSM_CONTINUE.md#continue-with-coupled-response) · [Derivation and checks](coupled_response.md) · [Saved results](../artifacts/systems/coupled_response.json) · [Reproduce](../scripts/bhsm_coupled_response.py)

The [timing follow-up](BHSM_TIMING.md) finds a reduction in growth at small amplitude. It also identifies an [additional budget condition](timing_constraints.md) on the phase release and tests the [missing spatial equation](timing_feedback.md#an-independent-equation-fails).

**The charged pattern nearly returns after one circuit. The combined state fails the longer recovery test in this model.** A small part of the disturbance grows in both angular directions. The parent and the charged motion carry opposite changes in angular momentum, so their total can stay steady while the pattern changes.

## What we asked the model to do

BHSM proposes that the seed, the surrounding spacetime and the moving parent together sustain a particle. A useful test is to disturb one part and see whether all three stay together, allowing for continuing oscillation.

Start with the smooth balanced state from [the earlier calculation](BHSM_EVOLVING_FLOW.md). Change only the phases of its charged components and let the constraints set the initial motion of the geometry. Initially the charge density, current, electromagnetic waves and passing flow are unchanged. The change in pressure starts the parent deforming. Both ways of shearing the parent, both angular directions, the electric and magnetic fields and the returning flow now react to one another in one calculation. No return pulse is supplied.

![After one circuit the charge boundary is at 0.12 percent of its peak distortion and the passing flow is at 76.54 percent. A small contribution doubles every 97.8 optical circuits.](../artifacts/systems/coupled_response.png)

## Why the first return is misleading

The marker is the length of a circle where the signed charge changes sign. After a reference circuit its distortion is down to **0.12%** of its sampled peak. Both magnetic signals are near **0.3%** and the transverse electric signals are below **0.5%**. The disturbance in the density of the passing paths is still at **76.54%** of its own peak. Those percentages compare amplitudes. They do not describe how much energy remains.

Following the motion backward from the fastest growing pattern identifies a charged transition and a passing pattern that almost match in timing. [Tracking the angular exchange](coupled_response.md#how-the-angular-transfer-balances) shows the parent geometry links them. In the growing pattern, each takes up almost exactly the angular change the other gives up. The electromagnetic waves carry a smaller share of that exchange.

The original release actually starts this motion. Two calculations agree on its tiny initial size. **Only that component doubles about every 98 optical circuits.** Its growth rate holds steady as more spatial detail is included. Additional weaker motions still depend on the resolution. A reference circuit is a time unit in this model. It supplies no electron lifetime.

## What the result decides

- The [first shear](formation_shear.md) was bounded in the leading radiation approximation. Following the full set of retained fields exposes a growing relative motion. Balanced total energy and angular momentum alone cannot certify restoration.
- The calculation assumes an already balanced smooth population. The [formation obstacle](formation_inventory.md) for the saved starting patterns still applies. A zero of charge is a useful marker here. Its identification with the physical edge of an excitation remains open.
- The first angular variations evolve independently by symmetry. The next question is whether their joint deformation at higher order changes the timing enough to limit growth while keeping the charge localized. That requires following the change in the mean geometry and the mixed angular patterns with the same pressure and momentum accounting.

The [mathematical record](coupled_response.md) gives the launch correction, independent growth check, directional transfers and resolution tests. The [continuation instructions](BHSM_CONTINUE.md#continue-with-coupled-response) identify the saved patterns and the limits on their use.
