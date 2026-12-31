# A common launch and a winding test in every direction

[Recovery](BHSM_RECOVERY.md) · [Neutral sources](recovery_scalar.md) · [Metric control](recovery_metric.md) · [Calculation](../src/bhsm/systems/recovery_joint.py) · [Independent checks](../tests/test_systems_recovery_joint.py)

**For a range of geometric couplings, both boundaries of the linked family move outward in every direction initially.** Provided the same smooth local evolution exists across this family, there is then one positive time interval on which every initially linked member retains its degree. For a sufficiently weak geometric response the upper boundary still moves in. These are sufficient regimes of a four-dimensional comparison. They do not assign a physical coupling or give the time needed for recovery.

## Keep the sources together

Use the [two-mode initial data](induction_winding.md) with $s=2p-1$ and the same four half-densities as the geometry changes. Both spins have weight $p$ in the lower level. The two holes are the antipodal charge reversals. The spinors are prepared once, with the saved free amplitudes, before evolving on the corrected geometry. Diagonalizing the new spatial metric first would select different states.

Use the structural local neutral gauge kinetic weights $6,10$, the [uniform scalar momentum](recovery_scalar.md) $P=2\bar x$ per unit normalized round measure and the initial real scalar of unit amplitude. Here $\bar x=p k_1/E_1+(1-p) k_2/E_2$, $\bar z=p\mu/E_1+(1-p)\mu/E_2$, $\mu=mR_0$ and $W=W_H/R_0$. Let $b$ be the positive free rest overlap, $d=b\sqrt{1-s^2}$ and $t=-w_3$. Zero initial spatial potentials, zero magnetic fields and the two longitudinal electric displacements solve the separate Gauss constraints. Their sum along the electric generator gives the earlier photon displacement. The two field energies together are $16/15$ of the photon energy. Counting the latter again would overstate the source.

Choose unit proper lapse and zero shift, zero extrinsic curvature and a conformal spatial metric $R_0^2 u^4 g_{\rm unit}$. Keep the reference homogeneous density and cosmological term fixed at their round constraint value. The four-dimensional Einstein comparison uses $\gamma=\kappa R_0/V_0$, $V_0=2\pi^2R_0^3$. Coordinate densities for the electric and neutral charges are unchanged, so Gauss uses the same displacement. The displacement is parallel to $\nabla t$ with a coefficient depending only on $t$. Its constitutively lowered covector remains a gradient. The scalar rotates initially at $\beta=2\bar x/(Wu^6)$ to carry the same density of neutral momentum.

Write the increment in physical energy density in units of $1/(R_0 V_0)$ as
$$
 e=(K+c(1-t^2))u^{-8}+M u^{-6}+J u^{-12},
$$
$$
 M=4\mu\bar z,\qquad K=4[pE_1+(1-p)E_2]-M,\qquad
 c=\frac43\frac{16}{15}\frac{2d^2}{3(32\pi^2)},\qquad J=\frac{2\bar x^2}{W}.
$$
The normalized volume gives $u^{-6}$ on the fermion density, with a further $u^{-2}$ on the spatial Dirac energy. The half-density connection term is imaginary in the local Hermitian energy. The scalar kinetic density has two inverse volume factors. Squaring the electric displacement in the spatial metric and dividing by the squared volume factor gives $u^{-8}$. Spin reversal cancels momentum of each pair, including the connection terms. The scalar has no spatial gradient and the Poynting vector vanishes. Thus the full momentum constraint holds here.

## Solve the nonlinear scalar constraint

Put $v=u-1$. Subtract the reference scalar-curvature constraint. The three-dimensional conformal identity gives
$$
 (-8\Delta-24)v=6[(1+v)^5-1-5v]
 +2\gamma[(K+c(1-t^2))u^{-3}+M u^{-1}+J u^{-7}].
$$
The Laplacian is on the unit sphere. Work with even zonal functions of $t$. The kernel at harmonic order one is excluded by the actual parity. This branch allows the mean radius to change.

