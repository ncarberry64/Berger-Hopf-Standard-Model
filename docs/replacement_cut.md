# Energy swept across the moving charge zero

[Moving path convention](association_slip.md) · [Normal energy](contact_balance.md) · [Calculation](../src/bhsm/systems/replacement_cut.py) · [Tests](../tests/test_systems_replacement_cut.py)

**The charge contour sweeps through energy that is itself changing.** The sweep can be much larger than the net change in energy assigned to the region by moving the contour. Both readings depend on the chosen region. Neither supplies an additional force on a wall.

## Same events, same observer

Use the positive side $y>y_c$ of the signed density measured by the slice normal. Its graph is $y_c=1/2+2\Re(a\eta e^{i\phi-i\omega t})+\cdots$. Use the same first spatial harmonic and normalization for the optical, charged and electromagnetic fields. Each sector has proper density $\rho_i=T_i(n,n)$. Subtract its stationary value at the cut from that sector's measured density everywhere to define the excess. The stationary profiles are even about $1/2$, so both this excess and its first radial derivative vanish there at rest. The first variation on the graph is just the density perturbation $d_i$ evaluated at $1/2$.

Use the optical coordinate $t$, the background scale $S$, the normalized reference volume $dy\,d\phi\,d\psi/(2\pi)^2$, and the proper spatial volume factor $S^3$. At this orbit the reference radial metric has unit length. Normal observers drift with coordinate speed $-\beta^y$. The graph's first-order speed relative to them is $v=-i\omega\eta+\beta^y$ since both clocks and rulers carry the stationary factor $S$. Lapse and area corrections to the excess sweep enter at higher order. The angular mean sweep into the positive region, per $|a|^2$ and unit optical time, is

$$
 B_i=-2 S^3\Re(v^*d_i).
$$

Positive graph motion excludes a strip from this region. Under a first-order relabeling $y\mapsto y+\xi$ the graph velocity gains $\dot\xi$ and the shift loses it. The sweep holds the physical observer fixed. An actual change of observer would require reselecting the charge level and transforming all densities and fluxes.

## How much does the region choice change its assigned energy?

Compare the moving region to $y>1/2$ at the same time with the same fields. The excess energy difference per $|a|^2$ is $L_i=-2S^3\Re(\eta^*d_i)$. The derivative of this difference per instantaneous $|a|^2$ satisfies

$$
 2\Im(\omega)L_i =
 -2S^3\Re[(-i\omega\eta)^*d_i]
 -2S^3\Re[\eta^*(-i\omega d_i)].
$$

The two terms are the coordinate sweep and the changing density in the swept strip. The shift cancels between the normal motion of the two cuts in this comparison. The difference needs no unknown second-order mean displacement because the subtracted background vanishes at the cut. It excludes the energy of the background volume. Absolute regional energy, energy flowing through the fixed cut and work on the metric are separate quantities. All sweep contributions reverse sign on the complementary side of the same smooth surface.

## Sector checks

Evaluate each canonical lapse density $E_i=S^4\rho_i$ using $d_i=S^{-4}(\delta E_i-4E_i\delta S/S)$. For Maxwell, differentiate $(D^T e^Q D+B^T e^Q B)/(2\lambda)$ with the longitudinal displacement included. For the charged pair, vary the lapse derivative of the spin Hamiltonian with both occupation signs and the perturbed geometry and vector potential. For the passing directions, integrate the [retarded brightness harmonics](timing_orbits.md) over the full local sky, adding the direct fixed-covector strain term $-Q:P_0/2$. This optical reading includes all directions at the cut. It is independent of an assignment of paths to the original crossing or resident groups.

Separately reconstruct the total from the spatial curvature constraint and compare to the retained radial projection. The projected sweep column uses that curvature total and the projected optical response, while the charged and Maxwell components are evaluated locally. Their sum can differ by the omitted charged radial components. The direct and projected comparisons are both retained.

At cutoff 28 near $+1$, the optical, charged and Maxwell sweep coefficients are respectively $+0.04381469$, $-0.04366689$ and $-0.00001087$. Their sum is $+0.00013692$. The entire excess energy difference between the two region choices changes at just $+1.181\times10^{-7}$ per squared amplitude and unit optical time. The sweep alone would give a misleading estimate of that change.

For $+1$ the local total density discrepancy against curvature falls from $5.58\times10^{-7}$ to $1.61\times10^{-9}$ between orders 24 and 28. For $-3$ the discrepancy at 28 is still $0.00580$, while the retained projection closes within $4\times10^{-12}$. The direct and projected total sweep coefficients there are about $-0.00658$ and $-0.00859$. The slower mode's local sweep remains sensitive to the radial cutoff despite agreement between sky quadratures. No inference about restoration follows from that sign.
