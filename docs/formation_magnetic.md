# The first charge, magnetic and pressure changes from the same parent release

[Formation study](BHSM_FORMATION_FLOW.md) · [Parent mode](formation_gravity.md) · [Previous static probe](forward_spectra.md) · [Calculation](../src/bhsm/systems/formation_magnetic.py) · [Checks](../tests/test_systems_formation_magnetic.py)

**The returning parent can begin to redistribute an existing charged state and change its magnetic flux before its spatial scale has changed to second order.** In the gravitational comparison the initial disturbance is in the directions of the paths. The disturbance subsequently changes the clock rate relative to the spatial scale. A transverse gradient of that rate redirects the current. The electric and magnetic fields both respond. In one component of the radial pressure their contributions cancel exactly, leaving a term sensitive to the occupied spinor.

Use the five occupied states at trip 1431 as initial spinor and field data in the unit optical geometry. This is a test of the response to the gravity calculation, with the charge treated as a probe. The angular wave is applied before restricting the dynamics to the stored symmetry sector. We do not feed its gravitational recoil back into the radiation solution or identify the stationary reference metric with the full moving parent. The five restarts are unchanged.

## Where the timing comes from

Write $F=1+\epsilon h(t)Y$ for the optical lapse and $s=1+\epsilon u(t)Y$ for the spatial scale. Here $\delta$ means the coefficient of $\epsilon$. Use the two [gravitational modes](formation_gravity.md) with frequencies $\omega_i$, spatial ratios $q_i=-5/(13-\omega_i^2)$ and release slopes $s_i$,

$$
 h=\sum_i s_i\sin(\omega_i t)/\omega_i,\qquad
 u=\sum_i q_i s_i\sin(\omega_i t)/\omega_i .
$$

Each mode with unit initial lapse slope gives the same sine response below. Its spatial-scale term changes the initial proper magnetic field rate by $-2q_iY B$ and the proper pressure rate by $-4q_iY P$ in the conformal conventions of the [pressure calculation](circulation_stress.md). For the combined release $\sum s_i=1$ and $\sum q_i s_i=0$. This gives $h=t+O(t^3)$ and $u=-5t^3/6+O(t^5)$. No initial change of metric, spinor, field or directional stress was supplied. All results below concern initial derivatives. The tabulated second derivatives multiply $\epsilon t^2/2$ in a short-time expansion.

## Distinguish transport from a change of the occupied state

Take the radial frame **toward increasing** $y$, so $e_r=\partial_r=2xz\,\partial_y$, $x=\sqrt y$, $z=\sqrt{1-y}$. The angular axes are $e_1=x^{-1}\partial_\phi$ and $e_2=z^{-1}\partial_\psi$. The orientation is the one in [the stress calculation](circulation_stress.md). For a single angular direction use

$$
 Y=H(y)\cos\theta,\qquad \theta=m\phi+n\psi,\qquad
 d=(0,mH/x,nH/z),\qquad \nabla Y=e_r H_r\cos\theta-d\sin\theta.
$$

Subscript $r$ denotes differentiation along this unit radial direction. Let $\rho,J$ be the signed occupation density and orthonormal current of the [two columns](selection_radial.md) with $J$ measured before multiplication by the relative clock. Quantities with indices 1 and 2 in this note are orthonormal components.

The lapse multiplies the spatial charge flux in common time. Thus $\delta\partial_t(FJ)=YJ$ at release, while $\delta\dot J=0$. To obtain the first change in the spinor itself, use temporal gauge and the local Dirac operator $\mathcal H_A$ including the mass term at the initial metric. Write $\gamma_i$ for the spin Pauli matrix along $e_i$ and $\alpha_i=T\gamma_i$ with $T$ the mass-index diagonal sign. Differentiation of $F^{1/2}\mathcal H_A F^{1/2}$ gives

$$
 \delta\ddot\Psi=Y\dot\Psi-\tfrac12\alpha\cdot\nabla Y\,\Psi,\qquad
 \dot\Psi=-i\mathcal H_A\Psi .
$$

The common release has zero first spatial-scale derivative. For one separate unit-slope mode there is an additional $-i q_i Y\mu M\Psi$ in $\delta\ddot\Psi$, where $M$ is the off-diagonal mass matrix. That term is in cosine phase. The anticommutator $\{\alpha_i,\alpha_j\}=2\delta_{ij}$ gives for the combined release

$$
 \delta\ddot\rho=Y\dot\rho-J\cdot\nabla Y,\qquad
 \delta\ddot J=Y\dot J-\rho\nabla Y .
$$

The first equation is exactly $-\operatorname{div}(YJ)$ by unperturbed local continuity. Consequently

$$
 [\delta\ddot\rho]_{\sin\theta}=d\cdot J,\qquad
 [\delta\ddot J]_{\sin\theta}=\rho d .
$$

At the central tube $\rho=0$ but $d\cdot J$ can be nonzero. The already circulating current starts to change the density even where the intrinsic sine current derivative vanishes. Each angular integral of the induced charge is zero. A scalar relative clock gradient in an initially empty charge sector cannot supply charged matter by this mechanism.

## The magnetic change and its pressure

In optical fields with $\dot E=\operatorname{curl}B-\lambda J$ and $\dot B=-\operatorname{curl}E$, the initial lapse variation gives

