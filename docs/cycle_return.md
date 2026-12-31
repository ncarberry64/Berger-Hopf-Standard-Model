# The radius can return before the charge and current

[Cycle study](BHSM_CYCLE.md) · [Launch](induction_phase.md) · [Bounds](../src/bhsm/systems/cycle_return.py) · [Tests](../tests/test_systems_cycle_return.py)

**One prescribed breathing period cannot restore the initial charge and current in the comparison below.** At conformal time one, the signed charge dipole is between 0.52 and 0.56, down from almost one. The current moment is below −0.83 and began at zero. The current is still nonzero at each integer time through six. This excludes exact recurrence at these times even after a spatial rotation. A disturbance could still shrink relative to the continuing motion of the undisturbed state.

## Which motion is being compared?

Use the [opposite-side launch](parent_antipode.md), $|s|\le0.000061$ and the same two occupied and two subtracted half-densities as in the [joint calculation](recovery_joint.md). Use zero initial photon potential, no transverse radiation and the specified longitudinal electric displacement. Follow the charged legs and common photon in the fixed round chart. Let $t=-w_3$, $\mathbf v=(w_2,-w_1,w_0)$ and let brackets mean normalized round measure. Use the signed half-density charge and frame current of the [spatial estimate](recovery_margin.md). The two readouts are
$$
 D_c=\langle t\rho\rangle,\qquad J_c=\langle\mathbf v\cdot\mathbf j\rangle/3 .
$$
At launch the current vanishes pointwise. A full return in this chart needs both readouts to match. The second readout need not equal the time derivative of the first after interactions.

Keep the metric and neutral response as coefficient inputs. Use the analytic band definitions of that estimate with the following changes.

* Use **round Coulomb gauge** for the photon and $\sigma=1.05\exp(-\tau/150)$ through $\tau=6.4$. The weight remains above one. Compare against free rest vectors with fixed $\mu_0$. Include the entire subsequent change in dimensionless mass in $U$.
* Require $W=|P|_*+|U|_*\le0.0005$ and $C=|M|_*+L(M)\le0.0005$ throughout. The same charged sector, formal self-adjointness, charge continuity and absence of independent photon sources are necessary. Spatial connections from neutral fields and any choice of scalar alignment must be included in the budget. The prescribed sinusoidal radius alone costs less than $0.000004$ here.

These conditions are sufficient inputs, not consequences of the earlier short-time result. A physical parent solution must justify them. Time one is one radius cycle only in the prescribed example.

## Remove the known wave before bounding corrections

For $d=\sqrt{1-s^2}\,\alpha_1^\dagger\alpha_2$ and $\omega=E_2-E_1$ the free density and current are $4d\cos(\omega\tau)t$ and $-4\omega d\sin(\omega\tau)\mathbf v$. Thus the free readouts are $d\cos(\omega\tau)$ and $-\omega d\sin(\omega\tau)$. Both $d\omega$ and $\omega$ exceed 0.999999. Write $g=\nabla t$, $w=\mathbf v-g/3$. In the invariant frame $w$ is divergence free and $\operatorname{curl} w=-3w$ by $e_j W_{\rm group}=i\sigma_j W_{\rm group}$ in the spinor construction. Here $\|g\|_2^2=3/4$ and $\|w\|_2^2=2/3$.

With $\lambda=1/(32\pi^2)$ the round Maxwell solution forced by these free data is
$$
 \bar\Phi=\frac{4\lambda d}{3}\cos(\omega\tau)t,\qquad
 \bar A=-\frac{4\lambda d\omega}{9-\omega^2}
  [\sin(\omega\tau)-(\omega/3)\sin(3\tau)]w.
