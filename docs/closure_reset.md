# What must move to bring the charge back?

[Closure](BHSM_CLOSURE.md) | [Prior example](redistribution_current.md) | [Bounds](../src/bhsm/systems/closure_reset.py) | [Tests](../tests/test_systems_closure_reset.py)

**To recover the initial charge dipole in one unit of conformal time, the four charged states must move more than 0.12149 radians away from their free evolution in projective distance.** Restoring just one of their current moments requires more than 0.41489 radians. These are necessary conditions. They hold for arbitrary time histories on a shared chart and do not require winding to remain defined.

Use the [same opposite-side launch](cycle_rank.md), $|s|\le\mu_0/30$, both occupied spins, both subtractions and the fixed round frame of the half-densities. A reset refers to these signed moments in this frame. The total field can return while the surrounding carriers still supply the missing dipole. Keep their conserved current separate with zero additional charge density initially.

## Read the target backward

Write $F=(f_1,f_2,f_3,f_4)/2$, a unit vector in the direct sum of four spatial Hilbert spaces with normalized round measure. Let $S$ act by $+1$ on additions and $-1$ on subtractions. For $t=-w_3$ and $v=(w_2,-w_1,w_0)$ the two self-adjoint observables are
$$
 O_d=St,\qquad O_j=S\alpha\cdot v .
$$
Their expectations are $D_c/4$ and $3J_c/4$ in the [earlier moment convention](cycle_return.md). At launch $D_c=d>0.999999$, $J_c=0$. Write $F_0$ for the solution with constant reference mass $\mu_0$ and the free round generator. At time one its signed density and current are $4ct$ and $-4b v$, where
$$
 c=d\cos\omega<0.540303,\qquad b=d\omega\sin\omega>0.841469.