$$
 \delta\ddot E=Y\dot E+\nabla Y\times B,\qquad
 \delta\ddot B=Y\dot B-\nabla Y\times E .
$$

Thus the sine terms are $-d\times B$ and $d\times E$. In particular $[\delta\ddot B_2]_{\sin\theta}=-d_1E_r$, $[\delta\ddot B_1]_{\sin\theta}=d_2E_r$. A rotation in the orientation of the perturbation changes which magnetic component responds. The field energy changes as well. Since $B_r=0$ initially, the sine derivative of $(|E|^2+|B|^2)/(2\lambda)$ is $2 E_r(d_2 B_1-d_1 B_2)/\lambda$. Exactly this term is removed in the radial Maxwell stress by the variation of $-(E_r^2+B_r^2)/\lambda$. The sine pressure from the field is therefore zero, although the magnetic change is nonzero.

For the matter stress write $\Pi_r=-i\partial_r+\gamma_r/2-A_r$ and $P_m=\operatorname{Re}\Psi^\dagger\alpha_r\Pi_r\Psi$, subtracting the vacancy everywhere. The signed transverse spin bilinears are $S_j=\sum_{\rm columns}\pm\Psi^\dagger\gamma_j\Psi$. For the sine derivative the change of spinor is $(d_1\alpha_1+d_2\alpha_2)\Psi/2$. Terms multiplying the radial derivative of the original spinor cancel by anticommutation. The radial derivatives of the frame, $\partial_r\gamma_1=\gamma_2$ and $\partial_r\gamma_2=-\gamma_1$, cancel the spin connection terms. Only derivatives of the tangential clock gradient remain.

For cosine phase the radial derivative of $Y\dot\Psi$ and the term $-H_r\alpha_r\Psi/2$ together give $-2H_r M_r$ with $M_r$ the radial momentum density. The gauge term $\delta\ddot A_r=-Y E_r$ belongs in the derivative of the mechanical momentum. The Maxwell part satisfies the same cosine identity with momentum $(E\times B)_r/\lambda$. Adding both contributions gives the radial **bulk** stress

$$
 \delta\ddot P_{rr}=
 (H\dot P_{rr}-2 H_r M_r)\cos\theta+
 \tfrac12[(d_1)_r S_2-(d_2)_r S_1]\sin\theta .
$$

All terms use the same initial matter and fields. Bulk stress is smooth across a mathematical cut, so this formula cannot by itself supply a restoring jump on an independent skin.

## Three spatial patterns at equal normalization

The modes use $z_1=x e^{i\phi}$ and $z_2=z e^{i\psi}$, with the same root mean square $1/\sqrt8$ for $Y$ on the unit sphere.

- The previous reference has $H=x(3y-2)$ and $(m,n)=(1,0)$.
- The twin combines $\operatorname{Re}(z_1^3+z_2^3)/\sqrt2$.
- The four-component pattern is $\operatorname{Re}(z_1^3+\sqrt3 z_1^2 z_2+\sqrt3 z_1 z_2^2+z_2^3)/2$.

The table gives root mean squares divided by the root mean square of $Y$, for the original 1431 data. Distinct angular modes add in quadrature. The first three columns keep the sine component, and pressure includes both quadratures. Units differ by column.

| Mode | Charge second derivative | Intrinsic angular current second derivative | Magnetic second derivative | Bulk radial pressure second derivative |
|---|---:|---:|---:|---:|
| Reference | 2.95854 | 7.47391 | 0.009764 | 101.996 |
| Twin | 9.43210 | 10.53320 | 0.011557 | 99.533 |
| Four components | 6.92357 | 9.09029 | 0.012243 | 84.841 |

For the four-component release at $y=1/2$, the following are signed Fourier coefficients including the actual angular weights, before any normalization by the wave norm. Each row multiplies the trigonometric functions of $m\phi+n\psi$.

| $(m,n)$ | Sine charge | Sine $B_2$ | Cosine pressure | Sine pressure |
|---|---:|---:|---:|---:|
| (3,0) | −0.02794 | +0.002166 | +1.76276 | +0.24933 |
| (2,1) | −0.04840 | +0.002501 | +3.05319 | +0.14395 |
| (1,2) | −0.04840 | +0.001250 | +3.05319 | −0.14395 |
| (0,3) | −0.02794 | 0 | +1.76276 | −0.24933 |

**A selection rule remains.** All modes in the twin and the four-component probes have $m+n=3$. They are invariant under simultaneous shifts of both angles by $2\pi/3$. In an equivariant evolution with otherwise symmetric initial observables and unique solutions, the invariant subspace contains only $m+n$ divisible by three. Neither first shape harmonic can arise directly from such a wave on that background. This allows a change of the force acting on a separately supplied first-harmonic disturbance. The actual parent may also supply angular information outside the symmetric comparison.

The calculation uses the initial polynomial spinors directly, retaining additional radial orders when differentiating products. The [tests](../tests/test_systems_formation_magnetic.py) differentiate the two-column stress with independent spin matrices at three latitudes for all five angular directions. They also verify the existing pressure at rest on the slice, the electric and magnetic stress cancellation and the reference response normalization. The record includes all four saved disturbances and the central, quarter, half and outer occupation latitudes. No occupied trajectory, matter formation or closed gravitational response has been recomputed or claimed.
