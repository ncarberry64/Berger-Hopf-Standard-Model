# Does repeating the flow response stop the growth?

[Timing](BHSM_TIMING.md) · [Cubic comparison](timing_feedback.md) · [Implementation](../src/bhsm/systems/timing_series.py) · [Checks](../tests/test_systems_timing_feedback.py)

The dominant correction came from redirecting paths that had already been disturbed. Here we repeat that mechanism through ninth order and check its energy and angular momenta through tenth order. **At small amplitude the growth slows. The apparent stopping point is outside the range where these terms give a consistent picture of both signals.**

## A conservative comparison

Retain the entire quadratic Hamiltonian of the [first angular response](coupled_response.md), including direct equilibrium variations. Replace its optical auxiliary variables by the physical population with canonical advection. Its additional Hamiltonian is the integral of the population against the unperturbed path energy plus the term linear in the geometric signal. In this calculation keep the optical Hamiltonian linear in that signal in the transport equation, while perturbing the population successively. The resulting dynamics are nonlinear through $\mathcal B(\delta I,V_1)$. This comparison omits the further direct metric terms and charged nonlinearities of the [broader cubic calculation](timing_feedback.md). It does not extrapolate those terms to order nine.

For each order $j$ sum the known sources $\mathcal B(I_{j-r},V_r)$ over odd $r<j$ using [canonical transport](timing_kinetic.md). Retain every intermediate angular label that can reach a first harmonic through order nine or the mean at order ten. For odd $j$, project the known populations onto the original first-harmonic geometry. Solve the forced pencil at $\nu+ij\sigma$. Its linear response to the new metric is included once in the physical brightness. Both angular sectors enter the next step. Other angular components of the **metric** remain fixed. This restriction is important given the [independent gravity check](timing_feedback.md#an-independent-equation-fails).

For the energy test remove auxiliary path entries from the returned columns $w_j$. At even order $n$ the quadratic energy on both axes is $2\sum_{r\ {\rm odd}} \operatorname{Re}(w_r^\dagger H w_{n-r})$. Add the integral of $I_{n,0}$ and the interaction $4\sum_{r\ {\rm odd}}\operatorname{Re}\langle\bar V_{r,\phi} I_{n-r,\phi}\rangle$. The two angular forms are opposite in the exchanged bases. The first is $\sum_{r\ {\rm odd}}\operatorname{Re}(w_r^\dagger G w_{n-r})$. Add the two path momenta obtained by integrating $XI_{n,0}$ and $YI_{n,0}$ separately. Each total should vanish at every positive order along the isolated growing solution. Relative to the largest energy or path coefficient at each order, the largest discrepancy through order ten is $4.0\times10^{-9}$ or less on the finest grid. Energy balance in this projected system is compatible with a nonzero residual in an omitted spatial equation.

## Measure rates against the actual charged amplitude

Let $x$ be the squared amplitude predicted by the unmodified linear exponential, so $\dot x=2\sigma x$. Each complex signal divided by its leading contribution has a polynomial $F_j(x)$ with $F_j(0)=1$. Use the dominant charged coefficient, the fixed linear circle readout and the projection of density onto its first pattern. Form

$$
 R_j=1+2x F'_j/F_j,\qquad
 s=x|F_{\rm charged}(x)|^2 .
$$

Re-expand in $s$ by inverting the triangular coefficient matrix of $1,s,s^2,\ldots$ through the retained order. This avoids reporting the extrapolated linear amplitude as the measured size. $\operatorname{Re}R_j$ is the growth ratio and $-\sigma\operatorname{Im}R_j$ is the change of frequency on the first axis. The changes of frequency have opposite signs on the other axis. The density signal measures a complex projection. It need not follow the norm of the full density when the profile changes.

For charged amplitude $\sqrt{s}=0.010$ the successive partial sums are

| Field order | Charged growth ratio | Flow growth ratio | Charged frequency change | Flow frequency change |
|---|---:|---:|---:|---:|
| 1 | 1.00000 | 1.00000 | 0 | 0 |
| 3 | 0.84562 | 0.50758 | −0.00002195 | +0.00018735 |
| 5 | 0.84237 | 0.56153 | −0.00001604 | +0.00014597 |
| 7 | 0.84209 | 0.55310 | −0.00001565 | +0.00014651 |
| 9 | 0.84203 | 0.55394 | −0.00001560 | +0.00014600 |

The first correction alone would give zero charged growth at $\sqrt{s}=0.02545084$. At that amplitude the predicted flow growth ratios at orders 3, 5, 7 and 9 are $-2.19,+0.074,-2.22,-0.73$. The last correction to the charged growth ratio is larger than the preceding one. Even the accumulated charged frequency shift changes sign between orders 3 and 5. This provides no controlled zero of the joint response. A negative instantaneous projected rate would still require a test of localization, relative phase and return after additional disturbances.

The last coefficient comparison uses 48 and 54 nodes per orbit ratio with 64 and 74 samples per half-period. The initial 40 to 48 node comparison changed one ninth-order coefficient by $2.81\times10^{-4}$ in relative terms, prompting refinement. The final largest change divided by the larger of one and the last coefficient magnitude is below $9\times10^{-9}$ entrywise. This tests the integration of the retained coefficients. It supplies no bound on the remainder of the amplitude expansion or on omitted geometric modes.
