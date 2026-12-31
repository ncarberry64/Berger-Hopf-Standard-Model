# Does the changing parent adjust the timing enough for recovery?

[System](BHSM_SYSTEM.md) · [Continue](BHSM_CONTINUE.md#continue-with-timing) · [Calculation](timing_feedback.md) · [Saved results](../artifacts/systems/timing.json) · [Verify](../scripts/bhsm_timing.py)

The [next calculation](BHSM_DEFORMATION.md) includes the average and angular changes required by the pressure. It resolves the gravity mismatch numerically and measures the moving charge boundary. The results below isolate the earlier, restricted response.

**The parent changes the timing in a way that slows the growing disturbance. We still cannot establish a stable particle.** The strongest effect in the calculation comes from the way passing flow redistributes pressure around the excitation.

## What changes together

In the [previous study](BHSM_COUPLED_RESPONSE.md), a small change in charged motion and a disturbance in the surrounding flow grew together. Here we follow that growing part. The parent bends, passing paths change direction and the changed pattern pushes back on the parent. We let the same equations return that force to the charged motion, electromagnetic fields and both angular directions.

The charge and the surrounding pattern start with the same timing. As the disturbance grows, they drift apart. In the first direction the charged frequency moves down and the flow frequency moves up. In the other direction those shifts reverse. The [first nonlinear calculation](timing_feedback.md) finds that both growth rates decrease. The mean redistribution supplies the largest reduction. A pressure pattern repeating twice around the circle offsets part of it.

![The charge and passing-flow growth rates fall to 84.2 and 55.4 percent of the initial rate at a charged amplitude of 0.010 per axis. Their frequencies shift in opposite directions.](../artifacts/systems/timing.png)

The chart isolates the effect of [repeatedly redirecting the passing flow](timing_series.md). At a normalized charged amplitude of 0.010 per axis the disturbance in charged motion is growing **15.8% more slowly**. The part of the flow still aligned with its original pattern is growing **44.6% more slowly**. Both are still increasing. These are rates in a small-amplitude model, with no conversion to a physical electron size or lifetime.

## Why the apparent stopping point is unreliable

The first correction suggests the charged growth might stop near 0.0255 in these units. At that size successive corrections disagree about the direction of change of the surrounding pattern. More importantly, the new pressure loads require changes in the average parent shape and in the patterns formed by combining the two angular directions. Omitting those changes leaves an [independent gravity equation](timing_feedback.md#an-independent-equation-fails) out of balance, even though the restricted calculation conserves energy and both angular momenta.

The [starting conditions also need care](timing_constraints.md). A pure phase change by itself fails the next energy and angular checks on a closed parent with fixed inventory. Allowing the parent to shear at launch can satisfy those checks while leaving nearly all the growing motion present. Special initial phases can cancel this one contribution. No rule selecting those phases has been derived.

## Where to continue

The [joint deformation solve](deformation_solve.md) uses these [pressure and momentum profiles](timing_pressure.md) with the charged, field and gravitational terms. The [saved test of the missing equation](timing_feedback.md#reuse-the-forced-solution) checks the resulting change without repeating the earlier frequency search. [Continue with the deformed fields](deformation_return.md#resume-from-the-fields).

All five histories remain at trip 1432. This calculation starts with a smooth balanced state and its growing disturbance. Whether formation prepares that state and whether a different bounded state exists remain open.
