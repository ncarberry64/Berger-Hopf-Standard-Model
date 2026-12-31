# What work can a moving material width take up?

[Overview](BHSM_PARENT_RETURN.md) · [Rotating state](mixed_induction.md) · [Calculation](../src/bhsm/systems/return_material.py) · [Independent checks](../tests/test_systems_return_material.py)

**The charged disturbance immediately excites the width in either direction.** Over six turns the material both accepts and returns work. In two projected comparisons the largest sampled energy in the width oscillation is less than 0.065% of the injected excess. Even the sign of the small change in the final amplitude error depends on the depth profile. Testing the force at individual depths then exposes what a stationary width conceals.

## The clock and the actual moving material

Use the [round reset](BHSM_AETHER_COMPLETE_CHILD_LOCALIZED_FIBER_V15_34.md) in $\kappa_1=1$ units with full join radius $R_F=(343/5)^{1/6}$. On the [round lift](parent_enclosure.md) the angular median radius and radial depth scale are both $R_F/2$. With $x=\pi/2-2\chi$, $c=\cos x$, $s=\sin x$, fold both caps onto $0\le x\le\pi/2$. Use a **fixed** clock $t=L\tau$ with
$$
 \zeta_0=\frac{512(43264-3675\pi^2)}{11025\pi^5},\qquad L=\frac{R_F}{2\zeta_0}.
$$
Energies below are multiplied by $L$. The physical mass is held constant with $mL$ set to the earlier dimensionless control. This is a conditional comparison using two existing reductions. Neither a physical conversion from the reset to the present electron nor a solution for the lapse is assumed.

Follow the [moving material](cycle_material.md) with log width $w$, $d=e^{-w}$, $\tan y=d\tan x$. Push the label and its tied probability together,
$$
 F=\frac{2y+\sin 2y}{\pi},\quad \Lambda=1-F^2,\quad
 P=\frac{15}8\Lambda^2 F_x,\quad
 \sin(2f)=\frac{c}{c^2+d^2s^2},\quad w<\tfrac12\log 2 .
$$
Use the principal branch for $f$ on the folded interval. The label force belongs to the same degree of freedom as the join. This differs from [pushing the probability on held material](cycle_width.md).

Take the static and quadratic velocity terms of the [Lorentzian join](BHSM_AETHER_LORENTZIAN_CHILD_GALERKIN_V15_44.md) on this curve. Put $V_0=\pi^4R_F^7/2$, $dV=V_0 c^3\Lambda\,dx$ and
$$
 X=\frac{4 f_x^2+3\cos^2 f/\cos^2\chi+3\sin^2 f/\sin^2\chi}{R_F^2},\quad
 U=X/2+X^4/8,\quad K=1+X^3,\quad I=\int K\,dV.
$$
The join potential and kinetic mass are
$$
 V(w)=L\left(\int U\,dV+\frac1{8I}\right),\qquad
 m_w(w)=\frac1L\int\left(K-\frac{3X^2}{4I^2}\right) f_w^2\,dV .
$$
At identity the checks recover $m_w=1769.008298$ and $V_w=-1222.140090$ from the earlier closed forms. The untreated join is already being driven. Its identity slope cannot be counted as work supplied by a small change in the charged state.

## Project one field and vary it once

Retain a common angular gauge potential $b(x)a(\tau)$ in the positive Killing frame. Test the [depth-constant projection](closure_motion.md) $b=1$ and the smooth trial $b=c^2$. The latter makes the angular one-form regular at a shrinking sphere, with a radial magnetic field from its derivative. The two profiles are separate restrictions of the same [bulk energy](retarded_caps.md). Neither solves the pointwise radial field equation. The normal matter reading $P$ is retained in both, omitting an independent depth spinor and its normal energy. This comparison tests the angular coupling and material response only.

The fixed-clock coefficients are
$$
 u=\frac1{\zeta_0}\int\frac{P}{c}\,dx,\qquad
 g=\frac1{\zeta_0}\int\frac{Pb}{c}\,dx,\qquad
 e=\frac1{E_0}\int\Lambda c b^2\,dx,\qquad
 B=\frac1{\zeta_0^2 E_0}\int\Lambda\left(\frac{b^2}{c}+\frac{c b_x^2}{4}\right)dx .
