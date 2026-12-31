# Does the differential return relative to the moving hypersphere?

[Calculation](parent_frame.md) · [Reproduction](BHSM_CONTINUE.md#continue-with-the-moving-parent) · [Previous result](BHSM_FIFTH_RETURN.md) · [Fourth-order background](BHSM_FOURTH_MEAN.md)

**The two charged populations hold their totals while their spatial organization changes.** Common expansion accounts for most of the striking third-circuit difference from a stationary parent. A smaller change in the differential remains when we follow the moving surface, measure the fields at equal elapsed time and allow one common rotation. None of the sampled states from the first circuit through the third returns as a whole.

Norman P. Carberry's proposal allows a pattern to persist as its constituents change. Exact recurrence is a stronger demand. The calculation leaves open whether the differential can settle into a bounded, freely changing state over many circuits. All times here belong to the one surface. There is no clock in the seed.

## What changed in the comparison

On the [original run](../artifacts/systems/parent_long_16.json), at exactly the same third-circuit events, changing the comparison from a stationary parent to the volume scale of the moving parent reduces the charge mismatch bound from 94.983% to 1.1715%. For the electric and magnetic fields together the change is from 93.297% to 0.9848%. The first number in each pair was measured against a small initial contrast. It never measured how much charge or energy disappeared.

The volume and its conjugate momentum remain dynamical. Only after evolution do we ask how much shape is left when lengths are expressed relative to the whole surface. This choice preserves every spatially varying part of the mean. It cannot identify a unique surrounding environment in an inhomogeneous universe.

## Letting the background respond from the start

Use 1/64 of the inherited three reference amplitudes. All three phases start at zero and then evolve freely. Retain the previous smooth half-circuit preparation and include the saved fourth-order mean and second harmonic in the initial history. Integrate the coupled charged fields, electromagnetic field, metric and positive angular distribution together. The preparation ends at time zero. No reservoir, phase lock, removal of the growing mode, population adjustment or reset is used in the measured interval.

The table uses [21 nodes per optical action, 44 flight points and 32 time steps per circuit](../artifacts/systems/parent_quartic_16.json). Each entry is a lower bound on the resolved distance from the initial contrast, in percent of its initial norm. No rotation of the entire pattern about the active axis can remove this much change.

| Field in units of the moving parent | First circuit | Second | Third |
|---|---:|---:|---:|
| Proper charge density | 0.3881% | 0.7786% | 1.1715% |
| Electric and magnetic fields | 0.3262% | 0.6544% | 0.9848% |
| Surface shear | 0.6326% | 1.2696% | 1.8971% |
| Brightness seen by local normals, norm change only | 0.2622% | 0.5264% | 0.7926% |

The two spin-density bounds at the third circuit are 1.4371% and 0.4073%. Even if each profile is first scaled to unit norm, the charge, electromagnetic and shear bounds are 0.4953%, 0.5484% and 0.5506%. The changes therefore include redistribution within the profiles. Between the first and third circuits, at every sampled step at least one of charge, field or shear differs by 0.6325% or more. The optical test uses the change in its physical contrast norm, a weaker necessary condition than comparing all directions individually.

The combination $2\phi_3-\phi_1-\phi_2$ cancels a common rotation and the integer carrier frequencies. It slipped by 0.003047, 0.006093 and 0.009142 radians. The three projected magnitudes grew by 0.4071%, 0.2961% and 2.1475% after three trips. The linear calculation alone gives 0.4072%, 0.2960% and 2.1482%. This small-amplitude evolution offers little leverage on nonlinear saturation.

### Clocks and local observers

At elapsed volume-mean normal time $6\pi$ the complete simultaneous comparison gives 1.1702% for charge, 0.9832% for the field pair and 1.8972% for shear. The optical coordinate time is 18.849503874. Twelve observers following the normals reach their own age $6\pi$ at coordinate times between 18.849503524 and 18.849503532. Their scalar readings, compared point by point along the trajectories, differ collectively by 0.797%, 0.790% and 2.028% for charge contrast, field contrast magnitude and shear magnitude. These readings are an independent check with different sampling and no fitted rotation. Conserved totals always use simultaneous slices.

### What the improved launch fixes

In the previous cubic preparation the separate charged populations started below one by $4.10\times10^{-10}$ and $3.24\times10^{-11}$. With the fourth-order history their differences from one are $+6.44\times10^{-15}$ and $-1.33\times10^{-15}$. Each drifts by at most $2.23\times10^{-16}$ over three circuits at the sampled times. The intensity stays above 98.90% of the original intensity on the sampled optical grid. At circuit marks the relative optical inventory changes by less than $6\times10^{-14}$ from its prepared value. Positivity follows from logarithmic transport. The population check also tests the consistency of the prepared data.

| History and angular grid | Initial uniform energy residual | Largest rotation residual at launch | Largest omitted scale dipole during run |
|---|---:|---:|---:|
| Cubic, 21 × 44 | $-2.219\times10^{-8}$ | $1.50\times10^{-8}$ | $1.61\times10^{-9}$ |
| Fourth order, 21 × 44 | $+2.361\times10^{-11}$ | $9.88\times10^{-10}$ | $1.78\times10^{-9}$ |
| [Fourth order, 25 × 52, two circuits](../artifacts/systems/parent_angular_16.json) | $-7.275\times10^{-11}$ | $2.61\times10^{-11}$ | $5.96\times10^{-10}$ |

These are absolute residuals in the original basis. The finer run reproduces the two-circuit charge, field and shear bounds to within 0.00004 percentage points. The energy row changes sign. Solving that row by choosing an expansion speed would make the choice depend on the grid. The finite evolution still omits four independent equations, so full dynamical balance remains unverified.

## Why the large expansion is inconclusive

On the original run the uniform component grew by a factor of 7427.78 between the second and third trips. The independent freely growing solution of the same time discretization predicts 7427.46. Its extrapolated starting coefficient would be $2.02\times10^{-16}$. This is close to floating-point precision. The extrapolation cannot distinguish accumulated numerical error, errors in forming the starting state or higher-order physical forcing.

At a common 17 × 36 resolution, adding [a negative](../artifacts/systems/parent_minus_16.json) or [a positive](../artifacts/systems/parent_plus_16.json) $2^{-51}$ of the full linear growing mode at launch changes the final uniform coefficient from $-1.0050\times10^{-4}$ to $+2.6367\times10^{-4}$. In the two runs the moving charge bounds are 1.17137% and 1.17133%. Shear responds more, at 1.9318% and 1.8624%. Local change survives expansion in either direction. The large sensitivity of the whole still matters physically.

[Halving the time step](../artifacts/systems/parent_time_16.json) for the original 21 × 44 history changes the third charge bound by 0.000002 percentage points. The corresponding shear bound moves from 1.8953% to 1.8967%. The [17 × 36 time control](../artifacts/systems/parent_fine_16.json) has larger rotation errors. A [fourfold stronger, different-phase run](../artifacts/systems/parent_mixed_16.json) also misses return after two circuits, with much larger constraint errors. Neither is an independent verification at full strength. The previous failed unit launch stands.

## Where to go next

The [amplitude test](../artifacts/systems/parent_launch_16.json) of the retained initial history finds a negative energy contribution scaling approximately as the sixth power and a positive contribution to the second rotation row. Lower orders are sensitive to optical resolution. These estimates include higher-order contamination. No sixth-order field has been solved here.

Compute the mean energy and both rotation equations through sixth order on that same parent, including the fifth-order primary shapes. Retain the independent dipole check and refine angular and radial resolution. The first question is whether the induced mean supplies the missing balance in all three rows simultaneously. Only then use the constrained initial scale and momentum to test longer modulation. A longer run chosen by cancelling the uniform amplitude to improve return would obscure the physical issue.

This conditional one-axis calculation uses the inherited charged pair, optical model and small-strain action. It does not identify the physical seed or establish encapsulation, a lifetime or an experimental prediction. Gate 7 remains paused.