$$
These follow from Gauss and the forced transverse oscillator with squared frequency nine. Put $\bar F=(-\nabla\bar\Phi-\bar A',\operatorname{curl}\bar A)$. The RMS bounds on $\bar\Phi,\bar A,\bar F$ are $0.00212,0.00173,\sqrt{14/3}\lambda$ respectively. For the last bound the longitudinal and transverse vectors are orthogonal in the integrated inner product. The analytic bounds are $0.005,0.0041,F_*=0.017$ by the degree-one multiplier. This separates the sustained forcing from the feedback error.

## Control all spatial modes

Let $y$ be the maximum per-leg analytic error from the free solution and $f$ the analytic error of the Maxwell pair $(D,B)$ from $\bar F$. Use the same lifted products and free multipliers as in the [earlier bound](recovery_margin.md#analytic-budget). Each signed source error costs at most $S_y=(20+12y)y$. The inverse of curl on transverse data costs at most $1/2$, and the scalar Poisson inverse costs $1/3$ by the [round estimates](parent_transport.md#why-the-full-spatial-estimate-closes). Coulomb gauge gives $-\Delta\Phi=\lambda\rho+\operatorname{div}(MD)$. For the divergence term the inverse costs $1/\sqrt3$ before multiplication. Consequently
$$
 V=0.005+\lambda S_y/3+2C(F_*+f),\qquad L_A=0.0041+f/2
$$
bound the full scalar and vector potentials. The positive comparison inequalities are
$$
 \begin{aligned}
 y'&\le(2.5+3y)[W+V+(1+3W)L_A],\\
 f'&\le9C(f+2F_*)+\lambda[(1+3W)S_y+30W].
 \end{aligned}
$$
The metric curl on the known first harmonic costs an extra degree, giving the factor two on $F_*$. The weighted radius absorbs the two derivative losses since $1/150>\max(6W,9C)$. All inverses preserve the lifted round grades. The finite-prefix argument and continuation at a smaller analytic radius from the spatial estimate therefore apply, including Gauss by current continuity. For the scalar inverse remove the constant grade-wise. Its summed source is neutral.

For the RMS estimate let $z$ be the maximum leg error and $a$ an upper comparison for the RMS transverse vector potential error. Set $S_z=(11.36+4y)z$ from the four bilinear differences. Evolve the spinor error with the full Hermitian Hamiltonian acting on the error. Only the new forcing on the free leg must be bounded. Products of either free potential with a free leg have RMS equal to the potential RMS. Indeed the potential square is even under the antipodal map, the free density is one plus an odd function and the contracted Dirac velocity squares to the squared vector length. The free spinor has supremum below 1.42. Use
$$
 \begin{aligned}
 z'&\le W+0.00212+0.00173\\
 &\quad+1.42[\lambda S_z/3+0.58C(F_*+f)+0.00173W+(1+W)a],\\
 a'&=\lambda[(1+W)S_z+4W]/2+C(F_*+f).
 \end{aligned}
$$
The last line follows by applying inverse curl to the transverse part of the Duhamel integral of the round Maxwell pair. It cancels curl on both metric terms. The transverse propagator is unitary, so no derivative of the unknown field is lost. The derivative bound is for the positive comparison integral, not the instantaneous derivative of the norm.

## Identify possible return times

All four bounds start at zero. The [calculation](../src/bhsm/systems/cycle_return.py) uses rational boxes of length $1/100$. For each step add $(0.45,0.08,0.012,0.002)/100$ to the previous upper endpoint. Each increasing right side at this trial corner is strictly below the corresponding trial slope. Integrate that ceiling and round each endpoint upward to a multiple of $10^{-12}$. The first two variables close independently. This gives $z(1)<0.0046$ and $z<0.0363$ throughout.

The free RMS norms after multiplication by $t$ and by the velocity along $\mathbf v$ are $1/2$ and $\sqrt3/2$. Hence the readout errors are at most $4(z+z^2)$ and $4(\sqrt3 z+z^2)/3$. They are below 0.154 and 0.086 respectively. The initial slope ceiling $z\le0.012\tau$ keeps $J_c<0$ through time one for positive time. On $[1,5.2]$ the dipole stays below 0.70. On $[5.2,6.18]$ the current moment is positive. Thus the initial pattern cannot recur in the fixed chart through 6.18. The arithmetic also verifies $|J_c|>0.055$ at each integer from one to six.

Between 6.18 and 6.4 the current moment crosses zero with $D_c>0.839$. Only one projection has returned to zero. This does not show recurrence of the full current or field, material work balance, or protection of the winding.
