# How much imbalance can the link tolerate?

[Induction](BHSM_INDUCTION.md) · [Launch](parent_antipode.md) · [Calculation](../src/bhsm/systems/induction_winding.py) · [Checks](../tests/test_systems_induction_winding.py)

**A small change of level weights can erase the winding even as energy decreases.** The electric field does exert a weak initial restoring influence on this particular weight disturbance relative to an evolving comparison. That influence alone does not prove that the link returns. This variation keeps the relative phase at launch fixed.

## Change the same preparation on both sides

Let $s=2p-1$, where $p$ is the weight of the $-3/2$ spatial level in each occupied leg and $1-p$ is that of the $-5/2$ level. Use the [positive free preparation](parent_excited.md) with the two spin partners and the antipodally reversed deficits. Both sides use the same weights. This varies the occupied subspace itself. The earlier uniqueness of the hole projector at fixed occupied subspace does not prohibit it.

Write $\mu=mR_0$, $k_1=3/2,k_2=5/2$, $E_j=\sqrt{k_j^2+\mu^2}$, $S=E_1+E_2$, $\omega=E_2-E_1$, $z_j=\mu/E_j$, $Z=z_1+z_2$, $\Delta=z_1-z_2>0$. In the negative Killing frame let $T=i\sigma_3W$, $t=\operatorname{tr}(T)/2$. The two rest blocks at launch are
$$
 A=\sqrt p\,a_1 I+\sqrt{1-p}\,a_2 T,\qquad
 B=\sqrt p\,b_1 I+\sqrt{1-p}\,b_2 T ,
$$
where $\alpha_j=(a_j,b_j)^T$ have real entries $a_j=\sqrt{(1+z_j)/2}$ and $b_j=-\sqrt{(1-z_j)/2}$. Orthonormality is preserved by orthogonal spatial modes and orthogonal rest reversals in each mode. No additional occupation is introduced.

The squared coefficient differences in $A$ and $B$ are
$$
 g_A=\frac{s(2+Z)+\Delta}4,\qquad
 g_B=\frac{s(2-Z)-\Delta}4 .
$$
If the two magnitudes are unequal, their difference in absolute value is the smallest singular value over space. It is attained at $T=-I$ at launch. Shrinking the smaller coefficient to zero preserves invertibility. Thus the [relative polar degree](parent_location.md) is $-1$ precisely for
$$
 \boxed{\quad -\frac{\Delta}{2+Z}<s<\frac{\Delta}{2-Z}.\quad}
$$
It is zero beyond the interval and undefined at either endpoint. Only one block closes there. With the saved mass the two ends are about $-5.9444070\,10^{-5}$ and $5.9472352\,10^{-5}$. The corresponding change of $p$ is half as large.

## Follow charge, energy and pressure to the edge

Use $b=\alpha_1^\dagger\alpha_2$, $\lambda=1/(32\pi^2)$ and $C=2\lambda b^2/3$. Spin reversal still cancels spatial momentum at every point. Antipodal reversal cancels the energy dipole. All six integrated rotation charges and the signed total charge remain zero. The signed density times volume is $4b\sqrt{1-s^2}\,t$. Its first moment is $b\sqrt{1-s^2}$ and the Gauss potential is $v t$, $v=4\lambda b\sqrt{1-s^2}/3$. In particular, **$s=-\Delta/2$ and $s=+\Delta/2$ give identical electric data**. Their degrees are respectively zero and $-1$. Their total energies differ.

With zero free transverse data and one common Gauss energy, the integrated quantities satisfy
$$
 \begin{aligned}
 RE(s)&=2S-2s\omega+C(1-s^2),\\
 R\Pi(s)&=RE(s)-2\mu[(1+s)z_1+(1-s)z_2] .
 \end{aligned}
$$
Both terms in the free trace come from differentiating the fixed canonical state with respect to radius. The electric field contributes its full energy to the trace. The slope of $RE$ at zero is $-2\omega$, and the curvature is $-2C$. The downhill path through the positive edge releases about $0.000118945$ in these units. At $s=\mu/4$ the state is unlinked with $R\Pi\simeq8.00189$. This is a comparison of available initial data. Closed motion would have to account for the released energy.

## A separate path at exactly the same integrated energy

Now allow a free transverse electric datum on $0\le s\le\mu/4$. In the same conformal units keep zero magnetic field and choose
$$
 {\cal E}_T=a\,t K_\phi,\qquad
 a^2=24\lambda[2s\omega+Cs^2],
