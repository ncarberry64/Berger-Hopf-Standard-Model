# Which width could carry the pressure back?

[Cycle study](BHSM_CYCLE.md) · [Prior pole and width test](recovery_pressure.md) · [Calculation](../src/bhsm/systems/cycle_width.py) · [Independent checks](../tests/test_systems_cycle_width.py)

**The two force requirements can agree after the profile narrows.** At a factor of about $0.92344635$ in the tangent of depth, the same energy derivative would cancel the leading pole pressure and hold the width stationary. Its required value changes as the profile moves. A reversible path that supplies the required derivative throughout would have a second turning point near a factor of $0.83418$. Whether the parent supplies this path, its inertia and the additional local stresses remains open.

## What is allowed to move?

Use the saved [finite width push](flow_normal.md) on the fixed identity material. With $x$ the original depth from median to pole and $a$ the change of log width, set
$$
 d=e^a,\qquad \tan y=d\tan x,\qquad j=\frac{dx}{dy}=d^{-1}\cos^2x+d\sin^2x .
$$
Let $F=(2x+\sin 2x)/\pi$, $\tau=F'$, $L=1-F^2$, $G=\sqrt{15/(2\pi)}\cos x\,L$. The new half-density is $G_a(y)=\sqrt j\,G(x)$ with $P_a=G_a^2$. **Change the probability per label** to $g_a(F(y))=P_a(y)/\tau(y)$. During a material variation hold that function of the label fixed. Moving the material itself while keeping the original probability per label would have a different adjoint.

At each finite $a$ this preserves normalization, the even median condition and the fourth-order zero of $G_a$ at the tip. The quotient $G_a/L(y)$ vanishes linearly and belongs to the [oriented input form domain](normal_domain.md). The carrier has already been included once. Full smooth extension of a physical spinor remains a separate test.

## Require regular leading pressure at each width

Continue the [same profile variation](recovery_pressure.md) with instantaneous angular trace $\Pi>0$, $\zeta=\int P_a\sec y\,dy$, $N=\int |G_a'|^2dy-1/4$ and $\chi=\partial H/\partial N$. Primes in the next expressions differentiate in $y$, and $V=-G_a''/G_a$. Define
$$
 A=\frac1\zeta\int Fg_a(\sec y)'\,dy,\quad
 J=\int Fg_a V'\,dy,\quad
 B=\partial_a\log\zeta,\quad D=\partial_a N.
