# Can the material and geometry relax together at a tip?

[Relaxation study](BHSM_RELAXATION.md) · [Previous force](differential_material.md) · [Angular electric pressure](localization_tip.md) · [Calculation](../src/bhsm/systems/relaxation_tip.py) · [Independent checks](../tests/test_systems_relaxation_tip.py)

**There is a conditional local balance.** The closing angular surface must contract slightly and the local clock rate must rise outward from the tip. The change in curvature supplies the leading missing pressure. A small change of the material on this adjusted geometry costs positive energy at leading order. Curvature itself diverges at the tip, with finite integrated action. This calculation has yet to give a smooth solution or a time evolution into the proposed state.

## What is being changed

The [earlier geometric test](axial_tensor.md) held the strain factor in the gravitational and gauge coefficients fixed. Restore the dependence in [the archived weight](BHSM_AETHER_EINSTEIN_CARTAN_JOINT_PUSHFORWARD_V15_75.md),

$$
 W=\Lambda(1+X_\eta^3),\quad
 \Lambda=1-F^2,\quad
 F=1-\frac{\int_0^\rho B\sin^2(2f)\,d\rho}{\int_0^{\pi/2} B\sin^2(2f)\,d\rho}.
$$

Here $\rho$ increases from a cap tip to the middle. $B$ is the radial length per coordinate interval in cap units. The [normalized response](../theory/ae3_reciprocal_join_localization_enclosure.md) acts through $\Lambda$. The probability remains $P=(15/8)\Lambda^2|F'|$, independently of the change to $W$. In particular the gauge and metric equations change together. Previous angular histories and their numerical field coefficients cannot be imported into this comparison.

Use the static, isotropic leading metric $-N^2dt^2+B^2d\rho^2+S^2d\Omega_3^2$. Choose proper depth $B=1$ after variation. Impose $S/\rho\to1$, $N\to1$ and differentiated power expansions with curvature $o(\rho^{-2})$. This condition concerns the shrinking orbit in spacetime. It imposes no round shape on the pure-energy seed. The radial and angular strains of [the join](BHSM_AETHER_DEGREE_ONE_JOIN_STATE_MAP_V15_23.md) near the shrinking factor give the dimensionless invariant

$$
 X=f'^2/B^2+3\sin^2 f/S^2+x_c+O(f^2)+o(1).
$$

Use a fixed regular remaining fiber, whose constant term is $x_c=3/4$ in the twice-radius lift. Its variation is subleading. Use the [localized quartic term](cycle_material.md) and the Levi–Civita version of the weighted gravity comparison. Up to an overall positive normalization, the static functional determining the leading equations is

$$
 H=\int N B S^3\Lambda X^3(eX-\mathcal R_5)\,d\rho .
$$

Here $\mathcal R_5$ is the full static spacetime scalar including lapse derivatives. The positive constant $e$ stands for the ratio of the quartic to gravity coefficients after converting $X_\eta$ and curvature to cap units. We retain no numerical scale from a different action. The common power $X^3$ is the leading part of the archived factor when $X$ diverges. The displayed functional omits the constant in $1+X_\eta^3$, regular wave stresses, inverse inertia, and all terms smaller in the local equations. Other terms of the same order would change the result. A check below concerns the independent spin-free connection instead.

## Local lapse selects the material exponent

For $f\sim b\rho^u$, $b>0$, $1/2<u<1$, one gets $X\sim b^2(u^2+3)\rho^{2u-2}$, $\Lambda\propto\rho^{2u+1}$ and $W\propto\rho^\nu$ with $\nu=8u-5$. At fixed spatial data the lapse equation contains

$$
 \mathcal R_4-2\Delta W/W=eX+\text{lower terms}.
$$

This follows from $\mathcal R_5=\mathcal R_4-2\Delta N/N$ and integration by parts. The term $-2\nu(\nu+2)/\rho^2$ must vanish since all other terms are less singular. The only admissible root here is **$u=5/8$**. Merely multiplying the old profile by the restored factor would give $\nu=-0.255437$, which fails this check.

Let $m=2u=5/4$, $a=m+1=9/4$, $L=u^2+3$, $E=e b^2 L>0$. The first adjustments required by the material energy occur on the scale $v=E\rho^m$. Consider the branch with no earlier metric corrections and write

$$
 S/\rho=1+s v+o(v),\quad N=1+n v+o(v),\quad
 W/W_0=1+w v+o(v),\quad \mathcal R_5\sim zE\rho^{m-2}.
$$

The constants $b,E,W_0$ are unspecified. For the material equation let $H_F$ be the functional derivative through $F$ at fixed $X$ and geometry. As in the [earlier pressure calculation](differential_material.md), **grant cancellation of the whole integrated label moment** $\int F H_F\,d\rho=0$, including all other loads. This is a necessary global condition. Its value needs recomputing on a completed profile. If it fails, the leading nonlocal force reappears and the following balance fails.

## Simultaneous local variations

Set $D=(4-3z)/L$, $J=a(1-z)/(8u-4)$. The terms $4$ and $3z$ come from varying $X^4$ and $X^3\mathcal R_5$ through $X$. Near the tip $H_F$ is proportional to $-2(1-z)\rho^{8u-5}$. With the global moment removed, the normalized label variation contributes $|F'|\int_0^\rho H_F$ against $\delta\log(B\sin^2(2f))$. This gives $-J$ for the scaled angle variation and $-J/2$ in the radial equation. Treating $W$ as a prescribed function of depth would miss these forces.