Use normalized Chebyshev characters $C_l(\cos\theta)=\sin((l+1)\theta)/[(l+1)\sin\theta]$ for even $l$. Use the norm $\sum_l 2^l |v_l|$ on character coefficients. Multiplying two characters gives a combination of orders $|l-m|,|l-m|+2,\ldots,l+m$ with weights $(j+1)/[(l+1)(m+1)]$, as follows by summing sines. The weights sum to one. The norm is submultiplicative, including the exponential weights. The inverse has multipliers $1/[8(l(l+2)-3)]$ of absolute value at most $1/24$. The second angular derivative at a pole after inversion costs at most $1/15$, since $C_l''$ there equals $-l(l+2)/3$ in angular coordinates.

For the entire interval $|s|\le0.000061$ the source bracket at $u=1$ has norm below $8.01$ using $\|1-t^2\|=7/4$. For $0\le\gamma\le5\times10^{-6}$ the inverse map on $\|v\|\le\gamma$ has Lipschitz constant below $0.00005$. Indeed the bound is
$$
 \frac{\gamma}{24}\left[120(1+\gamma)^3+
 \frac{14(8.01)}{(1-\gamma)^8}\right].
$$
Subtract the right side at $v=0$. The remainder has norm below $174\gamma^2$. Consequently the image norm is below $0.67\gamma$, establishing existence, uniqueness on that ball, and smooth dependence on the input. This argument retains all harmonics. The displayed numerical checks instead solve by character quadrature and independently by the radial boundary value equation.

At $t=-1$, use angular derivatives and write $a=u^{-2}$, $a_2=\partial_r^2 a$. The first-order value of $v$ is $-\gamma[(K+M+J+3c/4)/12+3c/80]$ there and its second derivative is $\gamma c/10$. Applying the preceding error bounds yields
$$
 1.32\gamma\le a-1\le1.35\gamma,\qquad |a_2|\le0.0008\gamma.
$$
The sign of the mean shift matters. An independent background subtraction that fixes the mean volume would require an additional energy source and a fresh test.

## Find a zero without choosing its direction

Align the spinors with the rotating scalar. At launch the half-density Hamiltonian is
$$
 H=X\left(\tfrac12\{a,D\}+\nu\right)+\mu Z,\qquad
 D=-i\sigma_i e_i-3/2,\qquad \nu=-\beta/2 .
$$
Here $a,\nu$ are functions on the sphere. Both gradients vanish at the pole. The initial field strengths are gradients of functions of $t$ and vanish there. With zero extrinsic curvature, zero initial radial scalar velocity and the stated lapse, the time derivative of the Hamiltonian contributes no real second-order correction to the closing entry at that point. For example the derivative of the chiral frame adds a term proportional to $\nabla\beta$, also zero there. Smooth later scalar acceleration, metric shear and electric evolution have not been set to zero.

At either launch endpoint set $z=+1$ for the upper rest block and $z=-1$ for the lower. Let
$$
 d_i=-\frac{E_i-z\mu}{k_i},\quad
 h_i=aE_i+(1-a)z\mu+\nu d_i,\quad
 \ell_i^2=(\nu-a k_i)^2+\mu^2 .
$$
The $d_i$ are ratios of opposite to closing rest components. The common cancelling magnitude with its sign is $r_0$. The initial derivative in the label $s$ is $r_0/(1-s^2)$. Parametrize the neighborhood of the pole by $T=-\exp(i r\,\boldsymbol\sigma\cdot n)$, $|n|=1$. After dividing by $r_0$, the leading imaginary matrix is
$$
 i[(h_2-h_1)\tau I-r\,\boldsymbol\sigma\cdot n].
$$
Thus a zero leaving the pole requires $r=(h_2-h_1)\tau+O(\tau^2)$ in the positive eigenspace of $\boldsymbol\sigma\cdot n$.

For clarity, the squared spatial half-density operator at the pole equals $a^2D^2$ plus a scalar term from $\Delta a$. The scalar term multiplies the vanishing sum of the two closing amplitudes. The homogeneous part of the remaining real correction is the difference of $(h_i^2-\ell_i^2)/2$ between levels. The first-order differential operator also contains $-iX\sigma\cdot\nabla a/2$. Near the pole $e_i a=a_2 r\eta_i n_i+O(r^2)$ with $\eta=(-1,-1,1)$ from $e_i T=i\eta_i\sigma_i T$. Projecting on the outgoing spinor gives $\sum_i\eta_i n_i^2=2n_3^2-1$. This term changes sign between the equator and the axis.

