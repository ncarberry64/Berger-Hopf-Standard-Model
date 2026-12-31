# A release with freely changing phases

[Main result](BHSM_TWO_CIRCULATIONS.md) · [Local equations](fifth_return.md) · [Measurement](../src/bhsm/systems/finite_regions.py) · [Phase comparison](../scripts/bhsm_free_drift.py) · [Recorded trajectories](../artifacts/systems/sixth_free_drift_24.npz)

## Same surface, independent time integration

Begin with the three primary magnitudes $(0.05985354,0.00092219,0.01074570)/16$ and phase offsets $(0.4,-0.7,1)$ radians. Start the smooth preparation at $t=-\pi$. Use the [original residual equations](../src/bhsm/systems/smooth_fields.py) and complete the switch at $t=0$. After that the particular history is a change of variables. No field is reset to the reference at a time step. Variations in the uniform scale, its momentum and the positive sky remain active. The numerical domain keeps spatial harmonics $m=0,1,2,3$ with their conjugates on a single active axis. This is a nonlinear time integration within that truncation.

The linear operators use the order-24 history with the full $62^2\times104$ ray integrals. The nonlinear optical remainders are evaluated on the smaller grids below. The first refinement changes both the preparation and the ray quadrature. Only the last comparison isolates time step size. No trial is initialized with the separately calculated sixth-degree mean. That distinction is important when interpreting the remaining energy and angular momentum defects.

| Record | Initial fields | Nonlinear optical grid | Steps per optical interval |
|---|---|---|---:|
| [First](../artifacts/systems/sixth_finite_regions_24.json) | cubic | $21^2\times44$ | 32 |
| [Refined](../artifacts/systems/sixth_finite_refined_24.json) | quartic | $25^2\times52$ | 32 |
| [Half time step](../artifacts/systems/sixth_finite_time_24.json) | quartic | $25^2\times52$ | 64 |

On each slice reconstruct the instantaneous metric, the spinors, the sky and its physical tangents. Integrate the volume profile to determine the two moving boundaries independently for each of two widths. The reference caps and sign conventions are the same as in [charged transport](two_cap_charge.md) and [passing transport](passing_regions.md). Reconstruct the finite angular means of the sky with the full exponential coframe. Use 32 latitude functions to read the optical moments and repeat with 25. The charged measurements use 96. This projection count and the number of optical nodes are distinct.

Integrate the volume-weighted mean lapse by cubic spline and find the optical times corresponding to the normal ages $0,2\pi,4\pi$. Integrate the lapse times each signal with its first value subtracted, then restore the constant. This retains small changes on a large stationary signal. Dropping every other sample gives a quadrature control. Only a new time integration with half the step tests the evolution itself.


## What changes after release

The entries are the second mean minus the first in model units. Sum the regions after projecting each current and passing moment onto its own local tangent. The two charged columns and the three passing columns have different scales.

| Release | High current, $10^{-9}$ | Low current, $10^{-9}$ | Narrow flow, $10^{-7}$ | Narrow pressure, $10^{-7}$ | Wider flow, $10^{-7}$ |
|---|---:|---:|---:|---:|---:|
| First | −2.194 | −0.749 | −7.072 | +9.192 | +2.260 |
| Refined | −1.970 | −0.679 | −7.276 | +9.179 | +1.682 |
| Half time step | −1.928 | −0.679 | −7.268 | +9.177 | +1.685 |
| Separate retarded expansion, sixth degree for current and fourth for passing moments | −1.922 | −0.677 | −7.190 | +9.087 | +1.678 |

On the finest run both currents stay between 0.457425 and 0.457431 at the recorded slices. Their first means sum to 0.91485539. The change in this sum, $-2.60655\times10^{-9}$, agrees in sign and to within 0.30% of the size of the independent expansion's change. Its size changes by 1.58% of the refined value on halving the step.

Two controls help interpret that comparison.

