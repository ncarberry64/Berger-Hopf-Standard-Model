# Can a change of directions generate tidal gravity?

[Formation study](BHSM_FORMATION_FLOW.md) · [Earlier static test](forward_spectra.md) · [Calculation](../src/bhsm/systems/formation_gravity.py) · [Checks](../tests/test_systems_formation_gravity.py)

**Two skies can start with identical energy, momentum, pressure, spatial geometry and curvature. One remains uniform. The other develops tidal curvature, energy flow and density contrast, in that order.** The difference is a third angular harmonic in the initial distribution of directions. On the uniform radiation comparison its subsequent motion supplies the gravitational source required by every component of the linear Einstein equations. The input has a sign, angular pattern and amplitude that the undisturbed state alone cannot choose.

The [static test](forward_spectra.md#what-gravity-requires-of-the-same-wave) found a density shortfall of 60% for the first relative clock wave, with missing directional stress. Here the rays evolve while the clock and spatial geometry change. The resulting time-dependent wave has its own source requirements. This solves a different initial value problem and leaves the static obstruction intact. The wave is a scalar perturbation of matter and geometry. The calculation assumes no propagating vacuum tensor wave.

## Conventions and the angular data

Use the same unit optical sphere, $\gamma\rho_0=3/2$, $\Lambda L^2=3/2$, zero shift and forward reference time $t$. Keep terms linear in a small signed amplitude $\epsilon$ in

$$
 ds^2=e^{2\epsilon u(t)H(X)}
       [-(1+\epsilon h(t)H(X))^2dt^2+d\Omega_3^2].
$$

Here $h$ is the relative clock coefficient, $u$ the spatial coefficient and $u+h$ the physical lapse coefficient. The shape $H$ is a scalar harmonic of degree three on the unit three-sphere, with $\Delta H=-15H$. The angular degree in **position** is distinct from the angular order in **direction at a point**. We check four position shapes, normalized by $\langle H^2\rangle_{S^3}=1/8$.

- The [earlier clock profile](forward_spectra.md#six-tests-on-the-saved-state) is $H=\sqrt y(3y-2)\cos\phi$ where $y=|z_1|^2$ and $\phi=\arg z_1$.
- The pair $H_*=\operatorname{Re}(z_1^3+z_2^3)/\sqrt2$ uses both circles.
- The four equal-power components of $H_+=\operatorname{Re}(z_1^3+\sqrt3 z_1^2z_2+\sqrt3 z_1z_2^2+z_2^3)/2$ use the highest common Hopf phase.
- A mixed real harmonic tests the result away from these preferred directions.

Each is the restriction of a homogeneous trace-free cubic in $\mathbb R^4$. The linear response below is independent of that choice, including whether it gives a favorable pressure response on a particular tube.

Use the [collisionless optical equation](selection_rays.md#an-imposed-change-the-rays-can-feel) with the uniform initial sky. Write $3/2+\epsilon f(t,X,V)$ for its optical intensity times $\gamma$ with the local angular measure $d\Omega_V/(4\pi)$. The proper perturbation in these units is $f-6uH$ from the inverse fourth power of the spatial factor. Along a reference great circle with generator $D$,

$$
 X(s)=X\cos s+V\sin s,\qquad
 (\partial_t+D)f=-6h\,DH .
$$

The source is the angularly uniform specialization of the existing Hamiltonian response. It includes recoil from the relative clock gradient. A common conformal rescaling leaves the optical trajectories unchanged. No additional force or incoming illumination has been specified.

## Four amplitudes suffice for this disturbance

Restrict the cubic to a great circle. Its only frequencies are 1 and 3. Define

$$
 H_1=(D^2+9)H/8,\qquad H_3=-(D^2+1)H/8,\qquad D^2H_j=-j^2 H_j .
$$

A closed real subspace is $f=\sum_{j=1,3}(a_j H_j+b_j DH_j)$. The transport equation gives

$$
 \dot a_j=j^2 b_j,\qquad \dot b_j=-a_j-6h .
$$

To read its stress, let $Q=(\nabla\nabla H)^{\rm TF}=\nabla\nabla H+5Hg$ in the unit spatial metric. Average using the second and fourth directional moments $\langle V_iV_j\rangle=g_{ij}/3$ and $\langle V_iV_jV_kV_l\rangle=(g_{ij}g_{kl}+g_{ik}g_{jl}+g_{il}g_{jk})/15$. Since $D^2H=V^iV^j\nabla_i\nabla_j H$,

$$
 \langle H_j\rangle=H/2,\qquad
 \langle V DH_j\rangle=j^2\nabla H/30,\qquad
 \langle (VV)^{\rm TF}H_{1,3}\rangle=\pm Q/60 .
$$

For the middle identity take the divergence of the flux, giving $-j^2 H/2$ by transport. The contracted derivatives are longitudinal by the constant curvature and scalar harmonic form. Odd moments of the even part vanish.

## Check all of the gravitational source

Write $E,J,S$ for perturbations of the orthonormal density, contravariant energy flux and spatial stress, all multiplied by $\gamma$. The equations require

$$
 E=24uH,\qquad J=2\dot u\nabla H,\qquad
 S=8uHg-(2u+h)Q,\qquad
 \ddot u+13u+5h=0 .
$$

In the Hamiltonian constraint the squared extrinsic curvature is second order. The mixed Ricci component is $-2\dot u\nabla H$ in covariant time-space indices, accounting for the positive flux sign above. The trace-free spatial equation is the same Hessian variation as in the static comparison. Time derivatives enter the scalar curvature through $6\ddot uH$. The trace of matter vanishes, so the scalar curvature variation $[6\ddot u+78u+30h]H$ must vanish too.

Matching the density and angular stress fixes both metric coefficients,

$$
 u=(a_1+a_3)/60,\qquad h=-(3a_1+a_3)/60 .
$$

Then the transport equations give the momentum constraint and scalar curvature equation identically. In particular $\delta R_{\hat0\hat0}=[-15(u+h)-3\ddot u]H=24uH$. The electric Weyl tensor changes by

$$
 \delta C_{\hat0 i\hat0 j}=(u+h)Q_{ij}+\tfrac12 S^{\rm TF}_{ij}
                       =\tfrac12 h Q_{ij}.
$$

This is a tidal signal independent of infinitesimal coordinate changes because the background Weyl tensor vanishes. Its name refers to the tidal part of spacetime curvature. It is distinct from the Maxwell electric field.

## Two frequencies and a release with no initial field change

Eliminating $h$ gives

$$
 \binom{\ddot a_1}{\ddot a_3}+
 \frac1{10}\begin{pmatrix}7&-1\\-27&81\end{pmatrix}
 \binom{a_1}{a_3}=0,\qquad
 5\omega^4-44\omega^2+27=0 .
$$

Thus $\omega_\pm^2=(22\pm\sqrt{349})/5$. Write $U_\pm=-5/(13-\omega_\pm^2)$ for the ratios $u/h$. In either mode the corresponding angular response is

$$
 a_j=-6 j^2 h/(j^2-\omega_\pm^2),\qquad
 b_j=-6\dot h/(j^2-\omega_\pm^2) .
$$

| Branch | Frequency | Spatial change per $h$ | Clock change per $h$ | Energy coefficient per $h$ | Directional stress per $h$ |
|---|---:|---:|---:|---:|---:|
| Slow | 0.814673 | −0.405308 | +0.594692 | −9.72738 | −0.189385 |
| Fast | 2.852421 | −1.028026 | −0.028026 | −24.67262 | +1.056051 |

In the fast branch positive $hH$ reduces both local scale and clock rate. The sign relation reverses in the slow branch. Both branches describe oscillations with a forward clock at small amplitude.

At $t=0$ take the optical angular perturbation

$$
 f_0=-30 DH_1+\tfrac{10}{3}DH_3=-5DH(X,V)-25H(V).
$$

Here $H(V)$ evaluates the same homogeneous polynomial on the ambient unit velocity. The second equality follows by expanding $H(X\cos s+V\sin s)$ in sines and cosines. This odd cubic has zero first moment by the $1:9$ flux weights, leaving pure third angular order on the local sky. It has zero density and stress. The measured metric, its spatial extrinsic curvature and the initial tidal variation all agree with the uniform solution. We chose the normalization so that $\dot h(0)=1$ per unit input. There is no imposed clock pulse.

With $s_-=-U_+/(U_--U_+)$ and $s_+=U_-/(U_--U_+)$,

$$
 h(t)=\sum_{\pm}s_\pm\frac{\sin(\omega_\pm t)}{\omega_\pm},\qquad
 u(t)=\sum_{\pm}U_\pm s_\pm\frac{\sin(\omega_\pm t)}{\omega_\pm}.
$$

The initial slopes $s_-\simeq1.65087$ and $s_+\simeq-0.65087$ cancel in $\dot u$ but add in $\dot h$. The order of appearance follows directly,

$$
 h=t+O(t^3),\qquad u=-5t^3/6+O(t^5),\qquad
 S^{\rm TF}=-tQ+O(t^3),\qquad
 J=-5t^2\nabla H+O(t^4),\qquad E=-20t^3H+O(t^5).
$$

The sky first changes angular stress. The resulting tidal curvature can act before a density measurement detects compression. Reversing $f_0$ reverses every first-order signal. With a fully uniform initial sky the unique solution in this sector is zero.

## Boundedness and verification

With $c=(a_1,a_3,b_1,b_3)$ the equations conserve $c^T M c$ for

$$
 M=\begin{pmatrix}
 18.9&-2.7&0&0\\-2.7&8.1&0&0\\
 0&0&27&0\\0&0&0&81
 \end{pmatrix}>\operatorname{diag}(7,7,7,63) .
$$

The value is 25200 for the normalized release. This is a linear invariant, with no mass interpretation. Orthogonality of the two frequencies **along each unperturbed orbit** gives $\sum_j[H_j^2+(DH_j/j)^2]\le 2\max|H|^2$. Hence $|f|\le\sqrt{7200}\max|H|$. A sufficiently small amplitude preserves positive optical intensity throughout the linear response. This proves boundedness on this four-dimensional subspace. It supplies neither damping nor nonlinear stability.

The [tests](../tests/test_systems_formation_gravity.py) extract both frequencies directly from sampled great circles and integrate the characteristic source along a ray. They also differentiate the metric connection in a spacetime chart, independently compute all Einstein components and tidal curvature, and compare them with the angular moments. The numerical checks use four harmonic shapes, including $H_+$, and require no repeated orbital evolution of the electron. The pressure background and the saved moving electron remain different comparisons. Initial direction selection, interactions, the charged field's gravitational reaction and any physical coupling to the proposed flow of time remain open.
