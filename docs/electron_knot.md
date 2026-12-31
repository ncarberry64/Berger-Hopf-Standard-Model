# Relative winding and electric flux on the moving charge zero

[System](BHSM_SYSTEM.md) · [Stationary occupations](circulation_moving.md) · [Saved motion](deformation_solve.md) · [Calculation](../src/bhsm/systems/electron_knot.py) · [Checks](../tests/test_systems_electron_knot.py)

**A linked pattern and an electric field crossing the charge zero survive a small bend of this smooth state.** The length of the bend still grows in the [existing calculation](BHSM_DEFORMATION.md). Retaining these two features permits changes of size and shape.

## A map defined by this same charged pair

Use the added Dirac column $u$ and the subtracted reference column $v$ in the optical rest frame. Both solve the same charged equations. The vacancy sign enters the density subtraction. The [mass matrix](shape_trace.md) $M$ swaps the two mass components in each spin row. Use the two matrix elements

$$
 \rho=u^\dagger u-v^\dagger v,\qquad F=2u^\dagger Mv,
 \qquad N=(\Re F,\Im F,\rho).
$$

This diagnostic pairs the existing charge contrast with the [transition probed by a scale variation](capture_transition.md). It inserts no coherent transition into the occupied density or stress. Common electromagnetic phases and changes of spatial spin frame cancel since $M$ acts on the other index. Independent constant column phases rotate the first two components together. Proper densities multiply all three by the same positive factor. These statements use the specified pair, mass operator and slice. A different reference or changing the physical probe can change the map. In particular the individual spinors vanish on opposite axes in the stationary comparison. Assigning a winding to each normalized column on the whole sphere would fail there.

For a homotopy reference take $z_1=\sqrt y\, e^{i\phi}$, $z_2=\sqrt{1-y}\,e^{i\psi}$ and choose the first upper spin and mass entry $\xi$. Put $u_0=\sqrt 6 z_1^5\xi$, $v_0=\sqrt6 z_2^5 M\xi$. This reference is only a comparison of maps. It gives

$$
 F_0=12\bar z_1^5 z_2^5,\quad \rho_0=6(y^5-(1-y)^5),\quad
 |N_0|=6(y^5+(1-y)^5)\ge 3/8 .
$$

The unit vector $N_0/|N_0|$ is the ordinary Hopf projection after normalizing $(z_1^5,z_2^5)$. The latter map of the three-sphere has degree 25. The new latitude $y^5/(y^5+(1-y)^5)$ increases strictly, and each angle wraps five times. A generic direction in the target two-sphere picks five common-phase circles. Each of them links each of the five circles for a second generic direction once with the same orientation. The absolute Hopf invariant is therefore 25. The [spatial power five](BHSM_BERGER_HOPF.md) is an input. This integer describes the relative map. It neither selects that power nor gives an electron charge, spin, count of particles or geometry inside the core.

## A uniform comparison across the stored perturbation

Use the complete first and second orders of the [saved deformation](../artifacts/systems/deformation.json) on both axes, with instantaneous amplitude $|a|\le0.010$ in the normalization of its largest first-order charged coefficient. Form the bilinears **after** summing these spinor terms. This evaluates a polynomial snapshot exactly as specified, including products of retained terms. The partial third-order packet lacks other harmonics. No estimate of the true evolution's higher orders is implied.

Let $U=(u,v)$, $U_0=(u_0,v_0)$, $B=|U_0|$. Bound $|U-U_0|$ by $e$. For every real unit vector $t$, $t\cdot N$ is a Hermitian quadratic form of norm one, since $M^2=1$ gives the three anticommuting Pauli blocks. Thus the straight interpolation from $U_0$ to $U$ satisfies

$$
 |N-N_0|\le (2B+e)e.
$$

