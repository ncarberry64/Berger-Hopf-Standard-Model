# How local rotation can favor a spread-out compensating response

[Relaxation](BHSM_RELAXATION.md) · [Preparation](localization_spin.md) · [Earlier depth rotation](differential_lag.md) · [Calculation](../src/bhsm/systems/relaxation_spin.py) · [Tests](../tests/test_systems_relaxation_spin.py)

**The charges oppose each other. Their angular contributions add.** On the saved depth profile, putting both contributions directly over the child concentrates almost a whole unit of angular momentum there. The returning wave motion is broadly distributed. Allow the angular frame to adjust around the child and this mismatch costs energy, even if the charge is exactly zero. A more diffuse compensating state can lower that cost enough to pay for an electric field.

This is a comparison of prepared states. It addresses the incentive for spreading the compensation, while keeping the child localized by assumption. It supplies neither the transport across the empty region nor the binding of the child itself.

## Work backwards from a moving charged enclosure

Use the real normalized envelopes $f,g$ of the [localization test](localization_field.md) and the saved orthogonal spin columns $a,b$. For $0\le q\le1$ put
$$
 \psi_+=fa,\qquad \psi_-=(\sqrt{1-q}\,f+\sqrt q\,g)b.
$$
The two supports are disjoint with vanishing first derivative at their edges. All local first-order bilinears of the second column are affine in $q$. The signed charge on each cut in the empty collar is $-q$, and the whole parent remains neutral. The integrated angular reading of the added column is $s_+\simeq-0.499275$. The removed column, **including the subtraction sign**, contributes $s_-\simeq-0.499275$. Keep the existing electric twist and no separate seed angular generator. The charged angular derivative has zero expectation in each real scalar envelope, by integration by parts. The homogeneous spinor and connection readings are unchanged as $q$ varies.

Keep the [stationary depth law](renewal_profile.md), geometry, wave positions and scalar. Only the common electric Gauss law is imposed. This uses the earlier angular contact with no new independent normal spin flow. The two canonical velocity columns may readjust. We do not impose a spatial spectral sign restriction here. The [independent energy test](localization_energy.md) uses such a restriction and a different budget.

## Let the angular frame respond to position along the surface

Use a unit quaternion $t+\mathbf n$, $t=\cos\theta$, $R=1-t^2=|\mathbf n|^2$, and Haar weight $w(t)=2\sqrt R/\pi$ on $[-1,1]$ after averaging directions. Here $R$ is a dimensionless angular function. The point-fixing rotation $K$ about the third axis acts by conjugation, is Killing for the axial Berger metric and satisfies $K(t)=0$. Write $K$ in the invariant frame $E_i$ and take a divergence-free trial shift $\beta(t)K$. Then

$$
 \mathbf k=R\hat z-n_z\mathbf n-t\,\mathbf n\times\hat z,\qquad E_i t=-n_i,\qquad
 k_z=n_x^2+n_y^2 .
$$

The shift is independent of depth. The frame can rotate differently near and far from the child. A constant rotation is free. For the [weighted Levi-Civita constraint](axial_tensor.md) with $s=\cos x$, $I_\tau=2\pi^2r\zeta^2$ and $h=(H,H,L)$, the shift cost before elimination is

