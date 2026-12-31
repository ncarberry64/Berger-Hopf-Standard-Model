# How geometry organizes the flow around an excitation

[System](BHSM_SYSTEM.md) · [Earlier preparation test](BHSM_FLOW_PREPARATION.md) · [Numerical record](../artifacts/systems/self_organization.json) · [Resume](BHSM_CONTINUE.md#continue-with-self-organization)

**Follow-up.** The [cycle test](BHSM_CYCLE_TEST.md) derives the cost of the observed rhythm and follows a release without initial slip through 36 trips.

**A held geometry can organize its surroundings. The freely evolving excitation still has to explain what holds the geometry together.** This study separates those two parts of Norman P. Carberry’s proposal. It continues `e8434b92`.

Imagine the gaps in a seed when the first flow reaches them. The flow must turn wherever the seed blocks it. Where there is a path through, part can pass. In the open model a steady pattern builds from those constraints, even if the gaps started empty. In a finite parent the displaced flow comes back. A lasting pattern then depends on how the returning motion meets the material and how the excitation changes in the meantime.

These are two existing mathematical comparisons. The open gap calculation uses a Maxwell wave. The returning calculation uses optical paths coupled to a charged pair and a moving layer. Identifying either field with physical spacetime, or carrying a coefficient from one model to the other, needs a separate derivation.

## Work backward from persistence

1. **A shape should organize the first arrival.** In the [open strip proof](organize_gap.md) a sustained incident front reaches two fixed obstacles. The equations select a field with **0.862394 of 2** units through the central gap and **1.137606** around the outside. All finite-energy disturbances in the same scalar polarization leave each fixed region in the local energy norm. No fraction was assigned at the gap. Preexisting circulation in another topological sector can survive.
2. **A disturbance should have a way to leave the coherent motion.** In the [finite parent](organize_flow.md) the continually returning rays exchange momentum with a moving material layer. Mixing removes energy from their ordered motion. For a held angular source the directly interacting part converges to a unique steady response, including when the layer can flex. The transparent direction retains memory. Its time average is fixed by the source and the conserved orbit means.
3. **The geometry must leave a measurable imprint.** Subtract the contribution of overall material rotation. At any finite angular resolution every nonzero persistent mean angular source leaves a nonzero mean spatial differential, with the two vectors opposed in their inner product. This follows from the unequal responses of the contacting and transparent populations. The input here is momentum density distributed in space. A particular charge, location or final circulating state has not been picked.
4. **A lasting pulse has to pay for every return.** In the same closed equations an exactly repeating full state has zero net mixing loss. The contact-facing angular field then repeats after a flight and has precisely excluded harmonics [derived from the geometry of the paths](organize_flow.md#what-a-repeating-flow-must-do). A pulse can reverse and still persist. Energy accounting and recurrence provide a test independent of any chosen sign.

The two gap forces also give a caution. At fixed lengths the centered placement minimizes the passive static energy globally under mirror translation. Stopping net throughflow at the saved gap costs at least 0.627605 extra units. A circulation change costing only 0.00000454919 can already erase the restoring slope along that displacement. Transmitting flow and restoring the shape are distinct tests.

## Check what was built into earlier results

The [archived histories](organize_saved.md) already show that the sign of the leading source moment and the sign of a local flow reading can behave very differently. We used their saved samples. The earlier moving-layer benchmark measured overlap with a particular circulating state and subtracted that state's directional pressure. That suited a question about reaching a known solution. It left open what happens if the final pattern is unknown.

The new runs use the full directional stress with zero additional directional counterpressure, a rigid starting population, zero initial deformation and no chosen eigenvector. The code never calls the earlier stationary solve in this experiment. Pressure, circulating motion and the electromagnetic field then change together. The only added disturbances are the two comparison kicks below.

## Release the excitation

![The signed flow reading reverses, the variation exceeds the mean spatial field for four windings, and mixing continues to transfer energy.](../artifacts/systems/self_organization.png)

The [calculation](../src/bhsm/systems/organize_flow.py) follows six full returns. The observed scalar $D$ compares two probes. The spatial field $F=(w_1+w_2)/\sqrt Z$ includes **all** retained nonrigid angular components. Variation is the root mean square of $F$ relative to its own mean in that return. Phase change is the root mean square of $F(t)-F(t-T)$ comparing equal phases of successive returns. The half-region charge contrast is a separate measurement.

| Supplied winding | Size of mean $F$ | Variation | Phase change | Charge contrast range | Mixing cost |
|---:|---:|---:|---:|---:|---:|
| 1 | 0.0000389 | 0.000229 | 0.000338 | −0.394 to 0.666 | 0.00215 |
| 3 | 0.0000747 | 0.000501 | 0.000738 | −0.373 to 0.955 | 0.01150 |
| 5 | 0.0001049 | 0.000788 | 0.001130 | −0.317 to 0.989 | 0.03084 |
| 7 | 0.0001322 | 0.001091 | 0.001522 | −0.249 to 0.998 | 0.06177 |

Values refer to the **sixth return**, in optical units. Each signed probe reading changed sign four times on the sampled grid. All four runs were still changing between returns and losing ordered energy. The observation window cannot exclude later settling. A probe reversal on its own says nothing about an electron turning into a positron.

For winding five, holding the initial charged distribution fixed would give a steady probe reading of $-8.0773\times10^{-5}$, including $-1.6018\times10^{-5}$ from the rotating material. The sharp extra cost of erasing this reading about that minimum is 0.0001360. The free launch already has 0.0092144 in excess of its instantaneous environmental minimum. It is outside that protection. Even the six-return mean field differs from the response to its mean source by $1.32\times10^{-5}$ in norm. Finite-window memory matters.

**Robustness.** Equal-cost opposite initial flex velocities of norm 0.01, perpendicular to the initial energy gradient in the first two bending modes, each change the sampled $D$ trace by at most $1.02\times10^{-6}$ over six returns. Their closeness to the original trajectory is a finite sensitivity check. The underlying motion still evolves.

## What was supplied and what was checked

The comparison keeps the reflected pair and specifies its winding $n$. For odd $n$, its two initially overlapping radial components are
$$
 u(y)=A_n y^{n/2}(1-y)^{(n+1)/2},\qquad d(y)=-u(1-y),\qquad
 A_n=(2\,\mathrm{Beta}(n+1,n+2))^{-1/2}.
$$
Here $u(1-y)$ means evaluation at the reflected coordinate. These polynomials after removal of the boundary powers fit the saved radial basis. This choice extends the earlier relative phase and launch. The norm is one, electric density and current cancel locally and the Maxwell data vanish. Angular momentum density remains. The incident rigid angular inventories $(-n,n)$ balance the pair. The bare energy is $2n+3$, so changing winding changes the budget. These four examples give no ranking of species or winding selection.

The optical layer uses $I=1/48$, with fraction $1/4$ reflected, two angular directions, four bulk tensor deformations, radial order 10, angular degree 7 and 192 intervals per flight. The material rest cost and static gravitational support remain outside this perturbation budget. Rerunning only the first two returns at winding five with 384 intervals and tighter integration changes the recorded $D$ by at most $2.8\times10^{-11}$. Raising the radial and angular orders as well to 12 and 9 changes it by at most $2.16\times10^{-8}$. The corresponding maximum change in charge contrast is $8.42\times10^{-5}$. Norm, angular inventory, budget and exchanged work errors are below $4.5\times10^{-9}$ across the eight runs. The independent one-flight quadrature residual is below $5.1\times10^{-7}$. The record saves 64 intervals per return for plots. Summary measurements use the denser calculations. These are numerical comparisons without a continuum error certificate.

## What would complete this argument?

The [energy test](organize_cost.md) rules out choosing the globally cheapest column in the unrestricted signed equations. Lower signed states become available as radial resolution increases. This is a limitation of that selection argument. It does not establish a physical instability.

The next problem is to determine which motions a locally formed charged excitation can actually reach while respecting the existing conservation laws. Use the zero-loss timing constraints on **all** such recurrent motions, then test whether the charged and electromagnetic equations allow one to keep a nonzero mean source and recover after perturbation. If a candidate requires continuing power, identify the compensating transfer in the parent. There is no need to reproduce the earlier fitted incident population to ask this question.

For reproducibility run `python scripts/bhsm_self_organization.py --check` and `python scripts/plot_bhsm_self_organization.py --check`. The [driver](../scripts/bhsm_self_organization.py) verifies hashes of four earlier records. The earlier comparisons remain available with their original assumptions. No physical electron identification, particle selection or new prediction has been promoted.
