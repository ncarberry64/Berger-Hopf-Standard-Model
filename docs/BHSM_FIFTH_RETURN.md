# Does the whole differential return when the phases are free?

[Equations and limitations](fifth_return.md) · [Reproduction](BHSM_CONTINUE.md#continue-with-the-fifth-order-return) · [Previous mean calculation](BHSM_FOURTH_MEAN.md)

**The two charged populations can remain almost constant while their spatial organization keeps changing.** Allowing the disturbances to slip in phase does not produce a full return at the sampled passages in this calculation. A longer modulation or a different background remains possible.

Norman P. Carberry's proposal concerns the persistence of a differential while its constituents change. The test follows distributions and fields on one surface, without requiring any individual member of the flow to return. It permits a common spatial rotation. If the charge pattern, shear, electromagnetic field and incoming distribution do not return together, a single recurring peak cannot establish that the organization has repeated.

## What the fifth-order calculation changes

The fourth-order spatial mean first feeds the original spatial pattern at fifth order. At the inherited proportions, that path adds to the third disturbance for every relative phase. The other paths, including the second and third spatial harmonics, change the result substantially. In particular the second disturbance need not follow the same trend as the other two.

There is a stronger test than looking for a common phase. Even if the proportions keep changing throughout the range explored by the earlier oscillation, the first charged component still grows in the fifth-order equations. Its logarithmic rate has a conservative lower bound of 0.000132 per unit of optical time. A closed cycle confined to that range would have to give back all of this growth somewhere along the way. It cannot do so in that polynomial. The numerical sign refers to a charged projection on the prepared solution. At the old reference amplitude the expansion is unreliable.

## Separating the startup response

The new launch prepares the velocities, both signed matter columns, electric constraints, surface fields and positive angular distribution from the same weak history. The nonlinear corrections enter gradually during preparation. All external preparation ends at optical time zero. The calculation keeps the first step and every subsequent step. No populations are renormalized and no phases are reset.

One particularly sensitive diagnostic is the size of the first change in the optical lapse coefficients divided by the step duration. The control grid uses nine points per orbital action and twenty flight angles.

| Preparation | 32 steps per circuit | 64 | 128 |
|---|---:|---:|---:|
| No adjustment to the cubic history | — | 5.88 × 10⁻⁴ | — |
| Short adjustment, three endpoint derivatives zero | 5.29 × 10⁻⁷ | 2.62 × 10⁻⁶ | 2.40 × 10⁻⁶ |
| Half a circuit, seven endpoint derivatives zero | 2.85 × 10⁻⁸ | 2.82 × 10⁻⁸ | 2.85 × 10⁻⁸ |

The last row is comparable to subsequent steps. The isolated spike disappears to this resolution. The earlier abrupt canonical launch remains a separate failed preparation. The new controls start from the same cubic history so the effect of preparing the higher corrections can be seen directly.

## What actually came back

Launch all three disturbances at 1/64 of the inherited reference magnitudes. Start with zero phases and leave them free. With 17 nodes per orbital action, 36 flight points and 64 steps per circuit, the table gives the minimum mismatch implied by the changes in the magnitudes of the resolved Fourier components. Each percentage is relative to the starting contrast of that quantity. It remains a lower bound even if a different common rotation is chosen.

| Resolved quantity | One circuit | Two circuits |
|---|---:|---:|
| Surface shear | 0.633% | 1.271% |
| Proper charge profile | 0.388% | 0.779% |
| Electric and magnetic fields together | 0.326% | 0.655% |
| Optical intensity distribution | 0.322% | 0.647% |
| First charged spin density | 0.476% | 0.955% |
| Second charged spin density | 0.136% | 0.272% |

This is a change in the state, even though its constituents can be replaced. Over two circuits the two positive population integrals drifted from their initialized values by at most $1.2\times10^{-14}$ and $2.3\times10^{-16}$. The initial offsets from one were about $-4.1\times10^{-10}$ and $-3.2\times10^{-11}$. The minimum intensity bound stayed above 99% of the undisturbed value on this grid. The optical inventory changed by less than $7.5\times10^{-13}$ relative to the parent inventory. Positivity follows from the logarithmic representation. Conservation is an independent check.

The combination $2\phi_3-\phi_1-\phi_2$ cancels both a common rotation and the three integer carrier frequencies. It slipped by 0.00610 radians over the two circuits. The magnitudes of the three charged projections grew by 0.271%, 0.196% and 1.427%. The fifth-order calculation gave 0.271%, 0.197% and 1.427% on its own weak history. The linear calculation alone gives 0.271%, 0.197% and 1.427% to the same precision. **The agreement does not independently resolve the tiny fifth-order correction.** For example its incremental effect on the third fractional gain beyond cubic order is about $3\times10^{-9}$, well below the difference between the shape evolution and the projected calculation.

Halving the time step changed the two-circuit shear bound from 1.2714% to 1.2705%. The corresponding charge bound stayed near 0.7786%. The 9 and 13 node angular controls give substantially different shear, and even the sign of the change in its norm can differ. Retain those failures when assessing resolution. The finer tests have the same radial cutoff.

## The third circuit

A further run used 21 nodes per action, 44 flight points and 32 steps per circuit. The two-circuit lower bounds for shear, charge and electromagnetic field were 1.270%, 0.779% and 0.655%. The corresponding intensity bound was 0.664%. On that grid the largest of the shear and intensity bounds never fell below 0.632% on any sampled slice from the first circuit through the third. The comparison includes times between circuit marks. It cannot exclude a return between samples.

| Circuit | Shear mismatch at least | Intensity mismatch at least | Change in $2\phi_3-\phi_1-\phi_2$ |
|---|---:|---:|---:|
| 1 | 0.633% | 0.331% | 0.00305 rad |
| 2 | 1.270% | 0.664% | 0.00609 rad |
| 3 | 1.907% | 0.999% | 0.00914 rad |

The third circuit exposes a problem with the reference surface. The coefficient of uniform scale rose from $1.12\times10^{-8}$ on the second circuit to $8.29\times10^{-5}$ on the third. The proper volume changed by 0.0249% from the start. This overwhelms some small contrasts with the original stationary state. The nominal third-circuit charge mismatch is about 95% of its initial contrast. It cannot be interpreted as a 95% loss of charge or as an independent local instability. The growing uniform solution already exists in the linear comparison. Its amplitude depends sensitively on how a very small initial disturbance is prepared and resolved.

The optical lower bound stayed above 98.9% of the undisturbed intensity and the two integrated charged populations remained within $8\times10^{-16}$ of their launch values at the recorded times. The three projected amplitude gains were 0.407%, 0.296% and 2.147%. The maximum independent residuals in the omitted uniform lapse, two rigid rotations and scale dipole were $2.23\times10^{-8}$, $5.71\times10^{-9}$, $1.51\times10^{-8}$ and $1.61\times10^{-9}$, respectively. This is one three-circuit run with no time refinement of its third circuit.

## What remains open

With a fourfold larger launch at 1/16 and independent phases $(0.4,-0.7,1.0)$ radians, the two-circuit bounds were 1.35% in shear, 0.739% in charge, 0.640% in the electromagnetic field and 0.630% in intensity. The original unit launch in the coarse, short-preparation control already missed the intended initial populations by 0.00329 and 0.000127. Its implicit stage exceeded the iteration tolerance at step 44 of 64. No finite-amplitude verdict follows from that attempt.

The two-circuit higher time resolution run had maximum unscaled residuals of $4.62\times10^{-9}$ in the omitted uniform lapse, $5.08\times10^{-7}$ and $4.64\times10^{-7}$ in the rigid rotations, and $2.90\times10^{-8}$ in the scale dipole. These independent equations are an important limitation. In particular positivity and small changes in total number do not demonstrate exact energy and momentum closure. The angular and cyclic optical moments are recorded separately because neither alone is the conserved total of the coupled system.

The seed, two signed populations and optical model are conditional inputs. The force is computed on the original radial model, on one spatial axis with harmonics through three, and with an imposed choice of past history. Freely slipping phases describe a larger set of motions than a synchronized orbit, but two or three circuits cannot exclude a much longer modulation. A persistent particle could also have a bounded changing distribution that never exactly repeats.

**Next test.** Take the common expansion and its conjugate momentum from the same constrained moving solution used to define the surrounding spacetime. Compare the localized excess with that changing environment at equal local proper intervals. Check the omitted energy and rotation equations with the refined angular distribution. The stationary parent has a rapidly growing uniform dilation. Subtracting that mode by hand or resetting the flow after a trip would decide a physical question by prescription. Gate 7 remains paused.

[All fifth-order feedback](../artifacts/systems/fifth_return_16.json) · [Rate bounds](../artifacts/systems/fifth_bounds_16.json) · [Phase evolution](../artifacts/systems/fifth_drift_16.json) · [Handoff tests](../artifacts/systems/fifth_handoff_16.json) · [Two circuits](../artifacts/systems/fifth_fine_16.json) · [Three circuits](../artifacts/systems/fifth_long_16.json) · [Changed initial phases](../artifacts/systems/fifth_mixed_16.json) · [Failed reference attempt](../artifacts/systems/fifth_phase_16.json)
