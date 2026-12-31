# Can the neutral fields protect the occupied winding?

[Redistribution](BHSM_REDISTRIBUTION.md) | [Launch](recovery_scalar.md) | [Rank test](cycle_rank.md) | [Rational bounds](../src/bhsm/systems/redistribution_neutral.py) | [Tests](../tests/test_systems_redistribution_neutral.py)

**The intrinsic neutral response is too small on the round trajectories below.** The upper occupied block still loses rank between conformal times 0.06 and 0.80. This comparison evolves the two neutral connections, the shared scalar and the four charged legs together, including spatial feedback. It excludes protection of this particular winding by these mechanisms alone. It does not decide the fate of another observable or of a state with different sources, material forces or nonround geometry.

Use the [same preparation](parent_antipode.md), $|s|\le\mu_0/30$, no independent radiation and the [local kinetic weights](coupled.md) 6 and 10. Take the scalar modulus initially one at rest with the uniform phase momentum of the launch. There are no additional carriers. In the round metric $R_0^2r^2(-d\tau^2+g_{\rm unit})$, prescribe any positive $C^1$ radius ratio satisfying
$$
 r(0)=1,\quad |r-1|\le0.033,\qquad
 h=r'/r,\quad \int_0^{0.8}|h|\,d\tau\le0.08 .
$$
This allows the earlier sinusoidal control and a single excursion to 1.030 and back. The speed restriction concerns total variation in conformal time. There is no bound on pointwise speed or acceleration in this argument. A parent trajectory must meet these conditions on the same clock.

## Separate the photon and the difference field

For the kinetic combination $(3w+5b)/8$ use the charge-scaled photon and temporal gauge of the rank test. Write $(\Phi,N)$ for the time and spatial potentials of the orthogonal difference $w-b$ in the gauge with real scalar $a>0$. The [rest-frame charges](recovery_scalar.md) give
$$
 Q=(5T_3-3Y_{\rm hyp})/8=I/8+X/4,\qquad
 \kappa=1/[2\pi^2(60/16)]=2/(15\pi^2).
$$
The fermion Hamiltonian gains $Q(\Phi-\alpha\cdot N)$ and the mass is $\mu_0 r a Z$. A scalar phase $\theta$ is removed by multiplying each leg by $\exp(2i\theta Q)$, giving the previous alignment times a common phase. Thus the two block ranks are the same in these aligned conventions. The scalar charge under the difference generator is $-1/2$. With $W=W_H(0)/R_0$ between 869000 and 870000 define $m^2=\kappa Wr^2/4$, so $52<m<57$.

Denote by $\Sigma_L$ the signed sum of the four bilinears with matrix $L$. Put $q=\Sigma_Q$, $j=\Sigma_{Q\alpha}$, $S=-\mu_0ra\Sigma_Y/2$ with $Y$ the rest Pauli matrix. The commutator with the mass gives $q'+\operatorname{div}j=S$. With $D=-N'-\nabla\Phi$, $B=\operatorname{curl}N$ the difference equations are
$$
 \operatorname{div}D=\kappa q-m^2a^2\Phi,\quad
 D'=\operatorname{curl} B-\kappa j+m^2a^2N,\quad B'=-\operatorname{curl}D,
