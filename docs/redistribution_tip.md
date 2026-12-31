# What changing the parent geometry can do at a tip

[Redistribution](BHSM_REDISTRIBUTION.md) · [Earlier round calculation](cycle_material.md) · [Calculation](../src/bhsm/systems/redistribution_tip.py) · [Checks](../tests/test_systems_redistribution_tip.py)

**Smooth changes of lapse, radial length and axial shape leave a force that the tested moving material cannot absorb.** The pressure source keeps its sign even when the two occupied levels read the distorted geometry differently. This concerns the launch of the reflected material carrying the contact. A freely varying normal state and the subsequent winding evolution require separate equations.

## Check which angular energy is varied

Use the [same spinors](induction_shear.md), opposite-side deficits and [two neutral Gauss fields](recovery_scalar.md). Measure lengths in the launch radius and energies in its inverse. Keep the initial half-densities and scalar momentum fixed. There is no spatial gauge potential on this slice. Brackets denote the normalized average in depth with probability $P\,dx$. For lapse $n$, radial scale $B$ and angular lengths $a,a,c$ put
$$
 L=\langle n\rangle,\quad X=\langle nc/a^2\rangle,\quad
 Y=\langle n/c\rangle,\quad Z=\langle n/a\rangle .
$$

The [projected rulers](volume_source.md) $A_*=L/\sqrt{XY}, C_*=L/Y$ reproduce the lower spatial magnitude $Y+X/2$ in the common clock. The higher mode has local magnitude $2/a+c/(2a^2)$. Its direct average is **$2Z+X/2$**. Using the same two rulers everywhere would give $2\sqrt{XY}+X/2$. By Cauchy–Schwarz on $\sqrt{nc}/a$ and $\sqrt{n/c}$, $Z\le\sqrt{XY}$ with equality precisely when $c/a$ is constant on the populated depths. A changing shear generally requires a third moment even at launch.

Let $p=(1+s)/2$, $k_i=3/2,5/2$, $x_i=k_i/\sqrt{k_i^2+\mu^2}$ and $\bar z=\sum_i p_i\mu/\sqrt{k_i^2+\mu^2}$ for $p_i=p,1-p$. The common spin energy is
$$
 H_D=4\mu\bar z L+4p x_1(Y+X/2)+4(1-p)x_2(2Z+X/2).
$$
This averages the local Hermitian angular operator in the initial state. The interference integrates to zero in the invariant angular average. For comparison substitute $\sqrt{XY}$ for $Z$ only on the effective metric path.

Keep the scalar and electric sectors on the same effective metric in both tests. This is an explicit reduction hypothesis. The theory has yet to derive the simultaneous projection of all fields. Let $J=2\bar x^2/W$ be the [saved scalar kinetic energy](recovery_scalar.md) and $U$ the combined electric energy of the two neutral directions at the unit round launch. The latter already includes the photon. At fixed scalar momentum the inverse angular volume gives $H_S=JXY^2/L^2$. At fixed round displacement the squared lengths in the electric energy give $H_E=U(2Y+X)/3$, using equal integrated squared components of the round gradient. The coordinate Gauss constraints persist. This displacement can have a transverse part in the new metric.

Alternatively, impose purely longitudinal data on the new metric. The charge harmonic has positive Laplacian eigenvalue $2/A_*^2+1/C_*^2$. Equivalently, scale the two transverse displacement components by $d$ and the axial one by $3-2d$ to preserve the divergence. Minimizing $U[2Yd^2+X(3-2d)^2]/3$ gives $d=3X/(2X+Y)$, precisely the gradient solution, and $H_E=3U XY/(2X+Y)$. These are alternative preparations. Neither calculation adds a distributed gauge field to the intrinsic energy.

## The coefficient seen by a shrinking orbit

Put $\rho=\pi/2-x$ with $x$ increasing toward the pole. Consider smooth axial caps with
$$
 B=B_0+O(\rho^2),\quad n=n_0+O(\rho^2),\quad
 a,c=B_0\rho[1+O(\rho^2)],\qquad B_0,n_0>0.
$$
Each leading expansion has smooth even corrections in regular distance. A conical end, a zero of the lapse and a non-invariant angular source are outside this test. For $H=H_D+H_S+H_E$, varying $P$ gives
$$
 \Psi=\frac{\delta H}{\delta P}
 =H_L n+H_X nc/a^2+H_Y n/c+H_Z n/a
 =C/\rho+O(1),\qquad C=\frac{n_0}{B_0}(H_X+H_Y+H_Z).
$$
An additive normalization constant is immaterial. Write $\mathcal D=\partial_X+\partial_Y+\partial_Z$. The derivatives at fixed canonical data satisfy
$$
 \mathcal D H_D=K=6p x_1+10(1-p)x_2,\qquad
 \mathcal D H_S=JY(2X+Y)/L^2>0.
$$
Replacing $Z$ by $\sqrt{XY}$ raises the first derivative by $4(1-p)x_2[(X+Y)/\sqrt{XY}-2]\ge0$. The electric derivative is $U$ for fixed displacement and $U[1+2(X-Y)^2/(2X+Y)^2]$ for the gradient solution.

In particular **$C B_0/n_0>8.00212$** for the saved mass control and the entire launch interval $|s|\le0.000061$. For a rational check use $x_i\ge l_i=1-\mu^2/(2k_i^2)$ and $K\ge3(1+s)l_1+5(1-s)l_2$, minimized at the upper edge of this interval. The squared rest overlap is $(1+x_1x_2+\mu^2/(E_1E_2))/2$ with $E_i=\sqrt{k_i^2+\mu^2}$. Hence $U\ge(1+l_1l_2)(1-s^2)/[90(22/7)^2]$ from the saved $16/15$ neutral ratio. This bound drops the positive scalar term. The round equal-weight check including it gives $8.002258267$. The bound applies to these angular projections. Even the direct spin contribution alone has a positive sign. A different projection needs its own variation.