$$
Here $F=F(y)$ in both integrals. The radial pressure from the normalized material label is
$$
 p(y)=\tau(y)\left[\int_y^{\pi/2}g_a(F(z))\left(\Pi\sec z\tan z/\zeta+\chi V'(z)\right)\,dz-(\Pi A+\chi J)\right].
$$
The tail integral vanishes at least as the fourth power of pole distance since $g_a$ vanishes to order six. All additional explicit local stresses are assumed regular there. Regularity requires $X(a)=\chi/\Pi=-A/J$. The radial pressure above has zero integral at each width. It alone cannot supply the [positive mean work](parent_work.md) of a stationary radial balance.

For fixed other canonical data, $\partial_a H=\Pi R(a)$ with $R=B+XD$. In the original coordinate, $B=\int G^2\sin^2y\sec y\,dx/\zeta$ and $D=2(A_+d^2-A_-/d^2)$ with $A_\pm$ from the [normal form](flow_normal.md). The earlier nonzero residual at $a=0$ is the starting value of this test.

## Where the force vanishes

On $-0.2\le a\le0$, the enclosures give $J<0$, $D<0$, $X'(a)>0.04$ and $R'(a)>0.005$. There is exactly one zero of $R$ in this interval.

| Quantity at the zero | Enclosure |
|---|---|
| $d$ | $(0.92344634849636,\ 0.92344634849639)$ |
| Required $\chi/\Pi$ | $(0.02136099,\ 0.02136101)$ |
| $\partial_a^2 H/\Pi$ if the tip condition persists | $(0.07313579,\ 0.07313581)$ |

At $a=0$ the required ratio is about $0.02703546$. A constant ratio cannot implement even this one-dimensional motion. At the shifted zero, $\Pi R'$ is positive because the derivative of $\Pi$ multiplies $R=0$. It is a restoring derivative **along the constrained family**. Other changes of profile shape remain untested.

## What a reversible cycle would require

If the only profile dependence of a single energy is $H(w,N)$ with $w=\log\zeta$, then $H_w=\Pi$ and $H_N=\chi$. As $D<0$, the width is a local function of $N$. If the tip condition holds also under independent nearby changes of the angular ruler at fixed other data, the first-order equation $H_N=X(a(N))H_w$ requires
$$
 H=h\!\left(w+\int^{N}X(a(n))\,dn\right).
$$
This follows by holding the argument of $h$ fixed and differentiating. This is a consistency requirement on the energy. The calculation does not add such a function to the action. Along the finite push the change in its argument is
$$
 \mathcal F(a)=\int_0^a R(v)\,dv
 =\log\frac{\zeta(a)}{\zeta(0)}+\int_0^a X(v)D(v)\,dv .
$$

If $h'>0$ and the other coordinates are held, equal energy at two points of rest requires $\mathcal F=0$. Besides the release at $a=0$, there is exactly one such point in the tested range, $-0.1825<a_{\rm in}<-0.18$. The two contributions to $\mathcal F$ there have opposite signs and magnitudes close to $0.01665$. They are changes of the energy argument. The corresponding work terms must be weighted by $\Pi$ along the path.

For any reduction that actually yields a regular positive quadratic kinetic energy $M(a)\dot a^2/2$ with no additional forces, the comparison period would be
$$
 2\int_{a_{\rm in}}^0\sqrt{\frac{M(a)}{2[H(0)-H(a)]}}\,da .
$$
Both turning points are simple, so this integral would be finite for bounded positive $M$. No value of $M$ has been supplied. An evolving load changes the work balance. With the same tip condition at every instant the width part of the cycle work is $\int_{a_{\rm in}}^0[\Pi_{\rm outward}(a)-\Pi_{\rm inward}(a)]R(a)\,da$. Any imbalance must be exchanged with the other degrees of freedom. Assuming a free retracing of the path would miss such an exchange.

For a fixed parent radius the angular ruler is proportional to $1/\zeta$. It grows by **more than $1/128$ already at the stationary point**. Its ratio at the putative inner turn lies between $1.0167$ and $1.017$. Applying the [short-time winding comparison](recovery_margin.md) over this path would require accounting for that change and the duration.

## Checks on the finite variation

The integrals use validated complex ball quadrature at 112-bit working precision. For the pole moment, transform $F(y)/\tau(y)=[(\cos^2x+d^2\sin^2x)y+d\sin x\cos x]/(2\cos^2x)$ and use
$$
 V(y)=-j^2G''/G-2jj'G'/G-(j')^2/4-jj''/2
$$
with derivatives on the right now taken in $x$. Cancel all inverse powers of $G$ and $\cos x$ from $G^2(F/\tau)j\,\partial_x V$ before evaluation. For $A$ use $L/\cos x=2(1+F)[1/\operatorname{sinc}(\pi/2-x)-\sin x]/\pi$. The angle is $x+\arctan[(d-1)\sin x\cos x/(\cos^2x+d\sin^2x)]$ with analytic integration restricted to arguments inside the unit disk for the arctangent. The square root checks its own branch.

Eighty cells of length $h=1/400$ cover the tested range. On each, enclose the derivative integrals by varying $d$ over the whole cell. For the primitive, the linear term about the midpoint integrates to zero and the remaining correction to $hR(a_{\rm mid})$ is bounded by $h^2\operatorname{rad}(R')/4$ from that cell. The two signs at $-0.1825$ and $-0.18$ and monotonicity of $R$ certify the inner bracket. The tests independently evaluate the pole moments from the first variation of $G_a$ under the bulk normalization direction $\delta F=-F$ and verify the integrated angular and normal contributions.
