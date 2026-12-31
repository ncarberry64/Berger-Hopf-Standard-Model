# Which angular momentum returns to the charged pair?

[Joint result](BHSM_MOMENTUM_EXCHANGE.md) · [Previous currents](two_cap_charge.md) · [Spinor Hamiltonian](deformation_spin.md) · [Profiles](../src/bhsm/systems/charged_exchange.py) · [Results](../artifacts/systems/charged_exchange.json) · [Coefficients](../artifacts/systems/charged_exchange.npz)

**Some charged angular momentum moves back into the upper region, but the returning amount falls short of the adverse torque there. The other region loses part of its oppositely directed rotation.** This describes the difference between successive equal-time means in the inherited three-mode example. The upper region actually has more angular momentum at the final instant than at launch. An endpoint comparison can miss a loss of average support.

The result concerns a particular split of the matter and field motion on the single moving hypersphere. A local signed current, the rotation generator of a spinor and the symmetric momentum density obtained by varying the shift are distinct measurements. Use a single convention across a balance. In particular the electromagnetic potential and spin terms must be counted only once.

## Two measurements with the same angular labels

Take the two signed spinor columns of the [occupied solution](BHSM_TWO_CIRCULATIONS.md). Their spatial volume factor is already included in the spinors. Let $y$ increase toward the upper cap. The reference-frame lever arms are $r_\phi=\sqrt y$ and $r_\psi=\sqrt{1-y}$. The spinor at angular key $(r,s)$ has component phases $(r,s)$ and $(r+1,s+1)$. The axial generators add $+1/2,-1/2$ on those spin rows respectively. Each row then carries the same pair of weights $m=(r+1/2,s+1/2)$. At zero disturbance the whole signed pair therefore carries $(5,-5)$ in the canonical convention.

For a bra and ket, use their average weight $\bar m=(m_L+m_R)/2$. The signed contractions include the positive occupied column and the negative vacancy. With $d$ the densitized charge bilinear, $j$ its Pauli current and $R=(1+h)\exp(-Q/2)$, the velocity current in the reference frame is $U=R^Tj-\beta d$. The following brackets mean the signed angle average **after** multiplying all waves. Define

$$
\begin{aligned}
 J_i &=\langle \bar m_i d\rangle, &
 F_i &=2\sqrt{y(1-y)}\langle \bar m_i U_r\rangle,\\
 K_i &= J_i-\langle d\,r_i A_i\rangle, &
 G_i &= F_i-2\sqrt{y(1-y)}\langle U_r\,r_i A_i\rangle .
\end{aligned}
$$

$J_i$ is canonical. $K_i$ removes the vector potential from the angular generator. In the archive the label `kinetic` denotes this subtraction only. The [symmetric stress](coupled_shift.md) includes the spin improvement and requires its own surface terms. The potential-subtracted rotation follows the fixed spin frame. It is invariant under the compensating electromagnetic gauge transformation at the equation level. It is not claimed to be an observer-independent local total angular momentum of gravity and matter.

## Local equations and independent source terms

Apply the angular generator to the wave equation and use the adjoint wave equation on the other side. The symmetric first-derivative term gives the radial divergence of the weighted current above. The commutator gives minus the angular derivative of the Hamiltonian's coefficients in the [seven spinor bilinears](deformation_spin.md). For a Fourier coefficient with angular key $k$ this is multiplication by $-ik_i$. The average of each angular divergence itself vanishes. At fixed spinor columns the potential part of that torque is

$$
 T_i^A=\left\langle-d\,\partial_i V+U\cdot\partial_i A\right\rangle.
$$

Call the rest $T_i^g$. It contains the lapse, shift, scale, strain and frame connection, including their coupling to a fixed potential. This split is made on the same equations. The frame term by itself cannot be identified with a separately measured gravitational torque. Using the signed charge continuity equation on the potential subtraction gives the second balance,

$$
\begin{aligned}
 \partial_t J_i+\partial_y F_i&=T_i^g+T_i^A,\\
 \partial_t K_i+\partial_y G_i&=T_i^g+T_i^L,\\
 T_i^L&=\left\langle-d(\partial_i V+r_i\partial_t A_i)+r_i(U\times B)_i\right\rangle .
\end{aligned}
$$

