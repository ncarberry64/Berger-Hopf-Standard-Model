# Which part of the moving contact reaches the charge?

[Particle identity](BHSM_PARTICLE_IDENTITY.md) · [Material equations](preparation_dynamics.md) · [Angular vertex](directional_flow_equations.md) · [Calculation](../src/bhsm/systems/identity_angular.py) · [Tests](../tests/test_systems_identity_angular.py)

**The returning rays and the surface receive opposite impulses. Their immediate changes to the angular shift cancel.** The rays then travel and the surface flexes. Their delayed response can change the current between the two solid tori. In the saved equations it cannot concentrate charge at a particular longitude.

## Follow the recorded impulse

Use the [saved return law](../src/bhsm/systems/preparation_history.py) on the occupied branch. The incident mismatch is $g=$ previous departure at the start of the stored trip minus angular memory minus $Uv$. Write $h=2\varepsilon g/T$, $J=Qh$, where $Q$ is the face Gram matrix. The angular part of the sky moment $\ell$ receives $-J$ in its time derivative. The relative surface velocity $v$ receives $U^T J/I$ with surface inertia $I$. With $K$ the angular embedding, $C$ the restriction to material modes and $A=\operatorname{diag}(a)/\mathrm{unit}$, the shift contains $A(K^T\ell+I C^T v)$. The full shift also contains the charged moment and the other sky.

Keep every driver in the equations. For a fixed history, variation of constants separates the contribution of the contact term to the shift into $\int_{t_0}^t B(t-s)h(s)\,ds$ with

$$
 B(\tau)=A\left[-K^T e^{-R\tau}+C^T\cos(\sqrt D\,\tau)U^T\right]Q .
$$

Here $R$ translates flight age and $D$ is the diagonal squared-frequency matrix of the material displacement. The other terms include initial data, the constrained shift acting back on the sky and displacement, and the changing charged moment. The kernel isolates one term of this exact decomposition. It does not solve the closed evolution alone.

The construction $UC=K$ cancels $B(0)$ for **every** incident profile. The first two lag derivatives are

$$
 B'(0)=AK^TRQ,\qquad
 B''(0)=-A(K^TR^2+C^T D U^T)Q .
$$

The material load is $Lh=U^TQh$. Under reversal of radial ray direction at fixed latitude, the flight sine columns change sign, while the constant and cosine columns stay fixed. This follows directly from [the ray latitude](../src/bhsm/systems/recirc_loop.py) with the sign of its sine coefficient reversed. The crossing measure is invariant. Thus $Q$ respects the two subspaces, $R$ exchanges them, and $U,K$ have only even columns in this decomposition. The load and $B''(0)h$ stay fixed while $B'(0)h$ reverses. Even the mismatch loss, proportional to $h^TQh$, stays fixed.

The [meridian work](sm_surface_arc.md#what-the-meridian-can-supply) uses $Lh$ and the meridian position. It cannot determine $B'(0)h$. At degree seven the load has rank 8 and stacking $B'(0)$ beneath it gives rank 15. The saved **full trace** resolves the seven extra directions. The reflection tests the information in a single cut and makes no claim that the reflected cut is a second prepared history.

The visible component $h_\parallel=6U Lh$ has exactly the same load since $U^TQU=1/6$ times the identity. It contributes zero to the first derivative. Its second derivative map has rank seven. Thus the visible part is delayed, even though it couples to all seven retained shifts. Radial ray reversal here is distinct from the spatial azimuth of the charge.

## Read the two currents before projecting

For any of these shift vectors set $F=\sum_j\omega_j F_j$, $G(y)=-F(1-y)$ as in the [rotation vertex](directional_flow_equations.md#differential-rotation-from-local-angular-momentum). For each mass column of the upper and lower amplitudes $u,d$, the induced tangent is

$$
 \delta\binom{u}{d}
 =-i\begin{pmatrix}a_0+b & c\\ c & a_0-b\end{pmatrix}\binom{u}{d},
 \quad b=\tfrac12 y(1-y)(F'-G'),\quad
 c=\tfrac12\sqrt{y(1-y)}[yF'+(1-y)G'] .
$$

The common real $a_0$ includes the Gauss improvement. Local Hermiticity gives $\delta(|u|^2+|d|^2)=0$ separately at every latitude, also for the reflected occupation. Yet the [reference crossing current](../src/bhsm/systems/loop_launch.py) including the reflected occupation at $y=1/2$ is $J_0=4\operatorname{Im}(u^\dagger Z_m d)$ with $Z_m=\operatorname{diag}(1,-1)$. Since $b=0$ and $c=F'/4$ there,

$$
 \delta J_0=-F'(1/2)(u^\dagger Z_m u-d^\dagger Z_m d).
$$

This is a route to a later change of enclosed charge. The transverse Maxwell drive changes as well through the same angular vertex. A moving surface, strain and other drivers enter the full flux separately.

## Read the saved cuts

The entries are sensitivities of the reference current rate to the indicated lag derivatives applied to the actual mismatch. Different rows carry different powers of lag. They cannot be added as instantaneous currents. The second derivative of the kernel alone omits time derivatives of the driving history.

| Cut | Shift input | Shift norm | Local $\delta J_0$ | Stored order 10 $\delta J_0$ | Order 10 spurious direct charge rate |
|---|---|---:|---:|---:|---:|
| 1174 | $B'h$ | 1.774e−5 | +6.353e−6 | +6.215e−6 | −3.343e−9 |
| 1174 | $B''h$ | 5.131e−5 | −4.516e−5 | −4.921e−5 | −6.826e−8 |
| 1174 | $B''h_\parallel$ | 5.761e−5 | −3.711e−5 | −4.112e−5 | −6.451e−8 |
| 1430 | $B'h$ | 7.773e−6 | +1.777e−6 | +1.637e−6 | −2.166e−9 |
| 1430 | $B''h$ | 8.610e−5 | +1.656e−5 | +7.614e−6 | +5.058e−7 |
| 1430 | $B''h_\parallel$ | 1.000e−4 | +1.783e−5 | +8.393e−6 | +6.262e−7 |

All four existing disturbance cases retain the corresponding signs at each cut. The last column arises because projection of the angular product into the radial basis need not commute with a spatial cut. A separate test resolves the product of the order 10 column and the fixed scalar and angular fields through order 35. This recovers the local current response and removes the spurious direct charge term to $10^{-13}$ for all six tabulated directions, without evolving any field. The roughly 53% discrepancy in the final visible current sensitivity cautions against using the stored order alone for local flux.

## What still blocks localization

The feedback passes through latitude-dependent shifts and the same fixed phase sectors in both occupations. Every retained density and density variation is independent of the spatial longitude $\phi$. The first spatial Fourier coefficient therefore vanishes even after this delayed transfer. For any moving meridian $\Phi(y,t)$ each centered half $|\phi-\Phi|<\pi/2$ also takes precisely half the charge at every latitude. Changing its angle adds equal and opposite edge terms. This obstruction holds for the full reduced equations, including the other drivers, at all times in their domain. The measured odd **ray** input restores no missing odd **spatial** degree of freedom.

A longitude-localized interpretation needs an angularly resolved interaction derived before averaging over the parent surface, with both occupations, recoil, field response and moving flux retained. An imposed density pattern would bypass that test. The calculation uses the two saved cuts only and makes no inference of stability or capture.
