# What can the moving parent actually prepare?

[Formation study](BHSM_FORMATION_FLOW.md) · [Pressure targets](forward_tube.md) · [Calculation](../src/bhsm/systems/formation_contact.py) · [Checks](../tests/test_systems_formation_contact.py)

**A meridian that preserves the second angular momentum cannot prepare a pure positive quadratic preference from either launch tested here.** If the fourth directional harmonic is also allowed, the two coefficients must have opposite signs for a positive quadratic preference. That is the sign which helps both first shape modes of the central tube. There is a finite upper limit to the improvement. These bounds require a cyclic second angle $\psi$ throughout the process. A time-dependent geometry varying in both angles can exchange the second momentum and falls outside the bounds.

## Read the stored motion first

Use $X=p_\phi/E$, $Y=p_\psi/E$, $A=X^2+Y^2$ and $H_4=[P_4(X+Y)+P_4(X-Y)]/2$ as in the [previous shape response](forward_tube.md#an-exact-ambiguity-in-the-gravitational-source). The proposed preference is the coefficient of $A$. The degree-two material displacement is a separate variable. Keep the outer meridian distinct from the candidate electron tube.

In the [retained transport](preparation_dynamics.md) the two angular disturbances are odd in one label, and the shear is odd in both. All are orthogonal to $A$ and $H_4$. The remaining diagonal intensity evolves by an age derivative and transmits across the cut. Its average on every orbit is constant. The rigid launch and the [matched release](../src/bhsm/systems/cycle_beat.py) both start with zero diagonal perturbation. Neither the nonlinear charged column nor the subsequent strain history can change that fact in the linear transport equations. A nonzero instantaneous strain can still redistribute the intensity along a path.

The normalized degree-zero diagonal ray symbol is $\sqrt2(1-3A)$. Its average against $D_2 A$ is $-2\sqrt2 D_2/15$. The full optical intensity change in the stored equations is the normalized sky change times $\sqrt Z$, $Z=4C$. An added conserved $H_4$ is invisible to the stress at every point, and does not enter the two angular or shear jumps. The stored variables cannot infer a physical population outside the retained expansion.

At 1431 both diagonal orbit-mean moment rows are zero in all five states. The corresponding maximum departure coefficient over all saved trace samples is below $3\times10^{-18}$. Reconstruct the next incident angular trace from the first saved departure minus current memory. If $g$ is its difference from the moving material profile $Uv$, the momentum jump is $J=2\epsilon Qg/T$ with the stored Gram matrix $Q$, $\epsilon=1/4$, $T=2\pi$. The original arm gives

| Instantaneous contact quantity | Optical value |
|---|---:|
| Rigid torque $\sqrt Z(U^TJ)_0$ | +0.02575726 |
| Relative mechanical power $v^TU^TJ$ | −0.000028789 |
| Angular mixing cost $(1-\epsilon)g^TJ$ | 0.000103888 |
| Shear mixing cost | 0.00000047835 |

The angular power plus cost equals the loss from the incident angular perturbation on that encounter. The shear cost uses its own odd jump. This check reads the current cut and saved departures. No previous flight is integrated.

## An endpoint bound beyond the retained linear sky

Keep the [finite orbit assumptions](preparation_orbits.md). Paths are complete and collisionless between reciprocal elastic splits. Their Hamiltonian is homogeneous of degree one in momentum. Geometry and contact preserve $p_\psi$. Mixing probabilities are independent of the overall energy scale. The two endpoints use the same unit optical geometry. The face may move and the geometry may do work. A supplied population, absorption or exchange of $p_\psi$ would require new accounts.

Use the positive launch control $I_0=C+bY-dX$ with $C=144\pi^2$, $b=30$. The older rigid release has $d=30$. The matched one shares the first angular inventory with a layer of inertia $1/48$, giving $d=5/(1/6+1/48)=80/3$. These are finite completions with no added even component. The linear launch by itself does not require that particular completion.

On a smooth leg let $\alpha=E'/E$. Liouville volume $E^2\,dE\,d\mu$ and occupation transport give $d\mu'=\alpha^{-3}d\mu$ and $I'=\alpha^4 I$. Since $Y'=Y/\alpha$, the variables

$$
 W=|Y|^4 I,\qquad d\nu=|Y|^{-3}d\mu
$$

are both invariant on each leg. At an elastic split choose energy in the face rest frame. The paired directions have the same $p_\psi$, energy and crossing measure there. They mix their two $W$ values by the same doubly stochastic matrix as the intensities. Consequently the maximum cannot rise in either sign of $Y$, the integral of $W$ against $d\nu$ is conserved, and for each $a>0$ convexity gives

$$
 \int |Y|^{-3}[W-Ca^4]_+\,d\mu
 \ \le\ \int |Y|^{-3}[W_0-Ca^4]_+\,d\mu .
$$

There is no singular contribution at $Y=0$ because the integrand is bounded above by $|Y|I$. The linear conserved integral is precisely the unsigned second angular inventory $\int|Y|I\,d\mu=C/3$.

At the endpoints the marginal measure is $dX\,dY/2$ on $|X|+|Y|\le1$. Suppose the conditional average over phases and both signs has the two-term form $G=I_*+D_2 A+h H_4$, with $D_2\ge0$. The moments $\int |Y| A=2/15$ and $\int |Y| H_4=0$ force $I_*=C-2D_2/5$. The conserved sign maxima are bounded by $C\pm b$ since $d\le b<C/2$. In particular, the largest possible value at fixed $y=|Y|$ is bounded by $y^4[C\pm by+d(1-y)]$, increasing to $C\pm b$. Taking $y\to1$ and averaging the two signs yields

$$
 G(0,1)=C+3D_2/5+h\le C,\qquad h\le-3D_2/5 .
$$

Thus changing the isotropic level to compensate the conserved inventory cannot by itself allow a positive $D_2$. This is a necessary condition on this two-term sign average. It allows arbitrary odd sectors subject to the stated constraints.

## How much can be redirected?

Use the tangent lower bound for the final positive part, taking the indicator of $|Y|>a$ at the uniform background $C$. Subtract its uniform value. Integrating the two polynomials over the diamond gives

$$
 U(a)D_2+V(a)h\le S(a),\qquad
 U=\frac{a^2(1-a)^2(8a+1)}{15},\quad
 V=\frac{a^3(1-a)^2(3a-2)(4a-1)}{3}.
$$

Here $S$ is the excess of the initial positive-part integral over the uniform one. Pairing the two signs of $Y$ and reflecting $X$ gives, with $y=|Y|$ in this calculation,

$$
 S=\frac12\int_0^1 y\,dy\int_{y-1}^{1-y}
 [|by-dX|-C|1-(a/y)^4|]_+\,dX .
$$

Choose $a=7/16$ as an exploratory witness where $U>0,V<0$ and both desired changes cost budget. The bound is valid separately at every threshold. No optimum over thresholds is claimed. For an analytic ceiling put $p=b/C$, $y_\pm=a(1\mp p)^{-1/4}$, $B=d+(b-d)y_+$, $D=[d-(b+d)y_-]_+$. The integrand vanishes outside $[y_-,y_+]$. Inside, bound the range of $by-dX$ by $[-D,B]$. Change variables to $t=C[1-(a/y)^4]$ so $y\,dy=a^2(1-t/C)^{-3/2}dt/(4C)$. Pair $t$ and $-t$, bound the even weight by its endpoint maximum and integrate the triangles. This gives

$$
 S\le S_*=\frac{a^2(B^3+D^3)}{24dC}
 \frac{(1+p)^{-3/2}+(1-p)^{-3/2}}{2}.
$$

The sign condition gives $D_2\le S_* /(U-3V/5)$ and $-h\le S_* /(-V)$. If the endpoint is a stationary sky for the [two-sided tube comparison](forward_tube.md), the aligned first-mode pressure slope is linear in these same two weights. At its central latitude the quadratic slope coefficient is at most $8/15$ by substituting $S_{\rm span}\le(1+\mu^2)/2$ in the earlier integral. For $-h$ the corresponding coefficient is below 0.41973 by the previous analytic bound. Multiply $S_*$ by the larger of $(8/15)/U$ and $0.41973/(-V)$ to bound the restoring contribution without spending the same budget twice.

| Launch | Numerical $S$ | Upper estimate $S_*$ | Upper $D_2$ | Upper $-h$ | Upper aligned shape slope |
|---|---:|---:|---:|---:|---:|
| Matched | 0.00468333 | 0.00469108 | 0.22445 | 1.03011 | 0.433 |
| Rigid | 0.00506068 | 0.00506561 | 0.24237 | 1.11235 | 0.467 |

The matched central tube needs $\sigma/L<0.217$ to exceed its bare requirement $2\sigma/L$ using this contribution alone. Using the previous numerical slope coefficients gives an upper estimate 0.384 for the matched slope. These inequalities provide no lower bound on what actually arrives, no physical tension and no proof of stability. A nonstationary endpoint, additional even harmonics or a geometry exchanging momentum along both angles changes the test.

## A way to distinguish the two weights at the face

At fixed incidence vary the relative angular velocity of a resting meridian. The [reflection law](boundary_drag.md#incidence-and-reaction) gives the torque derivative per latitude $r^2$ as $-2\epsilon r\langle |s|I\rangle/\pi$ with $s$ the direction cosine along the first angle. Use the part averaged over both angular signs. Since $\int_0^1 s P_4(s)\,ds=-1/48$, the angular average is

$$
 \langle|s|G\rangle=C/2+(5r^2-3)D_2/40-P_4(r)h/48.
$$

For a uniform rotation the two new terms each integrate to zero against $2r^2\,dr$. The total rigid drag thus misses both changes. Resolve the reaction in the [layer basis](preparation_skin.md) $e(r^2)$ and use the saved material velocity coefficients $v$ as a test direction. Each weight $f$ multiplying $D_2$ or $h$ contributes

$$
 \delta\mathcal T_f=-\frac{2\epsilon}{\pi\sqrt Z}
 \left[\int_0^1 2r^2 f\,ee^T\,dr\right]v,\qquad
 \delta\mathcal P_f=v^T\delta\mathcal T_f/\sqrt Z .
$$

These are the linear torque and quadratic power coefficients when motion is scaled from rest. The uniform term reproduces the stored damping matrix. On the original 1431 velocity profile the two torque columns have singular values $1.589\times10^{-5}$ and $2.276\times10^{-6}$ and the power coefficients are $-3.617\times10^{-8}$ and $+7.903\times10^{-9}$. All four comparison profiles retain rank two. This diagnostic holds the incoming angular distribution fixed and assumes that its other components are separated. A changed background would require changing the scattering and transport derivatives consistently. These sensitivities have not been inserted into the archived dynamics.