For the numerical coefficient estimates $e<0.130$. Using $B\ge\sqrt{3/8}$ in $B^2-2Be-e^2$ leaves $|N|>0.199$ throughout the interpolation. The unit map therefore retains the same linking under these bounds. The sufficient condition for the linking alone is $e<(\sqrt 2-1)\sqrt{3/8}$. At the measured bound $e\simeq0.12948$, a further uniform spinor error below 0.124 in the same frame would still pass that test. No such remainder bound has been established. Preserving the gradient and electric flux also requires separate derivative and field bounds.

**How the estimates are computed.** Expand each spin row of relative sector $(m,n)$ in the [normalized scalar Jacobi basis](selection_modes.md) with its actual phase indices. A normalized scalar harmonic of degree $d$ on the unit three-sphere with unit total measure is bounded by $d+1$. The sum of squared moduli over its full eigenspace is constant by rotations and integrates to $(d+1)^2$. Differentiating along any unit great circle costs at most a further $d$ by the Bernstein inequality for trigonometric polynomials. Sum absolute coefficient norms with these weights within a row, combine orthogonal rows in quadrature and add sectors by the triangle inequality. For angular density derivatives factor out the common background phase of each row first, so only $|m|$ or $|n|$ is needed.

The three electric displacement components use the same radial bound with just their polar parities. For $(D_r,D_\phi,D_\psi)$ use $(m+1,n+1),(m+1,n),(m,n+1)$ modulo two. Each radial polynomial with those endpoint powers is bounded by assigning the corresponding auxiliary phase and using the same scalar estimate. This does not change its radial values. The original 112 nodes integrate products of the retained polynomial rows. The largest saved second-order spin row uses at most 31 radial modes. The static electric potential uses 31, and the deformed Maxwell rows use orders 16 and 24 before the polar factors. Projections onto 40 and 48 terms reproduce the data to better than $2\times10^{-9}$ at the nodes and change the coefficient bounds by less than $10^{-6}$. These are floating point checks of analytic estimates, with no rounding certificate.

## One zero and electric flux across it

Choose the test band $l=0.44\le y\le h=0.56$. Its width gives room to check the estimates. It fixes no particle radius. Set $b=B(h)$ and $E=(2b+e)e$. Within the band $B\le b$, hence $|F|\ge12(lh)^{5/2}-E>0.175$. The phase of $F$ winds $(-5,5)$ on the two coordinate loops of any graph in this band. Outside, $|\rho_0|/B^2$ and $B$ increase toward each pole. The relative error $(2B+e)e/B^2$ decreases. Thus $|\rho|\ge6(h^5-l^5)-E>0.045$ with the original signs.

Write $r=\arcsin\sqrt y$, and let $e_r,e_\phi,e_\psi$ bound the derivatives of the stripped error. In the band, $|\partial_r U_0|\le5\sqrt{12h^5}$ and $\partial_r\rho_0\ge7.5\sqrt{lh}$. Therefore

$$
 \partial_r\rho\ge7.5\sqrt{lh}
 -2[5\sqrt{12h^5}e+(b+e)e_r]>1.46,\qquad
 |\partial_i\rho|\le 2(b+e)e_i\quad(i=\phi,\psi).
$$

There is exactly one regular signed zero for every pair of angles. The [canonical displacement](deformation_maxwell.md) has stationary radial component $-0.00306725$ at the center. Its stationary radial derivative is bounded in magnitude by 0.02916. Allow the full band distance $\arcsin(0.12)/2$ and subtract both orders of electric perturbations. This leaves $-D_r>0.00100$. With transverse bounds $d_\phi,d_\psi$ and the positive slope bound $g$ above, the same data give

$$
 -D\cdot\nabla\rho \ge (-D_r)g-
 2(b+e)(d_\phi e_\phi+d_\psi e_\psi)/\sqrt l > 0.00144 .
$$

The product denotes the canonical flux contracted with the charge gradient in the reference frame. The conversion to proper variables at a zero preserves its sign. Reversing physical charge and displacement together does too. This tests a nonzero electric flux across the moving charge contour. It introduces no separate wall. Identifying that contour with the compressed spacetime region or this relative map with Carberry’s electromagnetic seed requires further physical evidence.
