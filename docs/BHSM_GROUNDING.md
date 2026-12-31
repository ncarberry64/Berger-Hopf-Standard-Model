# Can magnetic reconnection ground a disturbance in BHSM?

[Next test of encapsulation](BHSM_ENCAPSULATION.md) · [System](BHSM_SYSTEM.md) · [Continue at trip 1432](BHSM_CONTINUE.md#continue-with-grounding) · [Data](../artifacts/systems/grounding.json) · [Five restarts](../artifacts/systems/grounding_history.json)

**The model shows a two-way transfer of energy and momentum. It has yet to show that magnetic reconnection selectively removes a disturbance and stabilizes the electron.** The parent gains energy over the new trip. The magnetic field also gains energy. Most of the work going to the parent comes from the unequal rotation of the charged matter and its surroundings.

Norman P. Carberry's grounding hypothesis gives us a specific question. When the seed disturbs its surrounding spacetime, can the magnetic pattern reorganize so the parent takes up the disturbance and returns the right pressure to hold the seed in place? We treat the circulating charged state as a candidate electron. The test leaves its identity and stability open.

## Work backward from a stable electron

A grounding mechanism has to explain why a displaced shape comes back, where the energy and momentum go and how the surrounding charge stays separated. We used the [existing condition for a bounded distortion](seed_balance.md#the-exact-condition-for-bounded-motion) before looking at the next return.

The longest bend of the model loop lowers its curvature energy as it grows. If the loop starts displaced and at rest with no incoming disturbance, draining energy alone lets that bend grow. For a temporary connection to leave the loop on a bounded trajectory, it must **supply at least one unit of work to the bend** in the normalization of this test and do so with the right timing. A permanent passive connection needs to retain a restoring force when motion stops. The [pressure proof](grounding_stability.md) gives the exact threshold for this linear comparison. Its units are separate from those of the moving charged state.

## Follow the transfer forward

Starting at `4e6f5012`, we reused the [field connection tests](field_reconnection.md), the five states at trip 1431 and the existing formation calculations. We advanced only the next trip. The four comparison histories keep their original disturbances and their own returning waves.

![Four reversals of the central magnetic field, two-way energy exchange and different responses to two pairs of disturbances](../artifacts/systems/grounding.png)

* **What changed at the center.** Four times the magnetic field on the central surface went through zero and reversed. A smooth flow carrying the magnetic field along cannot produce these crossings in the retained geometry. At two crossings energy moved toward the parent. At the other two it moved back. Symmetry makes the electromagnetic energy flux through the center itself zero. A physical reconnection site and a mechanism identifying it with spacetime grounding remain to be found.
* **What the parent received.** In optical units the charged system gave up 0.0050604 net. The parent retained 0.0044736, about 88% of that net amount. The contact equations registered the rest as losses. The model does not say where those losses ultimately go. Magnetic pressure pushed the parent into motion, but matter and elastic forces were much larger. The angular momentum exchanges balanced within the charged system and within the parent separately. The parent acquired no net spin from the charged system.
* **What stayed near the seed.** The [half-occupation region](grounding_local.md) sent field energy outward at the starting instant. Over the full return it received field energy. Its enclosed charge stayed between about 0.493 and 0.500 on the sampled trajectory. The region is a way to follow charge. It has no separate wall force.
* **What recovered.** All four disturbances came slightly closer in the parent's deformation. Their electromagnetic fields showed a split. The energy of the difference from the original fell about 0.91% for two disturbances and rose about 0.83% for the other two. The two trials that started with extra charged energy increased that excess. Losing energy overall did not preferentially remove the disturbance.

The [trip 1431 balances](grounding_parent.md) show how electric energy feeds the growing magnetic field. The [full return](grounding_cycle.md) separates the work of changing magnetic strength from the work of changing its pattern. The pattern helped reduce the mechanical difference for one pair and opposed that reduction for the other. These comparisons use fixed optical equations and a single additional trip. They do not establish a physical electron, long-time stability or a causal role for reconnection.

## What is missing

The occupied calculation averages away variation around the two angular directions. It can exchange energy and move the parent, yet it cannot supply the measured reaction to the longest angular bend because that bend is absent. The separate loop calculation tells us exactly what the reaction would have to achieve.

The next calculation should keep both angular phases of the distortion in the charge, current and incoming flow. Derive the change in magnetic pressure on both sides of the moving contact and the opposite impulse in the parent. Use the resulting force history in the bounded-motion test, with no chosen pulse, fitted spring or fresh incoming energy. The decisive observation is whether the same response brings both bends back while retaining localized charge and accounting for the energy that returns.
