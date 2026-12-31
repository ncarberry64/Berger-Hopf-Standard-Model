# Which pressure would support the perturbed spacetime?

[Overview](BHSM_RELAXATION.md) · [Material gradient](differential_material.md) · [Moving join](cycle_material.md) · [Carrier](../src/bhsm/systems/relaxation_material.py) · [Pressure calculation](../src/bhsm/systems/relaxation_pressure.py) · [Tests](../tests/test_systems_relaxation_motion.py)

## Always compare the two sides

Use the [earlier boundary convention](bhsm_primordial_boundary_tension_action_source_closure_v5_12.md). Write $\Delta p=p_{\rm inside}-p_{\rm outside}$ in the local rest frame. Both sides may be under pressure even when the jump is zero. Positive work here means that outward displacement of the chosen interior receives energy. Equal additions to both pressures cancel. The calculation determines requirements on a **difference**, leaving the absolute pressures unspecified.

On a reflected cap let $x$ increase from the middle toward a tip, $s=\cos x$, $\tau=\sin^2(2f)/\int\sin^2(2f)$, $F=\int_0^x\tau$, $\Lambda=1-F^2$ and $P=15\Lambda^2\tau/8$. The fixed clock is proper time divided by $r$, $R_F=2\zeta r$, $V_0=\pi^4R_F^7/2$. The volume selected by the join is an average over nested surfaces, since $\Lambda(x)=\int_{F(x)}^1 2\sigma\,d\sigma$. A surface of fixed label has displacement $\delta x=-\delta F/\tau$. Summing its normal work over those same surfaces gives

$$
 \delta W=r V_0\int s^3 \Delta p(x)\,\delta\Lambda(x)\,dx .
$$

This tests pressure coupled to the actual label of the retained join. The whole spatial volume at fixed metric has not changed. For a prescribed pressure difference fixed in space the conserved energy includes $-W$, with $W$ evaluated relative to launch. A pressure that changes in response to the motion requires a separate environmental energy equation. Here the pressure is present at all times. No term depending on future data is used.

## An obstruction and a way to remove it

Use the [Lorentzian join comparison](return_material.md) at unit linear stiffness on the saved radius. The material energy is $r[\int U\,dV+1/(8I)]$ with $dV=V_0s^3\Lambda dx$, $I=\int(1+X^3)dV$, $U=X/2+X^4/8$, and
$$
 X=\frac{4f_x^2+3\cos^2 f/\cos^2\chi+3\sin^2 f/\sin^2\chi}{R_F^2},
 \qquad \chi=(\pi/2-x)/2.
$$

Let $B=E_f-\partial_x E_{f_x}$ be the direct angle gradient with $\Lambda$ held fixed. Write $H$ for all label derivatives, including the indirect part of the join. With $k=4\tau\cot(2f)$, the [normalized adjoint](material_reaction.md) gives the interior stationary equation

$$
 B+k\left(\int_x^{\pi/2}H(y)\,dy-\int_0^{\pi/2}F H\,dx\right)=0.
$$

The bracket has zero mean under $\tau$. This follows by reversing integrals, for example when $\int F(1-F)|H|<\infty$ and the weighted terms exist. Every regular pressure acting through this label must therefore pass

$$
 M=\int \tau B/k\,dx=\int B\tan(2f)/4\,dx=0 .
$$

This is an integrated consequence of the interior equation. The factor $g=\tan(2f)/4$ diverges at the median and cannot be used as an admissible displacement there. For numerical evaluation use $\int[g E_f+(E_{f_x}-E_{f_x}(0))g']$. The subtracted flux vanishes quadratically at the median and $g$ vanishes at the tip. The code reconstructs $f_x$ from the logarithmic derivative of the saved canonical angular density, with an even expansion of the flux at the median. Three fitting intervals test this subtraction.

On the old profile $M\simeq570.78$ in the lifted units. Moving along the existing width tangent $f=f_0+a\sin(2x)/2$ gives a zero near **$a=-0.00708605$**. This is an angle coordinate, not a percentage change in radius. The normalized label and its entire charge reading move with it. At the zero define $T=B/k$. If $T$ has an integrable derivative and the endpoint products exist, the required total label derivative is exactly $H=T'$. Integration of the adjoint recovers $-T$ because $\int\tau T=0$. Thus the formal pressure requirement is

$$
 2r V_0 s^3 F \,\Delta p(x)=T'(x)-H_{\rm other}(x).
$$

It is a force requirement derived backwards from balance. It gives no independent law for the exterior. On the old fractional branch the [local residual](differential_material.md) scales as $\rho^{9u-4}$ with $u\simeq0.59307$ and $\rho=\pi/2-x$. For an uncancelled coefficient, $\Delta p$ would have to scale as $\rho^{8u-8}$, about $\rho^{-3.26}$. A bounded profile cannot meet that requirement. The [alternative local weight](relaxation_tip.md) changes $B$ and requires its own global calculation.

## Reconstruct only what the retained directions measure

At this width, hold the prepared separated columns and canonical fields at launch. Vary the axial strain by $b s^2$. Vanishing projected axial force gives $b\simeq0.000232$. Pressure acting through the volume makes no direct contribution to this volume-preserving variation. The common field, the angular currents, the electric inverse and the frame response are included in the variations. The extra transverse wave begins at zero.

For six independent probes let $v_i=\Lambda L_i(2F^2-1)$ with Legendre polynomials of degrees zero through five. Set $F_{\rm trial}^2=F^2(1+2\sum c_i v_i)$. Reconstruct the angle from $F'_{\rm trial}=\tau_{\rm trial}$ and $\sin^2 2f_{\rm trial}=\tau_{\rm trial}/\tau_{\rm trial}(0)$. This keeps the perturbations admissible near zero amplitude. Solve the pressure work equation against those probes and the width tangent. In the measure $s^3 F^2\Lambda\,dx$, choose the minimum norm solution by expanding the jump in the seven test functions $v_i/\Lambda$ and $(\partial_a F)/(F\Lambda)$. No measured quantity enters. The projection is one possible static environment.

The maximum sampled jump rises from about 23.5 to 62.4 as the number of label probes increases from three to six. The sixth reconstruction still leaves a force about 9.49 on a seventh, unused label probe. The growth and this independent residual prevent a claim of full pressure balance.

## What restores locally

At fixed spatial pressure the work is affine along the six $F^2$ perturbations. The Hessian of the remaining energy in those six directions and axial strain has all seven eigenvalues positive. The smallest is approximately 499 in these coordinates. Halving the perturbation step changes the symmetric matrix by about 37.5 in maximum row sum. This is a numerical check of a restricted minimum at a frozen charged launch. The width direction is also checked separately. Including environmental work gives stiffness about 34,250, inverse mass 0.000399 and isolated small-oscillation frequency 3.697 per time unit. The phase of the rotating field, motion of the charged state and allowing other material directions all affect the actual response.

An equilibrium displacement is only a starting condition. The [forward calculation](relaxation_motion.md) tests that condition through charging, motion and pressure recoil.