$$
The unsigned sum of the four free densities is exactly four throughout. These follow from the [massive spin trace](cycle_rank.md#compare-with-the-driven-electric-and-magnetic-field) and $1-\mu_0^2/4<\omega\le1$.

Put $G=F(1)$ and $L=F_0(1)$. For either observable choose $0<x<1$ and $M=(1+x^2)I-2x O$. The operator is strictly positive. Cauchy-Schwarz applied with $M^{1/2}$ and its inverse gives
$$
 |\langle L,G\rangle|^2\le
 (1+x^2-2x\langle O\rangle_G)\langle L,M^{-1}L\rangle .
$$
Integrating over the sphere gives
$$
 \langle M^{-1}\rangle_L=
 \begin{cases}
 1+cx/2 & (O_d),\\
 [1+x^2-b(3x+x^3)/2]/(1-x^2)& (O_j).
 \end{cases}
$$
For the first, integrate $(1+ct)/(1+x^2-2xt)$ under the marginal $(2/\pi)\sqrt{1-t^2}\,dt$. For the second, $O_j^2=1-t^2$, so the integrand is
$(1+x^2-2xb(1-t^2))/[(1+x^2)^2-4x^2(1-t^2)]$.
One way to evaluate both is to put $t=\cos u$ and use
$(1-x^2)/(1-2x\cos u+x^2)=1+2\sum_{k\ge1}x^k\cos(ku)$.
The current integral splits into the two denominators with $\cos u$ replaced by $\pm\sin u$. After the weight $2\sin^2 u$ the first three Fourier modes suffice.

Insert the respective targets $d/4$ and zero. The test values $x=1/8$ and $x=0.278$ give the two lower bounds on $\theta=\arccos|\langle L,G\rangle|$ above. They are inequalities chosen near the minima of the explicit bounds. No field frequency, operator or material coefficient is selected by them. The equality direction of this single-observable test is $M^{-1}L$, which need not satisfy the full dynamics.

## Which terms can provide that motion?

Along a given evolution write $H=H_0+V$, including every changed term in $V$. Assume a common self-adjoint evolution on the transported half-densities, or an equivalent unitary propagator along the solution, with all displayed norms finite. This includes state-dependent coefficients evaluated on the actual history. For either path $Y=F_0,F$ define
$$
 {\cal A}(Y)=\int_0^1\|VY-\langle Y,VY\rangle Y\|\,du.
$$
Both actions are at least $\theta$. Indeed, the curves $U(1,u)F_0(u)$ and $U_0(1,u)F(u)$ connect the two endpoints in opposite directions. Their derivatives are the transported vectors $\pm iVY$. Removing the parallel phase leaves the indicated speeds. The spherical distance after any phase choice is at least $\arccos|\langle L,G\rangle|$. Thus a large common phase cannot pay this cost.

For example in the [geometric convention](recovery_margin.md#inputs-and-convention) use
$$
 V=-i\alpha_iP_i{}^j e_j+\Delta\mu Z+U_{\rm other}
   -\alpha\cdot(I+P)A .
$$
For the free legs, the triangle inequality bounds the action by the integral of
$$
 \sqrt{(1-s)/2}\,\|K(P)\|_2+\|\Delta\mu\|_2+
 \big\|\,\|U_{\rm other}\|_{\rm op}\,\big\|_2+\|(I+P)A\|_2.
$$
Here $K(P)$ is the pointwise operator norm of $\sum_{ij}P_i{}^j\eta_j\sigma_i\sigma_j$, $\eta=(-1,-1,1)$. Only the upper spatial frequency has a derivative, $e_jT=i\eta_j\sigma_j T$. For real $P$ the contracted matrix is a real scalar plus $i$ times a real Pauli vector, with both singular values equal. The potential bounds use the constant **unsigned** free density. No bound on the actual concentration of the legs is required. Keep the entire connection remainder and any new mass direction in $U_{\rm other}$, without counting $\Delta\mu Z$ again.

A further test retains the sign. Let $\gamma\langle L,G\rangle=|\langle L,G\rangle|$, $|\gamma|=1$, $m=\langle L,OL\rangle$ and $q=\gamma G-L$. Transport the target backward as $B_O(u)=U_0(u,1)(O-m)L$. Then
$$
 \langle O\rangle_G-m=
 2\int_0^1\operatorname{Im}\langle B_O(u),\gamma V(u)F(u)\rangle\,du
 +\langle q,(O-m)q\rangle .
$$
This follows by Duhamel's formula with the inner product linear in its second argument. Only the detector $B_O$ is confined to spatial polynomials of degree at most two. The source uses the full evolving state. Since $\|q\|\le\theta$, a dipole reset with either action at most 0.15 requires the signed integral to exceed 0.0446. Current reset with either action at most 0.5 requires its integral to exceed 0.096. A large force in an unrelated direction can fail both tests.

## Convert the action into field and pressure requirements

The rest of the numerical bounds take a **round** metric, temporal gauge $A(0)=0$ and integrated non-photon contribution on the free legs at most $0.0001$. This is a comparison allowance. For the [saved inverse example](redistribution_current.md#include-scalar-and-neutral-feedback) it follows from $0.00045(1/128+(129/128)10^{-7})+(3/8)0.00014<0.0001$. A new history must justify its own allowance. In general subtract its actual bound from the action threshold and use the positive part $a$.

Allow a spatially uniform kinetic weight $z(u)\ge1$ and write
$$
 E=-A',\qquad D=zE,\qquad B=\operatorname{curl}A,\quad
 I=\int_0^1 z^{-1}\,du,\quad \lambda=1/(32\pi^2).
$$
The unweighted field reading is $U_1=(\|E\|_2^2+\|B\|_2^2)/(2\lambda)$. The instantaneous weighted field energy is $U_z=zU_1$. The comparison field pressure trace uses this same conformal energy at fixed weight. Work and stress of the mechanism changing $z$ are separate.

A reset needs $\int\|A\|_2>a$. Integrating the electric field from launch bounds this integral by $\int w\|E\|_2$ with $w=1-u$. If $A(1)=0$, integrate forward on the first half and backward on the second to use $w=|u-1/2|$. This stronger endpoint condition does not follow from return of $D,B$ alone. Write $k=\int w^2$, equal to $1/3$ or $1/12$. Cauchy-Schwarz gives
$$
 a^2<2\lambda k\int U_1,\qquad
 a^2<2\lambda k I\max U_z,\qquad
 a<\|w\|_\infty I\max\|D\|_2 .
$$

| Required quantity | Charge dipole returns | Current moment returns |
|---|---:|---:|
| Mean $U_1$ and separately $I\max U_z$ | $>6.97$ | $>81.4$ |
| Same quantities if $A$ also returns | $>27.8$ | $>325$ |
| $I^2\max\|D\|_2^2/(2\lambda)$ if $A$ returns | $>9.29$ | $>108$ |

The last row is a displacement reading. It is not the field energy for variable $z$. Without return of $A$ divide its bounds by four.

For **unit** $z$ with the saved longitudinal displacement, zero initial magnetic field and a conserved extra source, the round Maxwell propagator gives
$$
 \int\|A\|_2\le\frac{\|D(0)\|_2}{2}
 +\frac\lambda2\int_0^1(1-u)^2\|j_{\rm legs}+j_{\rm extra}\|_2\,du .
$$
Integrate the unitary field bound twice. Since $\|D(0)\|_2<0.00367$, the weighted current integral must exceed 75.4 or 260.5 respectively. To obtain an extra-source lower bound subtract an upper bound on the corresponding leg integral. Unit normalization alone controls the spatial integral of current magnitude, not its RMS. For a [single rise and fall](closure_response.md) the variable weight gives a separate bound. Write $Z_p=\max z$. Subtract the static initial longitudinal $D(0)$ with zero magnetic field. It solves the homogeneous equations since $z$ has no spatial dependence. For the remaining field the norm of $(D/\sqrt z,\sqrt z B)$ grows freely at rate at most $|(\log z)'|/2$ by cancellation of the curls. A spatial current impulse at $s$ changes $D$ at $u\ge s$ with gain at most
$$
 \lambda\sqrt{z(u)/z(s)}\exp[\operatorname{Var}_{[s,u]}(\log z)/2]
 \le \lambda Z_p/z(s).
$$
Divide by $z(u)$ and integrate over $s\le u$ to bound the potential at every time. With $J_{\max}=\sup\|j_{\rm legs}+j_{\rm extra}\|_2$, the triangle has weighted area $I^2/2$, so
$$
 a<0.00367 I+\lambda Z_p I^2 J_{\max}/2 .
$$
For $I\le1/8000$, $Z_p I\le5/4$ this forces peak total RMS current above **490000** for dipole reset or **1670000** for current reset. These are inverse requirements on this pulse class, distinct from a projection of one chosen material current.

## A low field cost leaves charge outside

Assume the same non-photon allowance and mean $U_1$ at most $0.723$ times the original unweighted launch energy $2\lambda d^2/3$. The same absolute bound on mean $U_z$ suffices. The action on free legs is below 0.0019, or below 0.001 if $A$ returns. In the dipole inequality take $x$ equal to this upper bound and use $\cos^2\theta\ge1-\theta^2$. If $D$ returns, Gauss forces the total dipole back to $d$. Thus the extra carriers must retain **more than 0.452** of the dipole, or **more than 0.4558** if $A$ also returns. This holds for every waveform satisfying the conditions. The same charge can move between local enclosures without changing its global integral. Zero net charge does not close the dipole account.