A necessary condition for a zero in direction $n$ is $s=s_{\rm edge}+q_z(n)\tau^2+O(\tau^3)$, with all coefficients evaluated at the original edge. Define $w=h_2-h_1$, $\omega=E_2-E_1$. Then
$$
 \boxed{q_z=-(1-s^2)\left[z\mu B-\frac{a_2 w}{2}(2n_3^2-1)(d_1-d_2)\right]},
$$
$$
 B=a(a-1)\omega+\nu(1-2a)(d_1-d_2)
       +\nu^2(d_1/k_1-d_2/k_2).
$$
This expression uses $d_i^2-1=2z\mu d_i/k_i$ to avoid subtracting nearly equal squares. Setting $\nu=0$ recovers the [fixed-mass geometry term](recovery_metric.md) with this source. Setting $u=1$ recovers the [aligned neutral result](recovery_scalar.md).

## Why the result covers the entire sphere

Assume a common smooth development of these data near the closed launch interval, with scalar amplitude nonzero. Smooth dependence and compactness exclude early zeros away from small neighborhoods of the two singular launches at the pole. Within a neighborhood, the leading real and imaginary matrices above force $|s-s_{\rm edge}|+r=O(\tau)$ if a singular value vanishes. The real part then gives $s-s_{\rm edge}=O(\tau^2)$, and the positive radial speed fixes $r=w\tau+O(\tau^2)$. The complementary spin entry has magnitude at least a constant times $\tau$ since $w>0.99$. Off-diagonal entries in this spin basis are $O(\tau^2)$. Eliminating the other entry therefore changes the vanishing condition by $O(\tau^3)$ only. All estimates are uniform in direction. This proves the necessary condition even without assuming that a curve of zeros exists along every ray.

For $2\times10^{-10}\le\gamma\le5\times10^{-6}$ the lower-edge coefficient is below $-0.00024\gamma$, and the upper is above $+0.00024\gamma$. The [rational bounds](../src/bhsm/systems/recovery_joint.py) use $1.12\times10^{-6}<|\nu|<1.2\times10^{-6}$, $0.000117<|d_1-d_2|<0.000121$, $0.00044<\mu<0.00045$ and the pole estimates. Both possible zeros would have to start **outside** the linked interval. For some common positive time, neither block loses rank for any initial weight strictly inside the interval. The relative degree stays $-1$ by continuity. No numerical lower bound on this common time is inferred from the expansion.

For $0\le\gamma\le5\times10^{-11}$ the upper coefficient is below $-2\times10^{-14}$. On the axis rotational symmetry keeps both matrices diagonal. The two independent initial derivatives in angle and weight give a true zero curve there by the [implicit argument](induction_node.md). It enters the linked interval. This excludes uniform protection of every nearby initial weight on that weak branch. It does not imply failure of the equal-weight state. The intervening interval of couplings is not classified by these sufficient estimates.

## Connection to the finite-time test

At launch the exact solution also meets the [explicit spatial budgets](recovery_margin.md). Indeed the nonconstant character norm of $v$ is at most $(2c+174\gamma)\gamma/40$. The analytic band weight of $C_l$ at $1.05$ is $1.05^l c_l/(l+1)$ with $c_l^2=\sum_{j=0}^l(j+1)^2$. Dividing this weight by $2^l$ gives at most one, or at most two after multiplying by $l$, using $c_l/(l+1)\le\sqrt{l+1}$. Bound $a-1$ by the inverse-square series and bound its nonconstant part by differencing that series at the mean. Each invariant derivative costs at most twice the band degree. Including $\nu$ gives initial Dirac cost below $0.000032$ and Maxwell metric cost below $0.000021$. The photon displacement is unchanged. Subsequent propagation of these bounds by the full parent and neutral field equations is a further condition for the explicit $1/40$ interval.

The nonlinear constraint solved here is intrinsic and instantaneous. The material profile in the higher-dimensional enclosure, the physical value of $\gamma$, and a return extending through a complete cycle remain undetermined.