$$
Here $E_0=256/(45\pi^2)$ is the identity electric integral for $b=1$. Keep this normalization unchanged in the second trial. At identity with $b=1$ the ratio $B/e=1.16986207$ already shifts the free frequency. These fixed-clock expressions include the change of angular ruler explicitly in $u,g$. Multiplying by a second ruler correction from the instantaneous conformal clock would count this change twice.

With the [same Pauli matrices](mixed_induction.md), $K_0=3/2$, $\mu=mL$, $N=32\pi^2$, $p=e a'$ and $\langle O\rangle=\mathrm{Tr}(\Delta O)$, use
$$
 H=\mu M+uK_0 T+g a\cdot Q,\quad
 T_e=N|p|^2/(2e),\quad U_B=2NB|a|^2,\quad
 {\cal H}=\tfrac12 m_w w'^2+V+\langle H\rangle+T_e+U_B.
$$
The canonical equations give
$$
 i\Delta'=[H,\Delta],\qquad p'=-4B a-g\langle Q\rangle/N,\qquad
 m_w w''+\tfrac12(\partial_w m_w)w'^2+V_w={\cal F},
$$
$$
 {\cal F}= -u_w K_0\langle T\rangle-g_w a\cdot\langle Q\rangle
             +(\partial_w\log e)T_e-(\partial_w\log B)U_B .
$$
Thus the rotating subsystem loses exactly ${\cal F}w'$ per unit time. The angular pressure along the rotation axis minus the transverse mean integrates to
$$
 -g\,a\cdot\langle Q\rangle/2+T_e+U_B-2U_{\rm radial}.
$$
Here $U_{\rm radial}$ is the part of $U_B$ from $c b_x^2/4$. Its angular stress has the opposite anisotropy from the purely angular magnetic part. This is the integrated load of the retained matter and field. An isotropic material deformation can exchange work without cancelling that directional difference.

## Solve for the reference before disturbing it

Use the top projector minus the bottom projector of $H(r,0,0)-\Omega S_3/2$. With $D=(uK_0)^2+\mu^2$, $F_*=\sqrt{(uK_0 gr)^2+\Omega^2D/4}$ and $J_*=\sqrt{D+(gr)^2+\Omega^2/4+2F_*}$ the field equation, zero total momentum and stationary width require
$$
 \Omega^2=\frac{4B+2g^2[1+(uK_0)^2/F_*]/(N J_*)}{e},\qquad
 r^2=\frac{1+D/F_*}{2Ne J_*},\qquad V_w={\cal F}.
$$
The reference has $a=r e_1$ and $p=e\Omega r e_2$ at launch. Recompute all three quantities in each projection. In particular the earlier rotation at 2.001580 cannot be imposed on this material.

| Projected quantity | $b=1$ | $b=c^2$ |
|---|---:|---:|
| Total width gradient at identity | −1221.55685 | −1221.67775 |
| Stationary log width $w_*$ | 0.05131331 | 0.05131853 |
| Bare material gradient at $w_*$ | −0.621666 | −0.490866 |
| Kinetic mass at $w_*$ | 1998.8758 | 1998.9038 |
| Bare width scale $\sqrt{V_{ww}/m_w}$ | 3.538546 | 3.538544 |
| Twice the rotation frequency | 4.356647 | 4.278784 |
| Axial pressure excess | 2.17438 | 1.89698 |

The bare width scale is a curvature diagnostic. Coupled oscillation frequencies would also include changes of the charged state and field.

## Work during a reciprocal disturbance

Set $a\to k a$ and $p\to p/k$ with $k=1\pm0.01$, initially leaving the occupation and width unchanged. The total momentum stays zero. At launch, $\delta{\cal F}={\cal F}_{\rm disturbed}-{\cal F}_*$ includes both terms of the field stress and the current perturbation. The actual signed gain of the join is $W=\int {\cal F}w'\,d\tau$. Separately define the excitation energy about the initially balanced width,
$$
 E_w=\tfrac12 m_w w'^2+V(w)-V(w_*)-V_w(w_*)(w-w_*).
