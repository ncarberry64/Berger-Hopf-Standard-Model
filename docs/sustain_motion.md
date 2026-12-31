# How to distinguish a change of timing from recovery

[Overview](BHSM_SUSTAINED_MOTION.md) · [Trajectory](../src/bhsm/systems/sustain_history.py) · [Motion](../src/bhsm/systems/sustain_motion.py) · [Comparison](../src/bhsm/systems/sustain_score.py) · [Tests](../tests/test_systems_sustained_motion.py)

## The comparison was fixed before continuing

The electron and four tests already have different states **and different histories** at 1174. Each step uses its own 385 preceding departures on the same $2\pi$ clock and the same equations and tolerance as the [earlier study](pattern_motion.md). The sixteen-trip blocks are storage intervals. Each final state, accumulated work and trace becomes that branch's next initial condition. The other two family preparations and three empty histories remain at 1174. They do not enter these comparisons.

For each of the eight readings use the earlier spatial norm at every knot, a Simpson mean of its square over each trip, then a mean over four consecutive disjoint trips. Divide by the corresponding mean square in 1159–1162 **from the saved data** and take the square root. The comparison is against the original moving trial. No branch is retimed in this score. The four pressure components also have separate denominators. The [record](../artifacts/systems/sustained_motion.json) preserves all single-trip RMS values, four-trip gains and the two 128-trip intervals.

## Does the disturbance continue to follow the natural turn?

Let $u,v$ be the undisturbed and disturbed material velocities. For either velocity, its unit direction changes at the rate $(I-\hat u\hat u^T)A/\|u\|$, with acceleration $A=-\Omega^2 q-s\Pi-K^T m$. Here $q,\Pi,m$ are the unscaled strain, pressure and returning moments. A fixed direction imposed again each trip would obscure the change of $A$ under the disturbance.

Use the six components of the exterior product $Z=u\wedge v$. For acceleration part $A_i$ on the reference and $B_i$ on the disturbed history,

$$
 \frac{d}{dt}\|Z\|^2
 =2\sum_i Z\cdot\left[A_i\wedge(v-u)+u\wedge(B_i-A_i)\right].
$$

The three terms in the record are elastic, pressure and returning force, in that order. This identity uses the actual acceleration differences. It allows an independent integration check of both trajectories. The squared area is speed dependent. To measure orientation over a window use

$$
 \sigma^2=\frac{\langle\|Z\|^2\rangle}
 {\langle\|u\|^2\|v\|^2\rangle},\qquad
 \eta=\frac{\langle\|u\|^2[(v-u)\cdot\hat a]^2\rangle}
 {\langle\|Z\|^2\rangle},\qquad
 a=(I-\hat u\hat u^T)A .
$$

The first is a weighted squared sine of the angle. The second is the fraction of the transverse discrepancy along the **current** turning direction, irrespective of sign. The weights suppress the effect of momentarily small speeds. These diagnostics neither change the motion nor assume that a parallel discrepancy is shrinking.

For the positive full acceleration turn, $\eta$ ranges from 0.432 to 0.619 across the new four-trip windows. Its initial test direction at 1158 was along the instantaneous turn, yet it does not remain there. From the first to last new window $\sigma$ changes from 0.00449 to 0.00438. For the positive returning force turn the corresponding figures are 0.184–0.402 and 0.00441 to 0.00321. Both signs display this separation.

## Relative phase and spatial shape

Normalize the columns $a,b$ at each knot and use the existing orthonormal free-level basis in the two mass rows. Set $w_i=|a_i||b_i|$, $S=\sum w_i$. Then

$$
 1-|b^\dagger a|^2=(1-S^2)+(S^2-|b^\dagger a|^2).
$$

The first term is the smallest squared ray distance if every level phase can be chosen freely. Compute $1-S$ as half the squared distance between magnitude vectors for accuracy. The second term is the remaining contribution of relative phases. Both are independent of overall column phase. Level magnitudes account for about 18% of the integrated squared column difference in the two full acceleration trials and 25–26% in the other two. This split uses a specified basis. It does not identify every relative phase with a shift of time.