$$
 A(\beta)=\frac{I_\tau}{4}\int wG(\beta')^2dt,\qquad
 G=\int dx\,\Lambda s^3\,\mathbb E_{\mathbf n|t}
   [|h\mathbf k|^2\,|\mathbf n/h|^2] .
$$

Only the symmetrized product of $K$ and $d\beta$ enters the extrinsic curvature, because $K$ is Killing. Its trace vanishes. The $s^2$ in the length of $K$ cancels the inverse length squared of $dt$. Replacing $K$ by $E_z/2$ and differentiating in depth instead gives the earlier $I_\tau\Lambda s^5 L^2/16$ coefficient. For $d=(H/L)^2-1$ direction averaging yields
$$
 G=R^2\int dx\,\Lambda s^3
 \left[\frac23+\frac{2d}{15}+R((L/H)^2-1)
                   \left(\frac8{15}+\frac{8d}{105}\right)\right].
$$
The trial space uses finite weighted energy. Cutting off the angle dependence in an arbitrarily small depth neighborhood of each shrinking tip costs vanishing additional energy. This is a weak test and does not prescribe a smooth polar frame. The [alternative pressure branch](relaxation_tip.md) must have its coefficients recomputed before using these numbers.

For the spinor use the [tangential Kosmann vertex](BHSM_COLLECTIVE_DIRAC_VACUUM_POLARIZATION_V14_42.md) in the same angular representation as the [moving pair](localization_motion.md). The derivative of a nonconstant multiplier contributes a spin connection term,
$$
 V_\beta=\beta(-iK+S_z/2)+\tfrac14\beta'\mathbf C\cdot S,\qquad
 \mathbf C=\int P\, [(-\mathbf n/h)\times(h\mathbf k)]\,dx .
$$
In the angular matrix-element basis $-iK$ has eigenvalue $j-i$. The last term follows by inserting $d\beta\otimes K$ into the antisymmetric Clifford contraction. In particular $C_z=-t(n_x^2+n_y^2)$. No freely chosen spin coefficient enters. The transverse parts of $\mathbf C$ average to zero on the trial envelopes.

A canonical one-form $U_i$ contributes the pairing of its momentum $pV_i$, $p=\Lambda s$, with
$$
 F_{\beta,i}=-\mathcal L_{\beta K} U_i
     =\beta\hat z\times U_i+\beta'(U_i\cdot\mathbf k)\mathbf n .
$$
For the saved $U=(u,0,l)$ and $V=(0,v,0)$ this averages to $uv(\beta-tR\beta'/3)$. The signed spin term has **the same factor**. Integrating the background and using zero total generator gives
$$
 \begin{aligned}
 r_q(t)&=(s_++(1-q)s_-)f^2+qs_-g^2-s_+-s_-,\\
 J_q(\beta)&=\int w r_q(\beta-tR\beta'/3)dt
             =\int w\, j_q\beta\,dt,\qquad
 j_q=\tfrac13 R(4r_q+t r_q').
 \end{aligned}
$$
The second expression follows by parts. It includes the angular spin current at the edges. $J_q(1)=0$ for every split. In particular a localized, electrically neutral pair has nonzero angular source even though its rigid reading cancels the background.

At unchanged wave momenta eliminate the frame by maximizing $J_q(\beta)-A(\beta)$. The angular momentum carried across each cut and the required differential rotation obey
$$
 B(t)=\int_t^1w j_q\,dt,\qquad
 \chi'=\frac{2B}{I_\tau wG},\qquad
 U_\chi=A(\chi)=\int_{-1}^1 \frac{B^2}{I_\tau wG}\,dt .
$$
Both end fluxes vanish. Since $B=O(R^{5/2})$ and $wG$ has that same leading order, $\chi'$ stays bounded. At the hemisphere cut the enclosed generator changes from $-0.499275$ at overlap to zero at separation. At the smaller cut it changes from $-0.872149$ to $-0.372874$. The pressure stored in this constraint must be included in subsequent shape variations. It cannot be counted as energy radiated away each turn.

## Could velocity changes remove the incentive to separate?

Vary both momenta by $p\,\delta V$ at fixed $U$. The total generator remains zero, so subtract its variation times the saved rotation frequency $\Omega$. With
$\eta_i=h^2 V_i-\Omega\hat z\times U_i$, the electric kinetic change is
$\langle\eta,\delta V\rangle_p+\|h\delta V\|_p^2/2$. The small projected residual $\eta$ is retained. Brackets integrate $p\,dx\,d\mu$, sum both one-forms and contract their components. Radial momenta have nonnegative cost and no pairing with $F_\beta$ here. Eliminating the shift adds
$\sup_\beta[J_q(\beta)+\langle F_\beta,\delta V\rangle_p-A(\beta)]$.

For a **lower bound** test any $\beta$ first, then allow arbitrary $\delta V$, even if it violates Gauss. Completing the square gives
$$
 \inf\Delta H\ge\sup_{\beta\in\mathcal P_N}
 \left[J_q(\beta)-A(\beta)-\tfrac12
 \|(\eta+F_\beta)/h\|_p^2\right].
$$
The constant polynomial enforces the total generator in the dual test. Optimize over Legendre polynomials through $N=2,6,12,24$. The velocity relaxation is over all spatial patterns. Only the trial shift in this inequality has a degree cutoff.

For an **upper bound in the restricted rotation model**, add just the longitudinal Maxwell momentum satisfying the common electric Gauss law. Its energy $U_E$ is at most $q^2$ times 0.015537 by the [coefficient bound](localization_field.md), retaining 16 density coefficients and using Parseval for the rest. The linear kinetic term against a homogeneous momentum vanishes by angular integration. The longitudinal potential is invariant under $K$. Thus only the invariant component $l=U_z$ of the common wave pairs with its gradient in $F_\beta$. Cauchy bounds the resulting extra shift source by $\sqrt{2U_E}\,\sqrt{2\delta A(\beta)}$, where
$$
 \delta=\frac{2\int p\,l^2/\min_i h_i^2\,dx}
 {I_\tau\min_t(G/R^2)}<10^{-22}.
$$
This follows from $k_z^2|\mathbf n|^2\le R^3\le R^2$. The saved common axial position is nearly zero. Therefore $U_E+(\sqrt{U_\chi}+\sqrt{\delta U_E})^2$ bounds the minimum cost from above. This comparison includes the electric energy once.

| Compensating fraction on the far half | Frame alone at saved velocities | Lower, velocities free | Upper, Gauss trial |
|---:|---:|---:|---:|
| 0 | 0.372635 | 0.358554 | 0.372635 |
| 1/2 | 0.194450 | 0.187451 | 0.198334 |
| 1 | 0.097911 | 0.094655 | 0.113447 |

All entries are in $rH$ above the homogeneous reference for these terms. They are numerical evaluations of variational bounds with the saved radial quadrature and omit interval rounding guarantees. The full angular momentum constraint can involve other shift directions and metric degrees of freedom. Its minimum need not share the upper bound or the trend in this table.

The minimum $D(q)$ in this restricted shift model with the common Gauss law is a convex quadratic. Indeed choose the longitudinal particular momentum linear in $q$. All further admissible velocity changes form a fixed linear subspace. The objective is the sum of two squared norms of affine functions plus linear terms. Eliminating those velocities is orthogonal projection onto the closure of that subspace in the combined norms, after completing the kinetic square. Thus $D'(1)=3D(1)-4D(1/2)+D(0)$. The upper bounds at the ends and lower bound at the middle give $D'(1)<-0.0368$. By convexity the cost decreases throughout the split. Keeping the child narrow, **moving the compensation away saves at least 0.2451**. Concentrating the trial pair in the first place takes work. The energy of either preparation exceeds the saved small disturbance.

## Does the returning angular motion actually trap the charge?

The test shift satisfies $[V_\chi,t]=0$. It cannot transfer probability between these cuts directly. It can change the subsequent current. As a diagnostic evaluate only the response to the saved momenta, before readjusting the waves. For the projected angular speeds $v_i=\int P/(\zeta s h_i)\,dx$, the centroid operator has derivative $-\sum v_i n_i Q_i$. On the real initial profiles its unperturbed second derivative has expectation $-(\sum v_i^2)\langle t\rangle$. The scalar potential commutes with this current. The rigid rotation commutes as well. The spin gradient contributes via $i[V_\chi,-\sum v_i n_i Q_i]$. For a column with angular amplitude $A$ and homogeneous current reading $u_z=\langle Q_z\rangle$,
$$
 \Delta\frac{d^2\langle t\rangle}{d\tau^2}
 =-\frac{v_1u_z}{2}\left(\int P\,\frac{8L/H+2H/L}{15}\,dx\right)
 \int w A^2 R^2\chi'\,dt .
$$
For the separated launch the two corrections are $-0.03420$ and $+0.02464$, in the same directions as the original $-2.65899$ and $+2.32855$. At overlap they are both $-0.06994$. This response initially favors mixing in the centroid test. The lower-energy split gives a possible destination. Its relaxation trajectory remains open. Transport and redistribution of the released energy must still be supplied by the evolving fields and material.

## Allow the child itself to broaden

There is an exact check on the importance of the fixed child assumption. For either real envelope $A_i$ replace it by
$$
 A_{i,\lambda}=\sqrt{1+\lambda(A_i^2-1)},\qquad 0\le\lambda\le1 .
$$
Each column remains normalized, and the two spin directions remain orthogonal as four-component states. The integrated homogeneous readings stay fixed and the angular first-order expectation still vanishes. Both the local charge and the frame source scale by $\lambda$ since their uniform parts cancel. At fixed transverse wave momenta the longitudinal Gauss correction scales by $\lambda$ too. Its kinetic cross term with the homogeneous momentum vanishes. The resulting electric and shift costs therefore scale exactly by $\lambda^2$.

In this restricted preparation space **both contributions can lower the same energy by broadening together**. At the uniform end the charge inside every cut vanishes. This is a direction of lower energy, without any assertion that the Hamiltonian flow follows it. A binding mechanism or an admissibility condition must explain why the child stays concentrated when the surrounding response spreads. The separate spectral and normal constraints could alter which states are accessible.
