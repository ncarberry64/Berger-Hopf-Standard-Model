# How unequal bypasses give the differential an angular moment

[Overview](BHSM_ANGULAR_SUPPORT.md) · [Saved openings](spike_flow.md) · [Saved periods](spike_period.md) · [Calculation](../src/bhsm/systems/support_routes.py) · [Independent checks](../tests/test_systems_support_routes.py)

**Moving the accessible paths to one side leaves a signed angular pattern in the surrounding flow even when every circulation period is zero.** The other side gives its mirror image. The angular quantity belongs to the spacetime differential. The cuts indicate excluded paths. There is no angular velocity, moment of inertia or mechanical spin assigned to the underlying pure-energy geometry. The intrinsic electric twist is a separate input.

## Hold the through gap open

Use the stationary, dimensionless comparison of the saved [two sharp obstructions](spike_flow.md). In the strip $|y|<1$ the inlet and outlet currents tend to $\hat x$. Keep the two blocked lengths and the gap between them fixed. Put their ends at $x=0$ and $y_i=(-b,-a,a,b)_i+h$ for $0<a<b<1,\ |h|<1-b$. The displacement $h$ describes the arrangement of **accessible paths relative to the walls**. It is distinct from moving the two cuts in opposite directions or changing the gap width.

Let $k=\pi/2$, $z=x+iy$, $t=-i\sinh(kz)$, $t_i=\sin(ky_i)$, $P(t)=t^2+pt+c$. The complex current is
$$
 w=j_x-i j_y=\frac{P(t)}{\prod_{i=1}^4\sqrt{t-t_i}} .
$$
Take principal roots on the downstream side $x>0$, where $\operatorname{Im}t<0$, then extend by $w(-x,y)=\overline{w(x,y)}$. The denominator is real in the openings and at the walls. Its boundary value on each blocked interval is imaginary. In the central opening its sign is negative. This gives the correct incident direction, impermeable faces and zero divergence and curl on the accessible region. The inverse square-root tips have finite integrated quadratic energy.

Write $D(t)=\sqrt{|\prod_i(t-t_i)|}$. On the lower and upper cuts the downstream traces of $j_y$ are $P/D$ and $-P/D$ respectively. For a single-valued potential set
$$
 \int_{y_1}^{y_2}\frac{P(t(y))}{D(t(y))}\,dy=
 \int_{y_3}^{y_4}\frac{P(t(y))}{D(t(y))}\,dy=0 .
$$
These are two linear equations for $p,c$. The two weighted means of $t$ belong to disjoint intervals, so the equations are independent. At $h=0$, $p=0$ and $c=-C_0$ recover the saved passive solution. This extension determines the flow without inserting an extra circulation. The asymmetry enters through the prescribed openings.

## Measure the signed moment

Subtract the undisturbed current, $\delta j=j-\hat x$, and define
$$
 M=\int_{\rm strip}(x\,\delta j_y-y\,\delta j_x)\,dx\,dy .
$$
The total integral of $\delta j_x$ vanishes by throughflow conservation and that of $\delta j_y$ by reflection in $x$. A change of origin therefore leaves this excess moment unchanged. The comparison has no physical unit conversion from $M$ to the parent's angular generator.

Use a stream function $(\delta j_x,\delta j_y)=(\psi_y,-\psi_x)$ with $\psi=0$ at the walls and far ends. The two face traces of $\psi$ agree on each cut by continuity at the tips. The distributional curl $\zeta=-\Delta\psi$ consists of the jumps $2j_y(0^+,y)$ across the cuts. Integrating by parts once for $M$ and then testing against $1-y^2$ gives
$$
 M=2\int\psi\,dx\,dy=\int(1-y^2)\zeta\,dx\,dy
 =2\left(\int_{y_1}^{y_2}-\int_{y_3}^{y_4}\right)
 \frac{(1-y^2)P(t)}{D(t)}\,dy .
$$
This is a weighted integral of the two turn patterns on the spacetime side. Each unweighted integral is zero. At $h=0$ the two weighted terms cancel. They also cancel for the [saved family of opposite periods](spike_period.md), despite its changing throughflow. At nonzero offset the weighted terms need not cancel. Reversing the drive reverses $M$ while leaving the quadratic energy unchanged.

| Offset $h$ | Lower bypass | Through gap | Upper bypass | $M$ | Strip excess energy |
|---:|---:|---:|---:|---:|---:|
| −.125 | .434268 | .864306 | .701426 | −.060612 | .118159 |
| 0 | .568803 | .862394 | .568803 | 0 | .117756 |
| +.125 | .701426 | .864306 | .434268 | +.060612 | .118159 |

Here $a=1/4$, $b=5/8$. Reflection preserves the through and total around readings. The difference between the two bypasses detects the sign of the angular response. The [tests](../tests/test_systems_support_routes.py) also integrate the moment and excess energy directly in the two-dimensional strip.

## Force, torque and persistence