Here $t$ is optical time and $B$ is the stored curl of the potential. The code evaluates the last expression directly from the electromagnetic fields. The velocities, charge products and the Hamiltonian torque are calculated separately. Neither torque is inferred from the remaining budget defect. The $\psi$ direction is cyclic on this one-axis history, so both $T^g_\psi$ and $T^A_\psi$ vanish. A varying vector potential still permits nonzero $T^L_\psi$.

Move each boundary $b(t)$ to preserve its original fraction of the instantaneous proper volume. For an upper cap set $\sigma=-1$ and for a lower cap set $\sigma=+1$. For $K$ the rate of its regional integral is the integral of the two source terms plus $\sigma(\dot b K-G)$ at that edge. A band has two edges. The whole hypersphere has none. Use the same construction for $J$. Expand the moving integral and its edge values through the fourth degree, retaining both the speed and the motion of the sample point.

## From impulse to change in mean

The clock $\tau$ uses the [volume-mean normal lapse](sixth_balance.md). Local observers can have different elapsed times. The interval length is $T=2\pi$ in this clock. For a contribution $f=dK_{\rm region}/dt$ form the primitive $P$ with $dP/dt=f$ by dividing each temporal product by $-iZ_p$. The background rates vanish and the products decay toward the past. The primitive's constant drops out. Compare the two averages of $P$ using the same clock and moving endpoints as for $K_{\rm region}$. The resulting contribution is

$$
 \Delta\bar P=\int_0^{2T}\!\!\left(1-\frac{|\tau-T|}{T}\right)\frac{f(t(\tau))}{d\tau/dt}\,d\tau .
$$

This triangular weight makes the distinction from an unweighted impulse explicit. The latter is also stored for each interval. Neither a return of a particular ray nor transfer of work follows from an angular impulse alone.

## What reaches each region

Use the two moving widths from the [charged-current calculation](two_cap_charge.md), launch magnitudes at $1/16$ of the three references and phases $(0.4,-0.7,1)$ radians. For the table only, project the upper region on $+\phi$ and the lower on $-\psi$, the respective directions of the stationary signed matter angular momenta. The JSON preserves both raw axes for each region. The sum of these two local projections is a diagnostic of support. Only sums of the same component over the full surface enter a whole-axis conservation equation.

The entries are contributions to the second mean minus the first in units of $10^{-9}$, through degree four at primary order 24. The net transport column includes the previous two columns. The last column sums net transport, frame and Lorentz contributions, up to the independently evaluated residual.

| Region | Radial inflow | Boundary sweep | Net transport | Frame | Lorentz | Change in $K$ |
|---|---:|---:|---:|---:|---:|---:|
| Narrow upper | +1.6584 | −1.1935 | +0.4649 | −9.3758 | +1.1376 | −7.7732 |
| Narrow lower | −2.4604 | +0.0551 | −2.4054 | 0 | −0.2973 | −2.7027 |
| **Narrow sum** | **−0.8020** | **−1.1384** | **−1.9404** | **−9.3758** | **+0.8403** | **−10.4759** |
| Added upper band | −10.9947 | +0.5796 | −10.4151 | +1.2699 | −0.5145 | −9.6598 |
| Added lower band | +0.0027 | +0.0676 | +0.0703 | 0 | +0.0041 | +0.0744 |
| Wider upper | −9.3363 | −0.6139 | −9.9502 | −8.1060 | +0.6231 | −17.4330 |
| Wider lower | −2.4578 | +0.1227 | −2.3351 | 0 | −0.2933 | −2.6283 |

The narrow upper region receives angular momentum across its moving boundary, and its Lorentz term also assists. Together these offset about 17.1% of the frame loss there. When the lower region is included, the combined transport and Lorentz contribution is adverse. The fall in the two narrow canonical rotations together is $10.4800\times10^{-9}$. At primary order 16 the analogous canonical and potential-subtracted declines are $10.4559\times10^{-9}$ and $10.4518\times10^{-9}$.

The upper band's large relative outflow can be separated between the two faces. It loses $0.4649\times10^{-9}$ into the upper cap and $9.9502\times10^{-9}$ through the outer face toward lower latitude. For the lower band, the adjacent cap supplies $2.4054\times10^{-9}$ and $2.3351\times10^{-9}$ continues through the other face toward higher latitude. These terms have the triangular time weight above. They describe signed charged angular momentum. The [different behavior of the passing flow](passing_regions.md) is compatible with these results.