## Why moving geometry leaves the sixth power

Keep the [material response](material_reaction.md) with $f=b\rho+O(\rho^3)$ smooth and odd at its endpoint, $b>0$. Then $\tau\propto B\sin^2 f\cos^2 f=t\rho^2+O(\rho^4)$ is normalized, $F=\int_0^x\tau$ and $\Lambda=1-F^2$. Hold $g$ fixed as a function of $F$ in $P=\tau g(F)$. The saved $g=15\Lambda^2/8$ gives $P=P_8\rho^8[1+O(\rho^2)]$ with $P_8=5t^3/6$. Allow a dressed normal derivative $\chi V$ in addition to $\Psi$. For a regular weighted version of the [squared form](recovery_pressure.md) write
$$
 G=\sqrt P,\qquad V=-(\kappa G')'/G+V_0,\qquad
 \kappa=\kappa_0+O(\rho^2),\quad \kappa_0>0 .
$$
Primes denote $x$ derivatives. Take smooth even $\kappa$, bounded smooth $V_0$ and no explicit dependence of these coefficients on $f$. This includes the saved unit coefficient. It covers a smooth change to proper radial distance in a quadratic gradient cost since the induced half-density and lapse factors are even. No specific nonround normal operator is selected.

The normalized variation $\delta P=(g\delta F)'$ gives $q=g(\Psi+\chi V)'$ in $\delta H=-\int q\delta F$. Here $V=-12\kappa_0/\rho^2+O(1)$, so the normal term in $q$ has order three and lacks a fourth power. Smooth lapse gradients make no extra inverse first power in $V$. The angular term supplies $q_4=P_8 C/t$.

The localized [join and rotation](parent_material.md) have orbit volume $\rho^3$ times an even factor, with one carrier $\Lambda$. Retain regular coefficients of the join action, smooth noncollapsing fiber geometry and simple smooth collapse of the other orbit. In the strain, the radial derivative of $f$ and the ratios of vanishing angular amplitudes to radii are even. The normal velocity squared is $O(\rho^2)$. Consequently varying the carrier gives order three in $q$ with no fourth power. The direct spatial equation differentiates $\rho^3\Lambda$ times a regular even coefficient, or multiplies it by an angular derivative starting with $1/\rho$ with relative corrections of order two. Neither has a sixth power. A smooth radial shift is $O(\rho)$. Both $\dot f$ and the shift times $f'$ vanish to first order, so the momentum and its time derivative start at order seven. The derivative of shift times momentum also starts at order seven. This counting allows time-dependent coefficients at a fixed regular tip.

After granting cancellation of the full moment $M=\int Fq$ and of the fifth-order force, the [adjoint](cycle_material.md) $-4\cot(2f)\tau\int_x^{\pi/2}q$ therefore leaves
$$
 h_6=-\frac{2t}{5b}q_4=-\frac{2P_8 C}{5b}.
$$
At the round identity $b=1/2$, $t=4/\pi$ and $C=\Pi/\zeta$. This recovers the saved coefficient. A local energy gradient of the opposite sign and magnitude would be required at both reflected ends. It cannot come from an acceleration that preserves the endpoints under the stated kinetics.

## Check the other material weight

For the reflected [carried profile](carried_wall.md) and the oriented comparison, test $P\propto B w(f)\Lambda^2$ with respectively $w=\sin^2 f$ and $w=\sin^2 f\cos^2 f$. The former generally differs from a fixed function per label. In both cases $w_f/w=2/(b\rho)+O(\rho)$ and $P=P_8\rho^8[1+O(\rho^2)]$. Write $D$ for $\Psi+\chi V$ minus its probability mean. The direct gradient $P D w_f/w$ contributes $+2P_8 C/b$ at order six. Varying $\Lambda$ gives $q=4FPD/\Lambda$, whose adjoint contributes $-12P_8 C/(5b)$ there. The sum agrees with the preceding obstruction even though the probabilities can differ. This comparison keeps the same regular quadratic normal derivative and grants all lower cancellations separately. It does not identify the historical median domains.

## Work backward to a possible change in the contact

Keep the **tied label** variation and the stated quadratic normal derivative, but ask which local profile could remove this one obstruction. If $G=\sqrt{P_8}\rho^4(1+\alpha\rho+O(\rho^2))$ with differentiable expansions then
$$
 V=-12\kappa_0/\rho^2-8\kappa_0\alpha/\rho+O(1),\qquad
 g=(P_8/t)\rho^6[1+2\alpha\rho+O(\rho^2)].
$$
Together these give $q_4=(P_8/t)(C-56\kappa_0\chi\alpha)$. The normal derivative alone supplies the factor eight. Multiplication by the changed $g$ supplies another forty-eight. Thus **$56\kappa_0\chi\alpha=C$** is necessary in this test. If $\chi=0$ the change cannot help. Any smooth multiplier of the saved $g$ regular and positive at $F=1$ leaves $\alpha=0$ because $1-F\sim t\rho^3/3$. A nonzero slope would require a relative correction proportional to $(1-F)^{1/3}$ in that multiplier. For a single transported function this would also require $\alpha/t^{1/3}$ to stay constant.

This is a target for a derived response, with no evidence yet that the parent produces it. Such a change would alter the global moment and work and would need a fresh domain check. It does not apply to an independent variation of the normal state, to a different leading pole order, or to extra forces from an explicitly material-dependent operator.