$$
where $K_\phi$ generates rotation in the $w_1,w_2$ plane and $t=-w_3$. This field is divergence free because $K_\phi$ is Killing and $K_\phi(t)=0$. It is orthogonal to the Gauss field at every point and odd under antipodal pullback. Its conformal energy is $a^2/(24\lambda)$ since $\langle t^2(w_1^2+w_2^2)\rangle=1/12$. This fills exactly the energy difference along the path. A smooth path parameter can be used by setting $s=u^2$ and taking the signed square root proportional to $u$.

There is still no field momentum or energy dipole. The trace relative to the original launch changes by $-2s\mu(z_1-z_2)$, only about $-1.18\,10^{-11}$ at $s=\mu/4$. The even higher gravitational moments change. In the first-order conformal constraint the extra terms are degree zero, two or four, all outside its degree-one kernel. This construction does not prescribe identical gravitational data. It also does not represent an actual time history. No free transverse field is used in the acceleration calculation below.

## Does the evolving electric field push the disturbance back?

Test the original zero-transverse launches, each with its own Gauss field. Project the evolving occupied state in Coulomb gauge onto the two specified spatial doublets, including both rest components. Denote the probabilities averaged over the occupied spins by $P_1,P_2$. Define $s_{\rm obs}=(P_1-P_2)/(P_1+P_2)$. This readout uses the spatial chart of the comparison. A residual common spatially constant gauge phase cancels. The rest-block winding is a different observable.

At zero conformal time $P_1=p,P_2=1-p$ and both first derivatives vanish. In the indicated spatial basis, multiplication by $t$ has off-diagonal entry $1/4$ and zero diagonal. Multiplication by $t^2$ gives $I/4$, including propagation through modes outside this span. These identities follow from $\langle tT\rangle=I/4$ and vanishing odd moments. The projected square of multiplication differs from the square of the projected operator.

The instantaneous Hamiltonian is $H=H_0+vt$, with the free Hamiltonian $H_0$. The transverse potential and its velocity vanish initially. The time derivative of the Gauss field vanishes by continuity and zero net spatial current at the launch. The uniform mass derivative also vanishes at the turning slice. Differentiating the two projected norms with the full $H^2$ therefore gives
$$
 \begin{aligned}
 P_1''&=-v\sqrt{p(1-p)}\,b\omega/2+2v^2[(1-p)/16-p/4],\\
 P_2''&=+v\sqrt{p(1-p)}\,b\omega/2+2v^2[p/16-(1-p)/4].
 \end{aligned}
$$
The probability outside these two doublets begins with curvature $3v^2/8$. Including this loss in the ratio gives
$$
 s_{\rm obs}''(0;s)=-C\omega(1-s^2)-v^2 s/4.
$$
At $s=0$ the comparison itself accelerates toward the higher level at about $-0.00211086$. Subtract that motion. The derivative with respect to the initial disturbance is $-v(0)^2/4\simeq-4.45572\,10^{-6}$, a restoring **initial differential acceleration**. This holds with a static radius as well. It cannot by itself be assigned to changing parent geometry. The accumulated displacement, relative phase, higher spatial modes and winding still require evolution. Neither a period nor recovery from rank loss follows from this sign.

## A short interval with a genuine gap

On the [prescribed round motion](parent_excited.md) through conformal time $1/2000$, the free Bloch component $z_j$ changes by at most $2\mu\tau/128$ by comparing with its initial free eigenstate. Thus $0.266\mu<\Delta(\tau)<0.267\mu$ and $|Z(\tau)|<2\mu$. The sums of coefficient magnitudes are below $1.001$ by Cauchy–Schwarz. Dividing the squared gaps by that ceiling bounds the free singular values from below. The [previous full spatial error](parent_antipode.md#how-long-is-the-link-controlled-with-this-larger-field) still applies because interference falls by $\sqrt{1-s^2}$ and the constant diagonal terms cancel in the signed source. Allow a two-column error of $\sqrt2\,0.000014$.

For the separate equal-energy family, $a<0.0043$. The velocity components of a rotation in an invariant frame are of polynomial degree at most two, by pairing two linear embedding rotation fields. Hence $a t K_\phi$ has band norm at most $(21/20)^3\sqrt{30/12}\,a<2a$. Its free potential costs at most $2a\tau$ by the sine propagator. This fits within the original forcing ceiling since $10\lambda/3+2a\tau<10/900$. The comparison therefore holds with this datum too.

For $|s|\le\mu/30$ the linked margin exceeds $0.004\mu$ throughout the short interval. At $s=\mu/4$ the unlinked margin exceeds $0.012\mu$. The equal-energy comparison uses only nonnegative $s$. These margins are for two different preparations. They give no bound on how the parent could select or restore either one.