$$
$$
 \Phi'=-\operatorname{div}N-2h\Phi
 -2(a'\Phi+\nabla a\cdot N)/a+\kappa S/(m^2a^2).
$$
The last line is the scalar phase equation, equivalently conservation of the combined charge. It propagates Gauss. The [radial equation](shared_higgs.md) has $H^2=2\lambda_H(v_0R_0r)^2$ for any constant $\lambda_H>0$ and reads
$$
 a''+2ha'-\Delta a+(H^2/2)(a^2-1)a
 =a(\Phi^2-|N|^2)/4-\mu_0\Sigma_Z/(Wr).
$$
These factors follow from the scalar kinetic weight $Wr^2$ in conformal time and the fermion mass $\mu_0ra$. At launch $\Phi=-4x/W$, $N=B=0$, $D=-\kappa d\nabla t/6$, using the launch $x,d$ and $t=-w_3$. The phase term recovers the saved acceleration $(2x/W)^2-4\mu_0 z/W$. The photon already accounts for the common part of the two Gauss fields.

## Resolve the rapid longitudinal oscillation

Use the exact massive free legs of the [rank proof](cycle_rank.md) at constant $\mu_0$. Their signed $\Sigma_X=-4x$, $\Sigma_{X\alpha}=0$ and $\Sigma_Y=0$ throughout. Indeed reversal negates the rest and spin Pauli matrices separately and the antipode negates their interference terms. The diagonal spin sum vanishes. Thus
$$
 q_0=-x+(d/2)\cos(\omega\tau)t,\qquad
 j_0=-(d\omega/2)\sin(\omega\tau)v .
$$
Use these sources with $a=1$ for the comparison only. With $g=\nabla t$, $u=v-g/3$, write
$\Phi_0=-4x/(Wr^2)+p\,t,\ N_0=l g+n u$.
Gauss and the phase equation give
$$
 (m^2+3)p=\kappa d\cos(\omega\tau)/2-3l',\qquad p'=3l-2hp.
$$
Since $\operatorname{curl}u=-3u$,
$$
 l''+(m^2+3)l=-\kappa d\omega\sin(\omega\tau)/6+2hp,\qquad
 n''+(m^2+9)n=-\kappa d\omega\sin(\omega\tau)/2.
$$
Only $l'(0)=\kappa d/6$ is nonzero among the four oscillator data. Discarding this initial velocity would suppress the main transient.

For either oscillator $y$ of frequency $\nu$, put the sinusoidal term $F$ in the shift and the remaining force in $G$. Use the Euclidean norm of $(y',\nu(y-F/\nu^2))$. Its growth is bounded by $|h|$ times itself plus
$|G|+(|F'|+2|hF|)/52$ because $|\nu'/\nu|\le |h|$. Use $\omega,d\le1$, $\int|F'|\le\kappa/6$ or $\kappa/2$ respectively, and growth factor $e^{0.08}<1.088$. Assuming $|p|\le6\cdot10^{-6}$ gives the same bound strictly from Gauss. Then $|l|<0.000050$ and $|n|<0.000006$. This keeps the signs of both forcings and controls arbitrary reversals of the radius within the variation limit.

Use the [lifted norms](recovery_margin.md#analytic-budget) at $\sigma=1.05e^{-0.01\tau}$. Let $c=4/(869000\cdot0.967^2)$ bound the mean potential. The sum of the two first-harmonic potential norms is bounded by $d_1<0.000117$, using $2.348(|p|/2+0.867|l|+0.817|n|)$ with the unrounded oscillator bounds in the calculation.

## Bound the nonlinear return into the same legs

Bootstrap the rank proof's per-leg analytic error from free motion $e\le0.000225\tau+0.0082\tau^2$. This gives $e<0.0055$ and each leg norm below 2.36. By the product constant three, $|\Sigma_Z|_*,|\Sigma_Y|_*<67$ and $|j-j_0|_*\le(3/8)20.1e$. Here $3/8=\|Q\|$ and $\|\alpha\cdot N\|=|N|$ for real vectors.

Write $b=a-1$. Bootstrap $|b|_*$ and the joint norm of $(b',\nabla b,Hb)$ by $\eta=10^{-7}$ and $|\Phi|_*+|N|_*$ by $P=0.000128$. The radial energy norm grows at rate at most $2|h|$ times itself plus
$$
 3P^2(1+3\eta)/4+67\mu_0/(0.967W)+(9/2)\eta^2(1+\eta).
$$
The last term pairs the two factors $Hb$ in the quadratic and cubic remainders. No upper bound on the quartic is needed. The initial error is zero. Integration gives a strict improvement on $\eta$, including $b$ by integrating $b'$.

Subtract the driven solution and take the joint norm of
$(\Delta D,\Delta B,m\Delta N,m\Delta\Phi)$, where $\Delta$ here denotes a difference of solutions. Curl, the paired gradient and divergence, and the $m^2N$ term cancel in the band energy derivative. Since $m'/m=h$, the remaining homogeneous growth rate is at most $|h|$. A bound for the source is
$$
 \kappa(3/8)20.1 e
 +3(57)^2(2\eta+3\eta^2)P
 +57\frac{6\eta P+\kappa\mu_0(1.033)67/(2\cdot52^2)}{1-3\eta}.
$$
The second term bounds the change from $a^2-1$. The last uses the geometric series for $1/a$ after cancelling one $a$ in $S$. The derivative of the radial scalar already belongs to its energy. The estimate therefore loses no spatial derivatives. Integrating gives norm below 0.0002, so the sum of potential error norms is at most $d_2=1.415(0.0002)/52$. The rational check gives $c+d_1+d_2<P$.

## Return to the existing rank test

The grouped multiplier $U_*=\mu_0(0.033+1.033\eta)+(3/8)P<0.000063$ can exceed the older operator allowance. The actual forcing is smaller. Each first-harmonic potential times a free leg has RMS at most its own RMS before multiplying by $3/8$. The potential square is even under the antipode and the free density is one plus an odd part. Thus assigning the product grade two costs at most $1.05\sqrt{14/5}<1.76$ relative to the grade-one norm. The multipliers for the mean and arbitrary residual potentials are 2.348 and 2.5 respectively. For the full leg the combined mass drift and neutral forcing is bounded by
$$
 \mu_0[2.348(0.033)+2.5(1.033)\eta]
 +(3/8)(2.348c+1.76d_1+2.5d_2)+3U_* e <0.000123 .
$$
This fits the $2.5(0.00005)=0.000125$ forcing term of the [remainder inequality](cycle_rank.md#bound-the-remainder). On the round sphere the spatial frame and Maxwell constitutive perturbations vanish. The additional $13W$ term there is unnecessary here. The photon current, all earlier trial bounds and the rectangle proof therefore apply unchanged.

All bootstraps start strictly inside the constant bounds, with the vanishing spinor error controlled by the same initial slope as before. The lifted equations close on finite grade prefixes. Linear spatial derivatives preserve each band and cancel in the joint energies, including the pair $(b',\nabla b)$ by integration by parts. Products respect the filtration and inversion of $1+b$ converges in it. The uniform bounds give convergence with spatial derivatives at a smaller radius above one. Ordinary difference energy estimates there give smooth uniqueness. This continues the solution through 0.8 on the prescribed metric even if a rest block loses rank. There is no inverse of that block in the evolution equations.
