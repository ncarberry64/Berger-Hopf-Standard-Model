# Does the parent deform enough to restore the excitation?

[System](BHSM_SYSTEM.md) · [Continue](BHSM_CONTINUE.md#continue-with-deformation) · [Earlier timing test](BHSM_TIMING.md) · [Numerical record](../artifacts/systems/deformation.json) · [Verify](../scripts/bhsm_deformation.py)

**The parent redistributes pressure in a way that slows the disturbance. The disturbance still grows near the smooth equilibrium.** In this calculation the parent changes very little in total volume. Its local response is much larger. The surface separating the two signs of charge bends, and the passing flow shifts its timing relative to that surface.

Starting at `6dffbdb1`, the test was whether the pressure and momentum already measured would generate the missing shapes, satisfy an unused gravity equation and turn growth into recovery. The first two checks succeed numerically in the chosen projection. The third remains open at finite amplitude.

![The charge boundary bends in both directions. At amplitude 0.010 the boundary disturbance grows at 88.8 percent of its original rate and the aligned passing flow at 52.2 percent.](../artifacts/systems/deformation.png)

The [Berger and Hopf checks](BHSM_BERGER_HOPF.md) separate the historical internal mass input from the spatial Hopf flow. They identify the two axial mean shapes and test the effect of holding them fixed.

## What changed

The [joint calculation](deformation_solve.md) keeps the smooth opposed charged pair and the original population of passing paths. A wave in either direction produces a change in the angular average and a pattern repeating twice around that direction. Where the two waves overlap they also drive patterns along the sum and difference of the angles. The saved path loads provide part of the force. The charged state, electric and magnetic fields, gravity and the response of the paths to the changing geometry supply the rest.

The angular average varies with position across the parent. It has the largest shear response. The [proper volume and surface area](deformation_size.md) show why a uniform squeeze would miss the effect. For a dimensionless growing amplitude $a$ per axis, the fractional volume change begins at $-1.36\times10^{-7}a^2$ and the fractional area change of the charge boundary at $-0.09001a^2$. Motion of the boundary through the parent contributes to that area change. The figure shows the second-order coefficient of its intrinsic curvature on the chosen time slice.

Allowing the five shapes to [act back on the original motion](deformation_return.md) brings the unused spatial gravity equation much closer to balance. Its mismatch per unit cubed amplitude falls from $6.48\times10^{-4}$ in the restricted calculation to $1.75\times10^{-10}$ on the finest grid. The average and the doubled pattern contribute with opposing signs. Neither can be dropped. The two mixed patterns matter for the final cancellation. No adjustment to the clock, damping or pressure was fitted to this test.

## What still grows

At $a=0.010$ the cubic approximation gives the following **instantaneous growth rates** relative to the linear rate. These are estimates at a small amplitude, with no conversion to a physical electron size or lifetime.

| Signal | Fraction of initial growth rate | Change in frequency on the first axis |
|---|---:|---:|
| Leading charged component | 88.72% | −0.00002028 |
| Proper circumference on the moving charge boundary | 88.85% | −0.00002515 |
| Passing density aligned with its starting pattern | 52.19% | +0.00016415 |

The [charge on the positive side](deformation_marker.md) changes from $0.968722$ by about $-0.00003145$ at that amplitude. About 99.99675% of its initial value remains. Both charged columns keep their integrated norms to the accuracy of the calculation. A small change in charge separation can coexist with growth of a bend.

The boundary and the flow shift in opposite directions in frequency. Extending the lowest correction alone would put zero growth near 0.02995 for the boundary and 0.01446 for the flow. The correction to their relative motion is already as large as the leading term at 0.02227, well before the apparent boundary stop. **Neither extrapolation establishes a stable state.** The parent slows growth without reversing it in the small range tested.

## Scope and next test

The calculation follows one growing contribution in both angular directions. It assumes the smooth stationary state, fixed inventories and no freely added second-order waves. It does not show how formation selects that state, identify the charge zero with a material wall, or settle whether the growth ends in a different bounded motion. No measured particle data enter. The earlier five histories remain at trip 1432.

[Resume from the stored fields](deformation_return.md#resume-from-the-fields). The next test is to follow the coupled motion to larger amplitude with the independent energy, momentum and charge checks active. If a persistent state appears, disturb it and check whether localization and the motion relative to the flow recover.
