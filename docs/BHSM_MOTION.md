# Can the parent supply the time needed for recovery?

[Whole system](BHSM_SYSTEM.md) · [Charged passage](BHSM_PASSAGE.md) · [Reproduce or continue](BHSM_CONTINUE.md#continue-with-parent-motion-and-recovery) · [Calculation](../scripts/bhsm_motion.py) · [Saved trajectories](../artifacts/systems/motion.json)

**The round comparison for the spacetime differential does not generate the recovery timing.** Its averaged equation gives continuous contraction or continuous expansion. The charged field changes the speed, but positive added energy cannot cause the required turnaround. A separate geometry that does turn crosses the resonances too quickly to load the field appreciably. A local constraint also fails before the first match under the round assumptions. See the [author’s clarification](BHSM_LOCAL_GEOMETRY.md) on the underlying energy geometry.

These conclusions concern the specified motion and the retained charged states. BHSM still allows changes in shape, flows between regions, incoming fields and other preparations. The full parent trajectory remains open.

## First look back at the apparent recovery

Checkpoint `30ba0335` imposed a sequence of stops. A change in the pause at maximum expansion then gave a large difference in recovery. To isolate what the parent actually returns, start at the inward encounter with the **saved complex amplitudes**, including their phase. Recompute the contracting speed from the energy constraint and let the system move without a hold. This test grants that the earlier preparation has already been made.

| Incoming state from the earlier test | Starting heavy probability on inward arrival | Final probability under free contraction | Final probability with earlier imposed timing |
|---|---:|---:|---:|
| Tau, immediate turn | 48.921% | 48.871% | 5.927% |
| Tau, delayed turn | 49.759% | 49.809% | 94.086% |
| Muon, immediate turn | 49.923% | 49.922% | 1.639% |
| Muon, delayed turn | 49.981% | 49.981% | 98.361% |

The incoming phase still changes the direction of the small transfer. It cannot supply the missing time. With that same incoming field population and a scalar amplitude at least 99% of its reference value, the [phase-independent bound](parent_dynamics.md#a-bound-independent-of-return-phase) puts the delayed tau return below **54.11%** and the muon return below **54.82%** for any incoming phase in this mean comparison.

### Energy can come back without rebuilding the particle

In the delayed tau trial, field energy rises from 0.94487 to 2.79996 in units of inverse reference radius. Contraction supplies 1.85490. The net internal gain of the field is only 0.00019 and the scalar contribution has magnitude below $10^{-9}$. The field probability actually falls slightly. Compression raises the energy of the excitation that is still there. Very little returns to the starting particle.

## Then follow the motion forward

We reused the saved charged response, weights, scalar normalization, cap constraint and cycle samples. The new calculation evolves a charge-balanced pair in a rotational average, with one common radial scalar and through it a changing mass. Both the pressure and the scalar force come from the same energy matrix. The numerical experiment omits interactions between the conjugate copies and does not solve their complete local junction. The [pressure calculation](parent_pressure.md) also tests the derivatives against 100 previously saved states.

1. **Keep the archived direction.** The saved cap starts contracting. Adding the charged state changes the speed. The [averaged constraint](parent_dynamics.md#recover-the-mean-without-evolving-the-old-cap-again) has a strictly positive speed floor at every positive radius for nonnegative added energy. The contracting branch cannot reverse into the outward trip. The numerical check follows the first 5% contraction.
2. **Grant an expanding start.** Reverse the initial direction as a separate test. Stop observing just beyond the later free matches. Both families pass through the field match. The tau reaches it after 3.541 conformal time units, the muon after 4.773. Over the entire observed expansion the largest sampled field probabilities are $8.57\times10^{-7}$ and $8.49\times10^{-9}$. There is no subsequent turn on this branch. The earlier delayed return probes therefore cannot be appended to this expansion as one natural orbit.
3. **Grant a geometry that turns.** The separate four-dimensional closed comparison at strength 1 reaches both tau matches and returns. The muon turns too early at that strength. Raising the comparison strength to 256 allows a muon round trip. Across the four long excursions, the original particle finishes with more than 99.999% probability. The field was scarcely populated. This is persistence through a fast passage.

For comparison, even the most favorable three-mode transfer at fixed scalar, beginning with an empty field and staying at or above the starting radius, needs at least 126 conformal units for half loading in the tau case and 148 for the muon. The [residence calculation](parent_residence.md) shows why a slow interval in the four-dimensional comparison requires a special pressure balance. The [coupled calculation](parent_dynamics.md) gives the separate cap and scalar equations, pressure sign, time units, alternative normalization and checks.

## The missing response is spatial

An average hides where the energy sits. The [local test](parent_clock.md) combines three existing variations of the parent clock. It cancels every uniform contribution and every source confined to the median. The material inside the cap still produces a nonzero response. A pattern of uneven expansion that retains its shape and dilutes according to the archived law can balance this particular condition at only one radius.

Even allowing the available positive energy and shear to move freely between regions, the [two-cap budget](parent_dynamics.md#test-the-available-energy-against-a-local-equation) fails early. For the larger of the two tested tau source weights, the largest possible radius is **1.45 times the initial radius** if the contents gain no net energy. The first field match requires **2.06 times the initial radius**. This is a limit on the round description, without a prediction that the physical surface stops there.

The separate nonround cycle samples span about 1.019 times their initial radius. They describe a symmetric massless branch. Their time coordinate and reset cannot simply be assigned to a massive particle.

## What would change the conclusion?

The [nonround continuation](BHSM_NONROUND.md) tests the changing shape and radial flow with the saved outgoing geometry. It balances the local equations in the retained modes and measures the return from the incoming fields. The initial charged junction and a duration that holds as spatial resolution increases remain open.

The numerical record includes 14 conditional histories. The [trajectory checks](../tests/test_systems_parent_dynamics.py) compare an independent scalar and field integration with the tabulated solver. The [integration tests](../tests/test_systems_motion.py) verify the inherited states, work and local bounds. No physical decay or recovery rate follows from these controls. The 18 release requirements and frozen predictions remain unchanged.
