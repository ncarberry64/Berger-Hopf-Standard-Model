# How much pressure has to cross a moving layer?

[Cycle study](BHSM_CYCLE.md) · [Width variation](cycle_width.md) · [Fixed profile comparison](parent_work.md) · [Calculation](../src/bhsm/systems/cycle_width.py) · [Checks](../tests/test_systems_cycle_transfer.py)

A moving layer can store radial momentum on one stroke and give it back on the other. **Even after allowing this exchange, the two tested pressure terms fall short on every closed path in the width interval.** This is an inverse requirement on a particular round projection of the stress.

## Work backward from a full return

Use the [two conservation equations](normal_balance.md) on a round parent with radius $R_p(t)$, unit lapse, zero shift, no external source and both caps folded once. Time here is proper time. The depth $y$ runs from the median to $b=\pi/2$. All densities include the orbit volume. For the pushed profile of [the width study](cycle_width.md) set $\beta_a=P_a\sec y/\zeta(a)$. Assume the **total** angular trace per depth is $\Pi(t)\beta_a$ with $\Pi>0$. This counts the intrinsic fields once. Denote radial pressure by $p$, radial momentum by $M$ and energy by $\epsilon$. Then
$$
 \dot M+p_y=-\Pi\beta_a\tan y,\qquad
 \dot\epsilon+(M/R_p^2)_y=-H_p(p+\Pi\beta_a),\qquad H_p=\dot R_p/R_p .
$$
Zero tip traction fixes the pressure at **each** depth,
$$
 p(y,t)=\Pi\int_y^b\beta_a(z)\tan z\,dz+\partial_t\int_y^b M(z,t)\,dz .
$$
A fixed cut must receive the first term on time average if momentum returns. At a cut $Y(t)$ following the contact, the radial momentum and energy fluxes toward the tip are $p-\dot Y M$ and $M/R_p^2-\dot Y\epsilon$. The two faces cancel when rejoined. No outer source can be credited to an internal face.

For zero endpoint flux, returning energy and momentum require
$$
 \oint H_p\left(\Pi+\int_0^b p\,dy\right)dt=0,\qquad
 \oint\int_0^b p\,dy\,dt=\oint\Pi W(a)\,dt,\qquad
 W(a)=\int_0^b y\beta_a\tan y\,dy.
$$
The second condition is the integral of $\partial_t\int y M=\int p-\Pi W$. It applies even at fixed radius. Use $dt=R_{\rm angular}d\tau$ if the clock is conformal to the effective angular ruler. The parent expansion rate here remains $H_p$.

## Reconstruct both strokes without choosing a force law

The push has velocity $\dot a\,w(y)$ with $w=\sin y\cos y$ and $\partial_a P_a=-(wP_a)'$. As a conservation check take a fixed parent and a transported energy $\epsilon=E_0 P_a$ with constant $E_0$. The energy equation and zero endpoint flux then fix $M=R_p^2 E_0\dot a\,wP_a$. The pressure required above becomes
$$
 p=\Pi\int_y^b\beta_a\tan z\,dz+
 R_p^2 E_0\left[\dot a^2 w^2 P_a(y)+
 \int_y^b(\ddot a\,w+\dot a^2 w w')P_a\,dz\right].
$$
In the first integral $\beta_a$ is evaluated at $z$. This follows by integrating the derivative of $wP_a$ by parts. In particular the acceleration term can transmit pressure **at rest at a turn**. The local speed term cancels the sweeping term at a material cut. The relative energy flux vanishes there. The momentum correction at any fixed cut integrates to zero over a smooth periodic motion. The tests check this through a full narrowing and widening excursion with independent differences of the transported momentum. This kinematic reconstruction specifies what a stress would have to do. It supplies neither the energy inventory nor the force law of the parent.

## What the two available terms can pay

On the fixed-material width path the normalized label pressure integrates to zero exactly. For a separate explicit metric variation, test whether the *whole* squared cost $N$, including its offset, scales as $e^{-2u}N$ under uniform radial length dilation $e^u$ at fixed angular metric, fixed profile in depth and fixed canonical data. This is an additional conditional continuation of the [round form](flow_normal.md) off the round metric. Its integrated pressure is $-\partial_u H=2\chi N$. The same contribution must not be added again through the label. The saved round form by itself does not determine this separate metric derivative.

With the regular tip ratio $X=\chi/\Pi$ the remaining required pressure per trace is $W-2XN$. Initially this lies between **0.02028 and 0.02030**. On the whole interval $-0.2\le a\le0$ it exceeds **0.0027**. Thus for periodic momentum the other stresses must obey
$$
 \oint\int_0^b p_{\rm other}\,dy\,dt > 0.0027\oint\Pi\,dt .
$$
This inequality measures missing pressure integrated in time. It is neither the width force nor dissipated energy. A kinetic energy $p_a^2/(2\mathcal M)$ would itself contribute $T\,\partial_u\log\mathcal M$ if the width inertia depended on radial length. Such a contribution and any change to the angular loading must be derived together. The result excludes only the two terms tested. An independent radial pressure inserted without its angular work would face the [mixed derivative test](parent_work.md).

## Could the energy released by narrowing pay for the pressure?

In the reversible one-coordinate test with the other data held, let $\Pi_{\max}$ bound the derivative $h'$ along the excursion. The primitive at $-0.08$ is above $-0.00029$, its derivative there is about $-0.0000261$, and its minimum lies to the right. Convexity puts that minimum above $-0.00030$. Hence a release from rest can supply at most $T<0.00030\Pi_{\max}$ in width kinetic energy.

If that kinetic pressure is the **only** additional term, with unchanged projected angular loading and no other energy exchange, a necessary condition is
$$
 \sup\left|\partial_u\log\mathcal M\right|\,
 \frac{\Pi_{\max}}{\langle\Pi\rangle_t}>9 .
$$
Here the average is over one period in proper time. For example a quadratic scaling of the inertia with radial length gives a sensitivity of two, insufficient at constant trace. This is a constraint on a candidate reduction. The moving join has its own separate kinetic and angular variations.

## Enclose the difference throughout both strokes

Let $d=e^a$, $s=\sin x$, $c=\cos x$, $h=\sqrt{c^2+d^2s^2}$ and $F=(2x+2sc)/\pi$. Transform the numerator to
$$
 W\zeta=\frac{15}{2\pi}\int_0^b d\,y\,s(1-F^2)^2 h\,dx .
$$
Its integrand has logarithmic derivative $1+w(y)/y+\sin^2y$ between one and three, while $0<\partial_a\log\zeta<1$. On each of the same 80 cells of length $l=1/400$ use the validated midpoint value of $W$ times $\exp(-3l/2)$ as a lower bound. Bound $N$ and $X$ above by their midpoint values plus half a cell times the enclosed magnitudes of their derivatives. The strict inequality is checked on each cell with ball arithmetic. No speed, period or phase lag enters this bound.