- Repeat the proper clock inversion and the integrals with splines of degrees 5, 7, 9 and 11. At 32 steps in the refined calculation the combined decline changes from 2.6483 to 2.5975–2.6075 in units of $10^{-9}$. At 64 steps it changes from 2.6066 to 2.6053–2.6055. Sampling and integration account for an appreciable part of the time-step sensitivity. All tested choices preserve both current signs and the opposite changes in narrow and wider flow.
- At 32 optical profile functions the small low-side change in directed flow on the first release is $+1.986\times10^{-8}$. With 25 functions it becomes $-5.781\times10^{-9}$. On the finest release these values are $+9.161\times10^{-10}$ and $+7.736\times10^{-10}$ respectively. The pair and the neighboring bands give a more reliable comparison than the weak gain of one side.

## Test for strict synchronization

Project the first spatial harmonic of the matter columns onto the same three scaled basis columns as the [autonomous equation](region_norm.md). Use the pseudoinverse directly on each stored slice. The projected phase combination $\psi=2\arg b_3-\arg b_1-\arg b_2$ cancels an overall rotation and the three integer carrier frequencies. Remove the carriers before unwrapping the individual phases. The endpoints below are separated by $4\pi$ of **optical** time, so they are the complete circuit marks, slightly different from the normal-time endpoints of the means.

| History | Net change of $\psi$, radians | Growth of $\|b\|$ |
|---|---:|---:|
| Projected equations, primary 16 | +0.006116 | 0.30525% |
| Earlier finite release, primary 16, circuit marks only | +0.006200 | 0.30509% |
| Projected equations, primary 24 | +0.006432 | 0.30524% |
| First finite release, primary 24 | +0.006430 | 0.30514% |
| Refined | +0.006438 | 0.30518% |
| Half time step | +0.006435 | 0.30518% |

The measured phase changes are small but resolved under time refinement. Each recorded increase of the projected norm is positive. The largest relative difference from the order-24 projected trajectory among the three complex components on the finest run is $3.34\times10^{-4}$. The relative phase is free to drift. The two intervals cannot distinguish eventual phase locking from persistent drift.

## Check the equations left out of the solve

The [independent variation of the action](../src/bhsm/systems/parent_audit.py) restores the three omitted mean equations at each circuit mark. The first numeric column gives the largest absolute departure from the stationary equations in their own units. The dipole column uses all time steps. The signed charge column uses both spinors on the entire surface.

| Release | Energy or rotation residual | Dipole residual | Maximum absolute signed charge | Span of passing inventory |
|---|---:|---:|---:|---:|
| First | $6.22\times10^{-6}$ | $7.82\times10^{-7}$ | $9.88\times10^{-8}$ | $2.25\times10^{-10}$ |
| Refined | $1.76\times10^{-7}$ | $6.28\times10^{-7}$ | $7.81\times10^{-11}$ | $2.25\times10^{-10}$ |
| Half time step | $1.76\times10^{-7}$ | $6.31\times10^{-7}$ | $7.85\times10^{-11}$ | $2.18\times10^{-10}$ |

The common scale is free. In the last trial its fractional change from reference reaches $1.58\times10^{-8}$ at the second optical mark. The canonical momentum there is $-1.27\times10^{-4}$. Even maximizing the energy equation over the uniform expansion rate alone, with the other fields fixed, leaves a negative maximum at all three marks, from $-1.118$ to $-1.099$ in units of $10^{-7}$. A different expansion speed alone cannot close the constraints on these slices.

These residuals and the current differences refer to different equations and units. No bound on the current error follows from these residuals. Time refinement has little effect on the remaining energy and rotation defects. The numerical evidence concerns the direction of change in the tested truncations, with no demonstrated bound on the corresponding error in a fully constrained evolution.

[Full replay instructions](BHSM_CONTINUE.md#continue-with-both-circulation-regions) · [Tests](../tests/test_systems_finite_regions.py) · [Free phases](../artifacts/systems/sixth_free_drift_24.json)