$$
Then $E_w'=({\cal F}-{\cal F}_*)w'$ and $E_w''(0)=(\delta{\cal F})^2/m_w>0$. This gives positive initial uptake for either sign even when the work against the existing load has the other sign. Adding $E_w$ and $W$ would double count the change.

| Depth and launch | Extra width force | Peak sampled $E_w$ as % of injected excess | Final $W$ | Final amplitude error | Width held |
|---|---:|---:|---:|---:|---:|
| Constant +1% | −0.027064 | 0.06354% | −1.2260 × 10⁻⁶ | +0.998888% | +0.998979% |
| Constant −1% | +0.027227 | 0.06365% | +1.4587 × 10⁻⁶ | −0.998862% | −0.998948% |
| Smooth +1% | −0.015511 | 0.02608% | −6.922 × 10⁻⁸ | +0.998726% | +0.998688% |
| Smooth −1% | +0.015610 | 0.02612% | +7.793 × 10⁻⁸ | −0.998687% | −0.998648% |

Follow six rotations with live state and field in both controls. The replay holds only the width fixed. The current magnitude stays above 0.068 and the two field amplitudes above 98% of their respective reference values at all 769 samples. On each open angular slice each nonzero tangential field retains the chosen curl sign by construction. The smooth potential vanishes at the collapsed orbit. This test cannot establish nonvanishing on an arbitrary perturbed geometry.

The computation uses 64-point Gauss quadrature, complex differentiation of the width integrals and a local cubic expansion in $w-w_*$. The largest sampled displacement is below $4.3\times10^{-6}$ and the largest sampled speed below $1.7\times10^{-5}$. DOP853 integrates the quadratic-velocity model with relative tolerance $2\times10^{-10}$. Independent checks refine to 96 nodes, halve the differentiation interval and tighten the evolution tolerance by ten. Momentum and exchange residuals are below $10^{-9}$ at the sampled points. These are numerical checks. There is no fitted damping or empirical comparison.

## Why the projected balance fails locally

Keep $w=w_*$ and perturb the material at an arbitrary depth. Let $H_F$ denote the energy derivative per depth through the normalized label $F$, omitting direct derivatives through $X$. The [normalized adjoint](material_reaction.md) gives
$$
 h_f=4\cot(2f)F_x\left[\int_x^{\pi/2} (1-F)H_F\,dz-\int_0^x F H_F\,dz\right].
$$
This grouping matters when the two separate unweighted integrals diverge. With $C_T=K_0\langle T\rangle$, $C_J=a\cdot\langle Q\rangle$, $A_e=-T_e/e$ and $A_B=U_B/B$,
$$
 H_F=-2F\left[L V_0c^3\left(U-\frac{K}{8I^2}\right)
 +\frac{A_e c b^2}{E_0}
 +\frac{A_B}{\zeta_0^2 E_0}\left(\frac{b^2}{c}+\frac{c b_x^2}{4}\right)\right]
 -\frac{15\Lambda^2}{8\zeta_0}\left[C_T(1/c)_x+C_J(b/c)_x\right].
$$
For $\rho=\pi/2-x$, $f\sim\rho/(2d^2)$ and $F_x\sim4\rho^2/(\pi d^3)$, so the prefactor is asymptotic to $16\rho/(\pi d)$.

* With $b=1$ the magnetic contribution to $H_F$ is asymptotic to $-2A_B/(\zeta_0^2 E_0\rho)$. Thus $h_f$ has leading term $32 A_B\rho\log(1/\rho)/(\pi d\zeta_0^2 E_0)$. Its coefficient is 14.76676 on the stationary projection. The two disturbances change this coefficient by +0.296812 and −0.293859. Finite projected magnetic energy does not imply a regular field at the shrinking orbit.
* With $b=c^2$ the logarithm disappears. Now $h_f$ has leading coefficient $-16\int F H_F\,dx/(\pi d)$ multiplying $\rho$. The coefficient is about 25358.72 in the whole comparison, mostly pre-existing material load. **Subtracting that baseline** still leaves increments +0.155621 and −0.156243. The tests independently integrate the adjoint difference at finite distance from the pole.

