# What would it take to restore the particle?

[Nonround study](BHSM_NONROUND.md) · [Archived geometry](nonround_history.md) · [Charged flux](nonround_field.md) · [Calculation](../src/bhsm/systems/nonround_return.py) · [Tests](../tests/test_systems_nonround_return.py)

**Count a return only after a loss.** A pure heavy state can remain almost unchanged on a short interval. The restoration test starts after about half of its original occupation has left. It asks how much must cross back to reach the [previous delayed return](BHSM_MOTION.md). Recovering a particular spinor and phase requires more than reaching its heavy-sector weight.

The first calculation follows **signed charge** in the canonical field projection. The second tests **both spatial spin signs** in a positive normal-frame comparison. Their clocks and norms differ. Their results cannot be added.

## Signed evolution on the moving geometry

At both N12 endpoints, with 12 radial modes, the [longitudinal field](nonround_field.md) has **five negative coordinate-energy directions** for each scalar load below. In wall conformal units the smallest generalized stiffness relative to inertia is about $-298$. Completing the momentum square leaves that stiffness as the Schur complement, so the inertia count also holds for the full Hamiltonian. The [interior shift](nonround_history.md#coordinate-and-clock-conventions) makes a fixed-coordinate line spacelike in part of the chart. Indefinite coordinate energy alone proves neither instability nor negative probability.

Use the fixed launch basis of the [charged source](../src/bhsm/systems/nonround_source.py). Its real matrices $Q,P$ obey $2Q^TP=I$. Write the displacement and momentum as
$$
 \binom{q}{p}=F\binom{b_+}{b_-},\qquad
 F=\begin{pmatrix}Q&Q\\-iP&iP\end{pmatrix}.
$$
With matter amplitudes $a$, the state $x=(a,b_+,b_-)$ obeys $i\dot x=\Sigma Hx$ in **coordinate time**. Here $H$ is Hermitian, $\Sigma=\operatorname{diag}(I,I,-I)$ and $x^\dagger\Sigma x=1$. The reference signs stay fixed during motion. To find the exchange blocks, transform the instantaneous quadratic form on $(q,p,j_0,j_x)$ by $F$ and the current rows $J$ mapping $a$ to $(j_0,j_x)$. This gives matter block $J^\dagger H_{jj}J$, field block $F^\dagger H_{ff}F$ and cross block $J^\dagger H_{jf}F$. Free energies, spectator terms and the one-body subtraction are diagonal in these splits. Tests recover every column of the generator independently from the real equations.

Put $x_+=(a,b_+)$, $x_-=b_-$, $s=\operatorname{asinh}\|x_-\|$. Then $\|x_+\|=\cosh s$. Hermitian mixing inside a sign drops out of its norm derivative. Cauchy–Schwarz gives
$$
 |\dot s|\le\|H_{+,-}\|,\qquad
 s\le s_*=s(0)+\int\|H_{+,-}\|\,dt,\qquad
 \|x\|^2\le1+2\sinh^2s_* .
$$
For the heavy component $h$ in the positive sector this implies
$$
 \left|\|h(t)\|-\|h(0)\|\right|
 \le\sqrt{1+2\sinh^2s_*}\int\|H_{h,\mathrm{rest}}\|\,dt,\qquad
 \|h(t)\|^2\le1+\sinh^2s_* .
$$
The inequalities extend through zeros by continuity. They hold for state-dependent matrices along the actual path. Mixing between signs can enlarge the norm available to feed the heavy state. It cannot by itself replace the coupling to that state. The heavy squared amplitude is a **charge contribution** here. It can exceed one if compensated by negative reference charge.

A sampled maximum times a duration gives a numerical estimate of the integrated cost. A continuous bound requires control between samples. At the uncorrected fine endpoint the delayed tau preparation has instantaneous heavy and sign rates about 0.003917 and 8.995 per coordinate time. The muon rates are 0.0000594 and 9.182. These are frozen checks with the localization weight. The scalar and geometry in a coupled experiment can change both rates.

## Include both spatial spin signs

Use the same quotient and lapse but the positive normal terms of the field energy, omitting shift, for this comparison. Use $d\eta=N_b\,dt/R_b$, $n=NR_b/N_b$, $k=4\pi^2L^5\Lambda$, $a_*=vR_b$, $m=a_*^2/4$ and $c=(\pi a_*)^{-2}$. Keep $v$ fixed within each preparation. Use the [two-sided convention](nonround_field.md#use-the-quotient-geometry-at-each-interior-point) with one intrinsic mass. Form a positive comparison space with orthogonal channels carrying the magnitudes of both frequency residues. The negative pole has the opposite residue sign in the real response. This unitary comparison does not turn it into another physical particle.

The [angular currents](transition_kernel.md#find-the-current-before-choosing-a-propagator) distinguish two cases.

* The positive spatial sign couples to a degree-one density and its gradient. Use the normal longitudinal forms $M_L,K_L$ of the [flux calculation](nonround_field.md), with endpoint trace vector $b_L$.
* The negative spatial sign gives a constant density and transverse curl of magnitude two. Its constant density has only the instantaneous trace term. The opposite curl at the daughter vertex has zero direct transverse pairing when both curl spaces are preserved. Each vertex can still exchange with modes of its own curl.

The electric, radial and angular energies of one unit transverse vector give
$$
 M_T[f]=\int kCr |f|^2/n\,d\chi,\qquad
 K_T[f]=\int kn\left(r|f'|^2/C+4C|f|^2/r\right)d\chi + m|f_b|^2 .
$$
The round limit gives the [transverse equation](transition_kernel.md#compute-the-longitudinal-boundary-response). Use 12 radial polynomials and 96 quadrature points in each sector. For the transverse basis take $xP_j^{(0,6)}(2x-1)$, $x=4\chi/\pi$. The regular mode vanishes linearly and the kinetic weight including that power scales as $x^6$ at the pole. Its trace vector $b_T$ has all entries one.

For $K\phi_j=q_j^2 M\phi_j$, $\phi_i^T M\phi_j=\delta_{ij}$, set $t_j=b^T\phi_j$ in each sector. The longitudinal squared vertex for frequency sign $\sigma$ and current sign $s$ contains $|t_j|^2(1+s\sigma q_j)^2/(2m q_j)$. This is the [positive residue](passage_modes.md#normalize-the-two-vertices) and its reversed-frequency magnitude. The transverse response $m b_T^T(K_T-\omega^2 M_T)^{-1}b_T$ gives $m|t_j|^2/(2q_j)$ per sign. Summing both magnitudes and using completeness and Cauchy–Schwarz gives
$$
 \mathcal L=\sum_j |t_j|^2(q_j+1/q_j)/m
 \le\frac{b_L^TM_L^{-1}b_L}{m}\max_{q=q_{\min},q_{\max}}(q+1/q),
$$
$$
 \mathcal T=m\sum_j |t_j|^2/q_j
 \le m\sqrt{(b_T^TM_T^{-1}b_T)(b_T^TK_T^{-1}b_T)} .
$$
Since $M_L\ge b_L b_L^T/(3m)$ and $K_T\ge m b_T b_T^T$, the longitudinal prefactor is at most three and $m b_T^TK_T^{-1}b_T\le1$. These are finite-resolution bounds. Highest frequency and trace norms can grow with radial order.

For one incident spin the sum over neutrino spins gives scalar norm squared one, or transverse norm squared three by Pauli completeness. The two chiral weights sum to one. Including both incident spins thus costs at most $2D$ in squared Frobenius norm, with $D=c\max(\mathcal L,3\mathcal T)$. At a pair vertex the two spinors and two spectator options give sums four and twelve, hence at most $4D$ per daughter species. The instantaneous contact multiplied by $m$ has operator norm at most one. Its longitudinal entries are $1$ and $-1+b_L^TM_L^{-1}b_L/(3m)$, and the constant trace has entry one. Each angular four-current has norm at most two. Allowing $4c$ per direct heavy-to-exit entry, four heavy states and $16d$ exit states for $d$ daughter species, gives
$$
 g_H\le\sqrt{2D+(32c\sqrt d)^2},\qquad
 g_F\le\sqrt{(2+4d)D}.
$$
Here $g_H$ controls heavy-subspace exchange with everything else and $g_F$ controls total field exchange. The contact contains no second copy of the propagating pole response.

## Moving bases and internal mixing

In an orthonormal frame let $\psi'=-(ih+G)\psi$, $G^\dagger=-G$, in conformal time. For a moving orthogonal projector $P$ put $p=\|P\psi\|^2$. Differentiating gives
$$
 |(\arcsin\sqrt p)'|
 \le\|(1-P)(P'+[ih+G,P])P\| .
$$
The covariant derivative of a projector has only off-diagonal blocks. Thus $|p'|$ is bounded by twice that norm times $\sqrt{p(1-p)}$. Arbitrary unitary mixing within either block is allowed. The quoted rates use fixed subspaces in this frame with no extra cross-block connection. Any such connection, additional regular interaction or omitted angular channel needs its own integrated cost. A large spin rotation within the heavy subspace can preserve its weight and still erase the initial spin.

## Available interval

The [N12 record](nonround_history.md) supplies a positive proper duration and discrete diagnostics. Consider configuration distance at most $d_q=5.964\,10^{-7}$ and log-lapse coefficient distance at most $d_n=4.187\,10^{-5}$ about the outgoing center, rounded here. The calculation uses the largest recorded configuration displacement and endpoint log-lapse change. **The intermediate multipliers and continuous containment are unknown.**

Logarithms of $A,B,C$ have coefficient-gradient norm at most five by the N12 basis. The log derivatives of $L$ and $r$ are convex combinations of those for $A,B$. Hence each length changes in log by at most $5d_q$, $k$ by $25d_q$ and $n$ by $5d_q+2\sqrt{12}d_n$. Positivity of the quadrature forms bounds both mass matrices within factors $\exp(\pm(40d_q+2\sqrt{12}d_n))$ of their initial forms. The stiffness matrices use 50 in place of 40, covering the longitudinal $r^{-3}$ term. The min-max principle bounds frequencies within $\exp(\pm(45d_q+2\sqrt{12}d_n))$. Apply these factors to the trace bounds and $\exp(\pm10d_q)$ to $m$.

Grant the recorded proper duration $T_b$. Then $\Delta\eta\le T_b e^{5d_q}/R_b(0)<1.126803\,10^{-7}$. The empty preparation uses $a_*=209.9314\ldots$ at launch. For either family the probability of losing the heavy sector in this positive comparison is at most $\sin^2(g_H\Delta\eta)<8.92\,10^{-18}$. This is survival.

For the loaded cases set $a_*$ to the earlier first-match value at launch, 433.656 for tau or 6669.634 for muon. Grant the saved delayed occupations as inputs. The old preparation is not supplied by N12, and its old match need not remain resonant. Use the [passage](../artifacts/systems/passage.json) and [motion](../artifacts/systems/motion.json) probabilities as comparison targets. For incoming $p_i$ and larger target $p_t$, $B_{\rm need}=\arcsin\sqrt{p_t}-\arcsin\sqrt{p_i}$.

| Heavy state | Incoming | Target | Required angle | Available angle at most | Conformal time needed at least |
|---|---:|---:|---:|---:|---:|
| Tau | 0.497592 | 0.940862 | 0.54216 | $1.668\,10^{-9}$ | 36.64 |
| Muon | 0.499808 | 0.983614 | 0.65723 | $4.251\,10^{-10}$ | 174.21 |

The independent field test requires lowering $p_F$ to at most $1-p_t$ even if every other product can become heavy. It requires over 0.542 radians for tau and 0.657 for muon. The field budgets are below $3.73\,10^{-9}$ and $7.37\,10^{-10}$ respectively. The short witness is **not** an upper limit on the physical lifetime of the cap.

## Accumulation and resets

With identical bounds and perfect phase accumulation, reaching the target requires at least 325 million such windows for tau or 1.546 billion for muon. This divides the required angle by the available angle and assumes no independent transfer at the joins. The archive does not construct these repeated intervals.

For a linear passive map $S$ in the positive comparison, $\|S\|\le1$. Put $\rho=\|P_{\rm out}S(1-P_{\rm in})\|$. Projecting the output on any unit heavy direction gives a row of norm at most one whose complement part has norm at most $\rho$. Maximizing its overlap with the input gives
$$
 \arcsin\|P_{\rm out}S\psi\|
 \le\min\left(\pi/2,\arcsin\|P_{\rm in}\psi\|+\arcsin\rho\right).
$$
A block-preserving passive reset cannot increase unconditioned heavy weight. Discarding the other sector and renormalizing would hide the loss. A passive rotation **can** restore weight by transferring it. After one interval it needs a cross amplitude of at least 0.51598 for tau or 0.61092 for muon. A two-state rotation saturates this bound. A reset applied in the signed model requires a separate charge and energy balance.

The [constant geometric reset](BHSM_AETHER_RESET_HESSIAN_MATTER_CONES_V15_93.md) has zero derivative on its selected component. It supplies no linear charged transfer matrix. A constant preparation could impose a state while erasing the incident phase, which would leave its preparation energy and charge to explain. The [spin glue](BHSM_FOUNDATIONAL_DIRAC_SPIN_GLUE_V14_45.md) fixes a seam convention, and the [metric and material flux](BHSM_N3_EVENT_PROJECTED_CALDERON_FLUX_V17_92.md) concerns different variables. Neither determines the charged current crossing this event. A full restoration claim requires the incoming particle, its angular and radial fields and their actual junction on the same clock.