Use the [saved energy variation](spike_flow.md#what-load-follows-from-the-same-current) at fixed far current. The zero periods permit evaluation by the upper wall drop. For $E=2\int_0^\infty(j_x(x,1)-1)\,dx$, write
$$
 D_i=\frac{P(t_i)^2}{k\cos(ky_i)\prod_{j\ne i}|t_i-t_j|},\qquad
 E'(h)=\pi(-D_1+D_2-D_3+D_4).
$$
Every lower end retreats along its cut for increasing $h$ and every upper end advances. At $h=.125$ this derivative is $.00707736$. Near equal bypasses the computed derivatives are
$$
 M'(0)=.48179900,\qquad E''(0)=.04686905,\qquad
 \frac{M'(0)^2}{E''(0)}=4.95274 .
$$
The response is linear in a small displacement while the excess above the symmetric flow is quadratic. These derivatives use fixed integration nodes in the endpoint substitutions and a complex step, checked with real differences. The positive curvature favors centering if the opening arrangement can vary freely to reduce this energy. A persistent unequal arrangement needs a constraint or another sustaining interaction. Neither its choice nor a time evolution law follows from this derivative.

There is a further test of the direction of the transmitted stress. Use $T=|j|^2 I/2-jj^T$ as in the saved comparison. For $X>0$ let
$$
 \mathcal T(X)=\int_{-1}^1(XT_{yx}-yT_{xx})\,dy .
$$
The stress is symmetric and divergence-free outside the cuts. The walls carry vanishing tangential traction, giving
$$
 \mathcal T(X)=\frac12\int_X^\infty x\,[j_x(x,1)^2-j_x(x,-1)^2]\,dx .
$$
At $h=.125$ the limit $\mathcal T(0^+)=-.02027517$ reverses under $h\mapsto-h$. The upstream section has the same signed flux, so the net flux through the two ends of a centered box vanishes. The face tractions cancel between the two sides of each zero-thickness cut. The end reactions point along $x=0$, with zero moment about the center. Thus angular stress can pass through a section while the net torque on the two obstructions is zero. A rate of change of the parent's angular momentum still requires its own evolution law.

## A second route with the original positions held fixed

At $h=0$ designate $A=\sin^2(ka)$ and $B=\sin^2(kb)$. Replace $p=0$ by $p=-H$ in the complex current, keeping $c=-C_0$. This adds $-Ht/\prod_i\sqrt{t-t_i}$. It produces **equal** periods on the two cuts. It requires a supplied circulation. For the following three integrals let $0<\theta<\pi/2$, $s=A+(B-A)\sin^2\theta$, $y=\arcsin(\sqrt{s})/k$. Put
$$
 J_1=\frac1k\int\frac{d\theta}{\sqrt{1-s}},\qquad
 K_1=\frac1k\int\frac{d\theta}{\sqrt{B-A+(1-B)\sin^2\theta}},\qquad
 m_1=\frac4k\int\frac{(1-y^2)\,d\theta}{\sqrt{1-s}} .
$$
Direct integration of the traces gives period $2H J_1$ at each cut. The added upper bypass is $-H K_1$ and the lower bypass gets $+H K_1$. The central opening has zero added net current by oddness. The added stream function has value $H K_1$ on each cut. Integrating its Dirichlet energy against the two jumps of $j_y$ gives $2H^2 J_1 K_1$, with zero cross term against the passive gradient. Consequently
$$
 M=m_1 H=4.20799776 H,\quad
 E-E_0=2J_1 K_1 H^2=3.31609916 H^2,\quad
 g_{\rm strip}=\frac{M^2}{2(E-E_0)}=2.66989078 .
$$
These are exact dependencies on $H$ in this branch, with rounded coefficients for the saved opening. The same definition of $g_{\rm strip}$ in the limit $h\to0$ gives 4.95274 for the zero-period displacement. The wall-drop expression for the passive energy cannot be reused for the added circulation.

## From two strips to a necessary angular response

In the [previous balance](axial_shift.md#changing-only-the-velocities-cannot-pay-for-it) the depth weight is $f=\sin^2 x_{\rm depth}$. Here $x_{\rm depth}$ is distinct from the longitudinal strip coordinate. To isolate the conversion that the parent equations would need to justify, take two equal layers with opposite signed currents in the excess angular component. Suppose a strip moment $M$ contributes $\alpha M$ to the differential's integrated angular generator at its layer. Let $\beta>0$ convert an increment of the comparison energy to $rH$. Neither quantity is assigned a value. The orientation and area of the projection, angular normalization, and spatial scale all matter.

The net generator of this pair vanishes. The magnitude of its weighted moment is $S=|\alpha(f_1-f_2)M|$. Opposite flows on opposite sides at equal absolute depth have $f_1=f_2$ and do **nothing** for this moment. To counter the saved residual the signs must put the negative contribution at larger $f$. The paired excess costs $S^2/(2g)$ with
$$
 g=\frac{g_{\rm strip}}{2}\frac{\alpha^2(f_1-f_2)^2}{\beta}.
$$
For translations this expression holds to leading order near zero offset. It omits the cost of maintaining the incident flow, holding the positions, changing the metric and any coupling between layers. For an already circulating reference only energy changes relative to that reference count. In particular this two-copy test compares with symmetric passive strips and does not presume that all pre-existing support must be purchased from one pulse.

Let $M_0=.02677429$, $D=4A_{\rm shift}+2V_{\rm shift}=.71335753$ from the previous fixed-position test. If the new flow must be funded by the same pulse, its cost and the remaining angular cost together have lower bound
$$
 \min_S\left(\frac{(M_0-S)^2}{D}+\frac{S^2}{2g}\right)
 =\frac{M_0^2}{D+2g}.
$$
At the larger budget $.00040389329$ this requires $g\ge .530762$. Equivalently $|\alpha(f_1-f_2)|/\sqrt\beta$ must reach .63055 for the supplied-period control or .46296 in the small-translation comparison. At the threshold the minimizer removes 59.81% of $M_0$. The earlier 36.60% was a lower requirement with no extra energy charged for that support. The two requirements apply to different accounting. The measured signs, costs and fluxes specify tests for a proposed transfer from route geometry to the differential. No choice of conversion, stable angular balance, microscopic spin or restoration of the electron follows from this strip alone.