A separate timing check uses one discrete Fourier transform per trip of a real spatial vector. Omit the duplicate end knot and use a uniform mean here. If $a_n,b_n$ are the vector Fourier coefficients, the optimal unit phase multiplying $a_n$ is $(a_n^\dagger b_n)/|a_n^\dagger b_n|$ whenever the inner product is nonzero. The sum of squared residuals over frequency is a lower bound for any single **circular** shift on that sampled trip. We allow each frequency, trip and observable its own phase, while keeping spatial components together. This relaxation preserves differences of spatial directions and spectral magnitudes. It does not bound arbitrary shifts of a nonperiodic history across trip boundaries.

| Fraction of RMS difference remaining after the independent phase adjustments | Exchange | Magnetic field | Pressure |
|---|---:|---:|---:|
| Full acceleration + | 67.1% | 72.8% | 64.0% |
| Full acceleration − | 67.2% | 72.8% | 64.0% |
| Returning force + | 84.9% | 78.7% | 88.3% |
| Returning force − | 84.9% | 78.6% | 88.3% |

## Which oscillations receive the work?

Use the [four transmitting coordinates](recurrence_pressure.md#reduce-the-transparent-pressure-response) and [their exact source integral](sustain_limit.md). The slowest diagonal slip against the trip clock is $1/|7-6.994746325836|\simeq190.34$ trips. There are other timescales, including slower angular slips. Following 256 trips tests the diagonal timescale while leaving the infinite limit open.

The change of each mode's difference energy is $(|z_{\rm end}|^2-|z_{\rm start}|^2)/2$. In units of $10^{-9}$ optical energy, the two largest contributions from 1174 to 1430 are

| Test | 2.96648 | 6.99475 | Remaining two combined |
|---|---:|---:|---:|
| Full acceleration + | +0.275409 | +0.160351 | −0.000034 |
| Full acceleration − | +0.268706 | +0.158929 | −0.000037 |
| Returning force + | −1.045400 | −0.085445 | −0.000068 |
| Returning force − | −1.059296 | −0.082274 | −0.000063 |

The 2.96648 mode is the degree-zero diagonal stretch. Its pressure work almost cancels that of the degree-zero shear in the combined ledger. For the positive full acceleration turn they are +0.275409 and −0.275102. For the positive returning force turn they are −1.045400 and +1.044584. This is an observed cancellation of two works. Establishing a law for their near equality would require a relation between the two mixed pressure sources.

For a more direct test write $r$ for the rotating accumulated pressure impulse, and $z_0$ for the initial diagonal complex vector. Define $a=-\mathrm{Re}(z_0^\dagger r)/\|z_0\|^2$ and $b=\|r\|/\|z_0\|$. Energy decreases exactly when $2a>b^2$. In the positive full acceleration test $a=-0.212$, $b=0.333$. The pressure reinforces the original component. In the positive returning force test $a=0.361$, $b=0.606$, so energy falls. The RMS source needed for exact erasure even with unrestricted timing was $1.36\times10^{-6}$ versus an actual $2.64\times10^{-6}$ in the first case. Sufficient total size did not put the pressure at the necessary phases. The second case has an erasure floor $3.18\times10^{-6}$ above the actual $2.65\times10^{-6}$. Timing improved the response there, while the available pressure difference could not erase the entire disturbance within this window.

## Numerical limits

The maximum accumulated total energy drift across all five arms was $3.46\times10^{-9}$ or less. This exceeds some of the quadratic difference energies. We therefore measure those energies directly from the **differences of states and rays**, avoiding a subtraction of two large energy ledgers. The [independent work identity](sustain_balance.md) has worst per-trip residual below $4.1\times10^{-9}$ relative to peak block difference energy. The diagonal energy from modal projection agrees with the ray calculation to relative $1.42\times10^{-7}$ at the block endpoints. The pressure and angular impulse integrals agree with rotating endpoint differences to absolute $2.73\times10^{-13}$ in the modal coordinates.

For the area rate the worst absolute trip discrepancy divided by the larger of peak endpoint area squared and mean squared area in its block is below $2.35\times10^{-5}$. The degree-nine versus degree-eleven integration difference is below $5.01\times10^{-5}$ on the same scale. These are numerical consistency checks at the existing spatial and temporal resolution. They do not certify a continuum limit, exclude long beats or decide Lyapunov stability.