The direct join gradient is $O(\rho^5)$ there, and the inertia per depth is of order $\rho^6$. Neither a bounded material acceleration nor the direct gradient can balance the leading term. The demanded acceleration even has divergent kinetic norm. Thus neither one-coordinate equilibrium solves the smooth depth equation in this model. A change of field and charged depth profiles, material forces or geometry would have to satisfy this local variation along with the integrated work.

The calculation restricts to one angular handed sector, a single material coordinate and a single gauge profile on a fixed metric. It leaves the separate neutral constraints, normal spinor motion, angular localization, metric reaction and the physical parent open. It does not identify the prepared charge-neutral difference as an electron.

## Does a different smooth depth profile remove the incremental force?

**For the same rotating preparation, changing the one common radial profile alone cannot cancel this increment.** This extends the local test to any nonzero real $C^1$ profile $b$ vanishing at least quadratically at the pole, with a single common angular phase and reciprocal squeeze $0<|\epsilon|\le0.01$, $k=1+\epsilon$. Retain the same normalization, tied probability, extremal projector pair, fixed angular metric, one field and $0\le w\le\frac12\log(4/3)$. The baseline need only solve the projected field and occupation equations at that width. Compare at the same resting material data. Additional depth phases, independent normal matter variations and metric or other forces are outside this claim.

Write $X_b=\int c b^2$, $Y_b=\int F^2(b^2/c+c b_x^2/4)$. On the stated interval $3/4\le d^2\le1$, $F\ge s$ because $dF/ds=4dc/[\pi(c^2+d^2s^2)^2]$ decreases from the median to the pole (use $4(1-d^2)c^2\le c^2+d^2s^2$). Thus $F$ is concave in $s$ with endpoints 0 and 1. Integration by parts gives $X_b=-2\int s b b_x$ and $\int b^2/c\le X_b+Y_b$. Cauchy gives $X_b^2\le16Y_b(X_b+Y_b)$, hence $X_b\le(8+4\sqrt5)Y_b$.

Let $D=-\int F H_F\,dx$, so the coefficient of $\rho$ in the label gradient is $16D/(\pi d)$. Since the initial occupation is unchanged,
$$
 \frac{\delta D}{\epsilon}
 =\frac{N\Omega^2 r^2}{E_0}\frac{1-k^{-2}}{\epsilon}\int F^2 c b^2
 +\frac{4Nr^2(2+\epsilon)}{\zeta_0^2 E_0} Y_b+C_J\Gamma,
 \qquad
 \Gamma=\frac{15}{8\zeta_0}\int F\Lambda^2(b/c)_x\,dx .
$$
The first term is positive. The second exceeds $3850 r^2Y_b$. The last term has no fixed sign. Integrate by parts in $\Gamma$ to replace $F\Lambda^2$ by its derivative $F_x\Lambda(1-5F^2)$ with an overall minus sign. Both $|\Lambda(1-5F^2)|$ and $\Lambda^2$ are at most one, and $F_x\le4c^2/(\pi d^3)$. Thus both $|g|$ and $|\Gamma|$ are bounded by $15\sqrt{X_b}/(2\pi\zeta_0d^3)$ since $\int c\,dx=1$.

From the rotating gap, $C_J=2g r^2[1+(uK_0)^2/F_*]/J_*$. The square bracket divided by $J_*$ is at most $2/\Omega$ since $F_*\ge\Omega uK_0/2$ and $J_*\ge uK_0+\Omega/2$. The projected Maxwell equation gives $\Omega^2\ge4B/e\ge4/\zeta_0^2$. Consequently
$$
 |C_J\Gamma|\le 2\zeta_0 r^2
 \left(\frac{15}{2\pi\zeta_0}\right)^2
 (4/3)^3(8+4\sqrt5)Y_b<435r^2Y_b .
$$
Therefore $\delta D/\epsilon>3415 r^2Y_b>0$. Even a pre-existing balancing force which stays unchanged at launch cannot remove this new load. This is an instantaneous necessary test on a family of prepared states. It leaves open a different preparation and other simultaneous material responses.