Vary the metric at fixed material first through the curvature term, giving $G_{\mu\nu}+(g_{\mu\nu}\Box-\nabla_\mu\nabla_\nu)W/W$ with the derivatives acting on $W$. Add its variation through $X$ and the label, and the material energy. Divide by the common $E\rho^{m-2}$ in the metric rows. With $R=-6(m+1)(m+2)s$ the leading equations are

| Equation | Required equality |
|---|---|
| Scalar curvature | $z=R-2m(m+2)n$ |
| Lapse | $R-2m(m+2)w=1$ |
| Radial | $6(m+1)s+3m(n+w)+1/2-u^2D-J/2=0$ |
| Angular | $2(m+1)^2s+m(m+1)(n+w)+1/2-D=0$ |
| Material | $[3-u(9u-3)]D-J=0$ |

Solving the first four gives

$$
 s=-1214/35451,\quad n=2146/19695,\quad w=406/6565,\quad z=187/303 .
$$

The last row then gives $87/101-87/101=0$. It is a consistency check because radial relabeling links these variations. Tests independently vary the unintegrated static scalar curvature against compact lapse, radial and angular probes. The required curvature behaves as $\rho^{-3/4}$. The action density behaves as $\rho^{9/4}$, integrable at zero. A demand for bounded curvature would exclude the branch.

The weight can actually be generated by the material at these orders. Use $p=2-m=3/4$ and $f=b\rho^u(1+d\rho^p+g\rho^m)$, with the regular fiber correction of relative order greater than $m$ in $X$. For $j=p,m$ the response of $W/W_0$ to each angle coefficient is $K_j=2a/(a+j)+6[u(u+j)+3]/L$. Set

$$
 d=-\frac{3x_c}{Lb^2 K_p},\qquad
 g=\frac{wE+4b^2a/[3(a+m)]+3(b^2+6sE)/L}{K_m}.
$$

This removes the earlier $\rho^p$ coefficient and supplies $wE$ at $\rho^m$. The tests reconstruct $F,\Lambda,X,W$ directly and recover the two powers. Higher orders, including the regular fiber motion, still need a coupled solution.

## Local cost of disturbing the material after the geometry adjusts

Hold this adjusted metric fixed. Perturb $f$ by the factor $1+\epsilon q(t)$ where $t=\log(\rho/\delta)$, $q$ has smooth compact support and $\delta$ shrinks to zero. Keep the same angle normalization. Write $\xi=2(q+uq'/L)$ and $\zeta=q^2+2uqq'/L+q'^2/L$ for the first two relative coefficients of $X$. The first relative perturbation of the local part of $\Lambda$ is
$\ell(t)=2a\int_{-\infty}^t e^{-a(t-y)}q(y)\,dy$.
The second label term against the unperturbed source uses the same normalized primitive as above. Its outer moment cancels by hypothesis. Corrections quadratic in the overall normalization are $O(\delta^{2a})$, smaller than $\delta^{m+2}$.

Removing the common positive factor multiplying $\delta^{m+2}$, the coefficient of $\epsilon^2$ is

$$
 \int e^{(m+2)t}
 \left[(4-3z)(\zeta+\ell\xi)+(6-3z)\xi^2-Jq^2\right]dt .
$$

Use $Q=e^{(m+2)t/2}q$. The transformed derivative on $Q$ has multiplier $ik-(m+2)/2$. The transformed convolution has multiplier $2a/(u+ik)$. Taking the real cross term gives the cost per squared Fourier amplitude of $Q$,

$$
 \frac{29728305+5695296 k^2}{4755989}
 +\frac{63720}{101(64k^2+25)} .
$$

Its minimum is about **12.65449**. Expanding the leading energy directly for $q=(1-t^2)_+^4$ gives a vanishing linear term and a quadratic cost of 19.58682 per $\int Q^2$. An independent Fourier quadrature agrees. This is a restoring energy cost for this material sector at fixed geometry. It does not establish positivity under simultaneous metric variation, a decay rate or a trajectory approaching this state.

## Spin, charge and the choice of connection

The regular transverse [wave equation](renewal_profile.md) now has $k(k+\nu)=4$, hence wave amplitude $\rho^2$. In the rotating branch with nonzero leading circular motion, wave angular momentum per depth scales as $W S\rho^4\sim\rho^5$. Charged probability scales as $\rho^{3m+2}=\rho^{23/4}$. The two cannot cancel point by point. For a globally balanced generator, the [shift constraint](axial_tensor.md) has integrated source $O(\rho^6)$ and coefficient $W S^5=O(\rho^5)$ with positive leading constant. The shift derivative is $O(\rho)$ and its energy per depth $O(\rho^7)$. This permits a local angular mismatch without a singular shift. It does not set the spin.

The bare probability amplitude $\sqrt{P}/\Lambda$ scales as $\rho^{5/8}$ and passes the earlier first-derivative integrability test. The regular electric dipole potential now starts at $\rho$ and gives bounded electric field. For a fixed smooth angular contrast its Maxwell energy density per depth is $O(\rho^3)$, subleading here. No charge unit is selected or trapped by this local argument.

Finally, the spin-free first-order connection in the [previous comparison](axial_tensor.md) would add $(4/3)|\nabla W|^2/W$ to the curvature action. Its direct metric stress is lower order here, but variation through $W$ replaces the curvature in the material terms by $\mathcal R_5-(8/3)\Box W/W$ at leading order. Thus the first row for the **effective** $z$ acquires $-(8/3)m(m+2)w$ on the right. The matrix rank is then three and the augmented rank four. This same leading ansatz fails that test. Spin torsion and other source terms require their own joint variation. The pressure solution above is confined to the stated Levi–Civita comparison.