For the complete surface the two raw canonical changes are $-7.7861\times10^{-9}$ and $-8.43\times10^{-17}$. The residual in the cyclic direction is consistent with the measured balance errors. The other sectors of the action are required to account for the active direction. The two positive local charged-current signs of the earlier comparison use the added-minus-missing convention on motion. The stationary angular momentum of the lower region is negative along $\psi$ even though its earlier current along $\psi$ is positive.

## How much can free phases change this?

A pure first disturbance increases the upper $K_\phi$ by $2.12\times10^{-10}$, whereas a pure third one decreases it by $8.17\times10^{-9}$. Each individual core can gain or lose. The **pair** has a stronger result. Write $D$ for the change of the two oriented $K$ means together and $G$ for the frame contribution to that same change. The [driver](../scripts/bhsm_charged_exchange.py) verifies

$$
 G<0,\qquad D<0.9\,G .
$$

Thus if all other terms together help, the net relief is below 10% of the frame loss. The terms can instead worsen the loss. This comparison uses angular momentum and includes linear and nonlinear effects. It has a different denominator and observable from the earlier 3.07% cancellation of the quadratic **current** decline.

The result holds in the fourth-degree polynomials at both primary orders, both widths and all nonzero mixtures including arbitrary phase differences. The first comparison uses amplitudes up to $1/16$ of their references. The code tests $-G/10$ minus the radial, sweep, Lorentz and residual contributions. It allows an independent 1% variation in each real and imaginary component of the separate oriented matrices. At initial magnitudes up to $1/64$, the same strict signs hold on all 194 adjacent comparisons over 195 intervals. This second check uses the means of $K$ and the cumulative frame impulse directly, with exact rational differences of the computed matrices and no added variation. Both checks use the [phase bounds](resolution_windows.md) on binary coefficients. They give no bound on the omitted terms or the full coupled evolution.

One small contribution illustrates the limit of refinement. On the wider lower region the Lorentz contribution to the change has a negative sign across directions at order 16. Order 24 gives opposite signs for different pure disturbances. The pair inequality survives both.

## Endpoint control and numerical limitations

At common **optical** circuit marks compare the stored [finite releases](finite_regions.md) with the retarded expansion at the same optical times. Reconstruct each spinor and take its Fourier coefficients before weighting the two angular generators. Subtract the product of charge and potential on the same slice. Use the independently archived volume cuts and check their signed charge integrals. Over $4\pi$ of optical time the narrow upper and lower changes of $K$ along the respective stationary directions are

| Trial | Upper, $10^{-9}$ | Lower, $10^{-9}$ |
|---|---:|---:|
| First finite trial | +168.77 | −6.263 |
| Refined | +175.10 | −6.352 |
| Half time step | +175.18 | −6.363 |
| Retarded through fourth degree | +175.19 | −6.335 |

A strong gain at the upper endpoint survives time refinement while the lower region weakens. This control uses only the three complete circuit marks. The [separate finite analysis](torque_budget.md#independent-release) uses all 131 slices to measure the averages. Neither test establishes an indefinitely bounded trajectory.

Over both primary orders the largest absolute residual in either angular budget for the example's **change in means** is below $6.0\times10^{-16}$. The absolute coefficient envelope on the residual primitive for initial strengths up to $1/16$ stays below $2.7\times10^{-13}$ through the first two intervals. Replacing 96 with 68 latitude functions in the regional integration changes the weighted cumulative entries by less than $2.5\times10^{-18}$. Raw fourth-degree coefficients before weighting can reach billions. A test on the sum of five subregions uses the sum of absolute component magnitudes to check floating-point cancellation separately from its launch-weighted error. The local shape, choice of initial data and finite-field constraint defects remain separate sources of uncertainty.

## Reproduce

Use the inherited archived fields and one numerical thread from the research checkout.

~~~powershell
$env:PYTHONPATH="src;."
$env:OMP_NUM_THREADS="1"
$env:OPENBLAS_NUM_THREADS="1"
$env:MKL_NUM_THREADS="1"
python -B scripts/bhsm_charged_exchange.py --check
python -B -m pytest -q --noconftest -p no:cacheprovider tests/test_systems_charged_exchange.py
~~~
