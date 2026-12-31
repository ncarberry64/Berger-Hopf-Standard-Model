# Does the parent size disturbance supply the required angular pressure?

[Overview](BHSM_EVOLVING_FLOW.md) · [Stationary jump](equilibrium_junction.md) · [Scale modes](equilibrium_response.md#why-the-parent-scale-grows) · [Calculation](../src/bhsm/systems/formation_jump.py) · [Tests](../tests/test_systems_formation_jump.py)

**All six saved growing size disturbances fail an additional gravitational equation.** The flow pushes in the opposite direction from the required change in angular pressure. Even a bound allowing every returning contribution to cooperate falls below 4.8% of the requirement. The scalar equations admit growth, but those particular disturbances cannot be solutions of the full equations with the assumed metric and sources. This leaves stability open.

## A local condition on an evolving parent

Take $R^2 S^2[-F^2dt^2+dx^2+\cos^2x\,d\phi^2+\sin^2x\,d\psi^2]$ as in the [contact calculation](encapsulation_contact.md#the-stationary-contact-imposes-a-jump). Here $S$ and $F$ depend on time and latitude. Reflection symmetry fixes the interface at $x_0=\pi/4$, so its physical size changes with $s(t)=S(t,x_0)$. Use the outer value at larger $x$ minus the inner value at smaller $x$ for a jump. Keep the surface coefficient $\tau$ fixed.

Consider the **regular one-sided** difference $A=P_\phi-P_\psi$ in gravitationally weighted optical units. The lapse contribution to each spatial Ricci entry of the reference metric is $-\nabla_i\nabla_i F/F$. The difference for the conformal scale adds $-2\nabla_i\nabla_i S/S$ before weighting by $S^2$. Tangential gradients vanish and time derivatives enter equally in the two directions. The isotropic curvature, trace and cosmological terms also cancel. Since the angular Hessian entries of a radial function are $-\tan x$ and $\cot x$ times its $x$ derivative, the required difference is

$$
 A=(\tan x+\cot x)(2S S_x+S^2 F_x/F).
$$

At the fixed coordinate surface the junction relations are $[S_x]=-\tau s^2/2$, $[F_x]=0$. The time-dependent terms introduce no normal derivative in those jumps. The neutral surface tension is isotropic in the two tangent directions. The regular charged and electromagnetic stresses extend continuously through the contact. Thus the path stress alone must obey

$$
 [A_{\rm paths}]=-2\tau s^3,\qquad
 \delta[A_{\rm paths}]=-6w\,\delta s/s,\qquad w=\tau s^3
$$

with $w$ evaluated on the stationary state for the linear equation. The density and trace equations used in the scalar model do not impose this difference. This check applies to the symmetric mode with zero coordinate displacement. A bending surface would require its own moving normal and stress matching.

## What reflected paths actually supply

The [saved intensity](equilibrium_junction.md#construct-the-populations-and-test-them-in-the-forward-direction) includes the gravitational factor. For a direction at the interface use $u,v$ for the two tangential speeds, $\nu>0$ for absolute normal speed, $X=u/\sqrt2$, $Y=v/\sqrt2$ and $d\sigma=d\Omega/(4\pi)$ on the incident hemisphere. Write $Z=4I+XI_X+YI_Y$. At a fixed reflecting surface the incoming and outgoing intensities are equal. The outer population follows by exchanging the tangential directions and reversing their signs. Both operations together reverse the sign of $u^2-v^2$. The stationary jump is therefore $-4\int_+(u^2-v^2)I_-\,d\sigma=-2w$. Odd terms in either velocity integrate to zero.

For the radial lapse perturbation $h(y)e^{zt}$ with real $z>0$, the linear brightness perturbation satisfies $(\partial_t+D)\delta I=-ZDh$ with $D$ the spatial streaming derivative. Conformal scale does not deflect the null paths. The full return at the fixed surface is determined by the lapse. For an inner flight the latitude $y=\cos^2 x$ at age $a$ is

$$
 y(a)=\tfrac12(\cos a+\nu\sin a)^2+u^2\sin^2 a .
$$

It retraces the same latitudes in reverse order before the next reflection. The [flight duration](forward_tube.md) $T$ is the first positive return to $1/2$. Each previous leg is weighted by a further factor $e^{-zT}$. Integration by parts along the path gives the change at the interface, with no independently prepared incident perturbation,

$$
 \delta I_-= Z_-\frac{z}{1-e^{-zT}}\int_0^T e^{-za}[h(y(a))-h(1/2)]\,da,\qquad
 \delta[A_{\rm paths}]=-4\int_+(u^2-v^2)\delta I_-\,d\sigma .
$$

A spatially uniform change of clock gives zero. The stored scale profile is $S^2$ times its even polynomial, so evaluating that polynomial at $1/2$ and multiplying by $s$ gives the fractional change $\delta s/s$. Both responses use the saved normalization of unit fractional change of the cube root of proper volume.

## A bound independent of favorable timing

The normalized exponential average is positive and has total weight one. Only the even part $Z_{\rm ev}$ contributes here. Cauchy-Schwarz on the hemisphere of mass $1/2$ yields

$$
 C^2=8\int_+[(u^2-v^2)Z_{\rm ev}]^2\,d\sigma,\qquad
 |\delta[A_{\rm paths}]|\le C\sup_y |h(y)-h(1/2)|.
$$

The squared moment is polynomial of degree at most 104 in $\nu$ and trigonometric order at most 104 in the tangential angle. The 56-node Gaussian rule with 224 angles already integrates it exactly in exact arithmetic. For the lapse use the sum of absolute nonconstant Legendre coefficients plus the absolute value of their sum evaluated at the contact. The numerical bound concerns the saved finite polynomials.

There is also a finite-time necessary condition. Let the initial optical population be unperturbed, hold the interface at fixed coordinate latitude, and retain the same radial symmetry. Integrating the linear transport equation backward from the face at time $t$ gives

$$
 \frac{\delta I}{Z} =
 h(0,y_0)-h(0,1/2)
 +\int_0^t [\partial_b h(b,y_b)-\partial_b h(b,1/2)]\,db
$$

where $y_b$ is the reflected trajectory and the expression denotes the factor multiplying $Z$, including where $Z=0$. For initially uniform lapse, any compatible evolution must therefore satisfy

$$
 \int_0^t\sup_y|\partial_b(h(b,y)-h(b,1/2))|\,db
 \ \ge\ \frac{6w}{C}|\delta s(t)/s| .
$$

An initial angular imbalance would add its own transported moment and needs independent accounting. The inequality is local to linear evolution around the saved states. It does not prescribe the preparation of a new excitation.

## Results

| Setting | Flow | Required jump change | Supplied jump change | Upper bound on magnitude |
|---:|---:|---:|---:|---:|
| 4 | 3 | −2.290379 | +0.006904 | 0.08851 |
| 4 | 4 | −2.290380 | +0.006720 | 0.10799 |
| 16 | 1 | −0.565117 | +0.001558 | 0.01730 |
| 16 | 2 | −0.565117 | +0.001544 | 0.01712 |
| 16 | 3 | −0.565117 | +0.001532 | 0.01724 |
| 16 | 4 | −0.565117 | +0.001521 | 0.01760 |

The resting jumps agree within $3\times10^{-13}$. Raising the direction and flight integration orders from (56, 32) to (88, 48) changes the supplied jump by less than $5\times10^{-11}$. Switching from the earlier two-profile result to the saved four-profile result changes it by less than 0.00013. Both resolutions miss the sign. Tests differentiate the geometric expression and compare the pressure integral with a two-sided Fourier calculation retaining both odd terms and the shear.

The next coupled calculation must allow the angular geometry or the physical stress response to adjust and impose its independent equations. The test leaves open the other gravitational modes, charge binding on an evolving parent, and the local bending problem.
