# Can the excitation and surrounding flow sustain each other?

[System](BHSM_SYSTEM.md) · [Previous geometry study](BHSM_SELF_ORGANIZATION.md) · [Results and restart](../artifacts/systems/cycle_test.json) · [Continue](BHSM_CONTINUE.md#continue-with-the-cycle-test)

**Follow-up.** The [joint recurrence study](BHSM_RECURRENCE.md) resumes at trip 37 and finds separated charge through trip 288 while the angular and pressure oscillations still cost energy.

**Energy travels both ways. The observed rhythm still costs energy on every trip.** In the finite optical model, the dominant oscillation of the angular momentum distribution cannot persist indefinitely on a finite energy budget. A different motion could still emerge. This study continues `782d841e`.

Norman P. Carberry’s BHSM proposal gives the moving spacetime around an excitation an active role in sustaining it. The calculation tests that idea using returning optical paths, a moving layer and a charged pair with electromagnetic feedback. The paths are a mathematical representation of the proposed flow. Their identification with physical spacetime and the excitation’s identification with an electron remain open.

## Work backward from a complete cycle

If the excitation, fields, material and incoming flow all come back to the same state, their combined energy must return too. The previous work balance includes two nonnegative transfers out of organized motion. One comes from angular mismatch when the rays meet the layer. The other comes from shear. Without a new supply of work both must vanish throughout an exact cycle. Energy can still move between the excitation and parent during a trip.

The [angular calculation](cycle_source.md) gives a strict timing rule. A trip takes $T=2\pi$ in optical time. In a lossless repeat, **the component of angular momentum density that oscillates twice per trip must vanish in every retained spatial direction**. It forces the incoming flow out of step with the material. Moving other parts of the layer cannot cancel it. This is a restriction on how momentum is distributed. It does not say an electric field must stop oscillating or a particle must lose its charge.

There is a stronger [finite energy result](cycle_drag.md). Measure that same component over a sliding window one trip long. With bounded source and finite total mixing loss, its magnitude must tend to zero, even when the motion never becomes exactly periodic. The result allows a constant differential and other frequencies under specific conditions. It gives no decay time.

## Look back at the saved motion

The [archived sample comparison](cycle_record.md) uses all eight earlier histories. In the six long records the source and charge contrast agree most closely after one trip. The local flow probe agrees most closely after about 1.41 trips among the scanned intervals. No common period closes the work balance. Timing differences alone would be insufficient to decide the question.

The [charged-level calculation](cycle_beat.md) explains why the excluded rhythm appears. The starting geometry combines charged levels whose optical frequencies differ by two. Their interference already produces nearly the observed oscillation before any feedback is included in that comparison. Across the four saved winding choices the twice-per-trip component accounts for over 99.3% of the variation in the leading angular momentum reading on each sampled flight. This fraction measures variation in one observable only.

For the sixth trip at winding five, maintaining just the measured leading coefficient in a periodic response would cost at least **0.02479 units per trip** at angular degree seven. The [minimum work calculation](cycle_drag.md#a-sharp-price-for-maintaining-the-second-harmonic) allows every other spatial component to adjust. It concerns sustained operation. Early on, previously stored waves can supply or take up part of that work.

## Start with the material and flow moving together

A new release tests whether the earlier loss was caused by the material initially being at rest while the incoming flow was moving. Both now start at their common rigid speed with the same conserved angular momentum. The layer has no initial slip and no initial shear. There is no chosen circulating state or imposed ending. The initial energy is slightly lower because the initial mismatch has been removed.

![The net exchange changes direction across 36 trips. Mixing accumulates while the main momentum beat stays well above zero.](../artifacts/systems/cycle_test.png)

| Over 36 trips at winding five | Optical energy units |
|---|---:|
| Given by the charged excitation and field, sampled | 2.22228 |
| Received back, sampled | 1.00369 |
| **Net transferred to the parent** | **1.21859** |
| Transferred out of ordered motion by angular mixing | 1.03819 |
| Transferred out by shear mixing | 0.00099 |
| Increase in stored environmental energy | 0.17941 |

The first two rows are gross transfers. Their difference equals the sum of the last three rows to rounding. Mixing measures energy leaving the ordered motion represented here. The equations do not provide a path that returns this mixed energy to the excitation.

The parent gave back more than it took on **13 of 36 trips**, including the last two. On trip 36 it returned a net 0.03103 while mixing took 0.02635. Previously stored environmental energy decreased by 0.05739. This is why looking only at the final upswing could suggest a recovery that the full accounting does not support.

The main angular coefficient changed from 6.059 on the first trip to 5.433 on the last. The [charged-state bound](cycle_beat.md#how-much-can-the-response-change-in-a-flight) estimates a minimum above 4.66 throughout all 36 measured flights. Both [shear pressure conditions](cycle_shear.md) also miss on every flight. These numerical checks cover a finite time, with a resolution comparison over the first four trips. Nothing here extrapolates the observed rate of change to a particle lifetime.

## What remains possible

At four oscillations per trip a single spatial combination of the angular source survives the lossless conditions. There is an [explicit angular solution](cycle_source.md#an-explicit-fourth-harmonic) that exchanges energy reversibly. Other harmonics are also allowed. The [pressure response](cycle_shear.md) places independent conditions on the same charged motion. An allowed angular waveform alone is insufficient to close the whole system.

The next decisive question is whether the coupled charged and Maxwell dynamics can redistribute the initial mixture of levels into an allowed motion while maintaining a nonzero mean differential. Check the accessible states against both timing rules and measure recovery under disturbance. If the original beat is to remain, a parent process must replace the calculated losses and account for its own energy. This comparison supplies no such process.

The [calculation and continuation instructions](cycle_beat.md#continue-the-history-without-replay) retain the state and incoming history needed to advance from trip 36. The [driver](../scripts/bhsm_cycle_test.py) checks the saved inputs. Reproduce the study with `python scripts/bhsm_cycle_test.py --check` and `python scripts/plot_bhsm_cycle_test.py --check`.
