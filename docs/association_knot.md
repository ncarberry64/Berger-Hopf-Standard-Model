# Does a growing bend undo the relative winding?

[Original map](electron_knot.md) · [Moving modes](BHSM_RECIPROCAL_FLOW.md) · [Bounds](../src/bhsm/systems/association_knot.py) · [Checks](../tests/test_systems_association_knot.py)

**Both bends can grow while the relative winding, the signed zero and the electric flux survive.** These observables concern the two charged columns. They give no label to the passing paths, so their survival alone cannot show that the same portion of the flow accompanies a pulse.

## One axis at a time

Use the saved signed pair of winding five, in the optical slice frame, with its stationary Maxwell field. For each temporal mode near $+1$ or $-3$ separately, use the first spatial harmonic, its negative partner, the mean correction and the double harmonic with its partner. The instantaneous amplitude $a$ is the magnitude of the largest first-order charged expansion coefficient. All azimuthal origins are allowed. The coefficients for different temporal modes come from their own forced solves.

For each finite snapshot $U=(u,v)=U_0+aU_1+a^2 U_2$, evaluate the [relative texture](electron_knot.md) including products of all retained terms,

$$
 N=(\Re F,\Im F,\rho),\quad
 F=2u^\dagger Mv,\quad \rho=|u|^2-|v|^2 .
$$

Here $M$ exchanges mass components. At $a=10^{-5}$ the estimates give $|N|>0.37$ through the homotopy to the power-five reference in the two tested modes. The map $N/|N|$ retains absolute Hopf invariant 25. The charge zero stays a single graph in $0.44<y<0.56$ with winding $(-5,5)$ of $F$ along the coordinate loops. The lower bound on $-D\cdot\nabla\rho$ there is positive. This is a displacement crossing a signed density contour, without the assumption of a material membrane. On this contour the positive metric volume factor relating canonical and proper charge cannot change the sign of the normal derivative. Changing observer or slicing requires re-evaluating the charge level.

## Bounding between radial samples

Write $r=\arcsin\sqrt y$. A Jacobi row with powers $i,j$ and polynomial degree $k$ becomes a trigonometric polynomial of degree at most $i+j+2k$ in $r$. Each component has definite parity about both poles, so the norms of the row and its radial derivative reach their full-circle maxima somewhere in $[0,\pi/2]$.

For a vector trigonometric polynomial $f$ of degree at most $L$, choose the real unit projection attaining $\|f\|_\infty$ at a maximizer. Its first derivative there vanishes and the Bernstein inequality bounds its second derivative by $L^2\|f\|_\infty$. The nearest of the $m=1024$ equally spaced polar midpoints lies within $\pi/(4m)$. Taylor's inequality gives

$$
 \|f\|_\infty\le
 \frac{\max_j\|f(r_j)\|}{1-\tfrac12[L\pi/(4m)]^2}.
$$

Apply this to the value and derivative of each spin row after subtracting the analytic reference where appropriate. Combine orthogonal rows in quadrature, add distinct harmonics by the triangle inequality and include their azimuthal indices for the angular derivative bounds. The displacement uses the absolute Jacobi coefficient sums from the earlier calculation. Reconstruct the fields at two projection counts eight apart with a common degree cap. Check the nodal residuals and changes in the bounds. The reference spinor distance, radial slope, electric displacement and signed-zero inequalities are the ones in the [previous derivation](electron_knot.md#one-zero-and-electric-flux-across-it). These are analytic bounds evaluated with floating-point coefficients. No interval rounding guarantee or nonlinear evolution remainder is claimed.

## The large quadratic mean

For each column $j$, project the mean on the imaginary multiple of its stationary spinor,

$$
 \beta_j=\frac{\Im\langle U_{0j},U_{2j}^{\rm mean}\rangle}
                    {\langle U_{0j},U_{0j}\rangle}.
$$

The large term $i\beta_j U_{0j}$ makes no direct contribution to signed density through order two. Under the expansion of $U_j\mapsto e^{-i\beta_j a^2}U_j$, this term drops out at order two and $F$ acquires a spatially uniform rotation. This is a comparison of snapshots. A time-dependent phase derivative would enter the field equations and has not been dropped there. The calculation keeps two separate estimates.

- The primary estimate uses the unaltered polynomial fields. The reported `amplitude_safe` is a sufficient bound from bisection of the simultaneous positive margins on $0\le a\le1$. It is unrelated to a physical stability threshold. The lower margins decrease with the amplitude while the required normal and slope bounds stay positive.
- The second estimate uses the spinors after removing the two mean phase components through quadratic order. Their exact polynomial products beyond order two differ from the primary estimate. A larger range in this representation measures sensitivity to the truncation. It cannot justify extending the perturbation to that range.

For example, at linear cutoff 16 with the independent $(18,24,42,56)$ quadratic test in the unit tests, the mode near $-3$ gives $\beta_u\simeq23681$, $\beta_v\simeq10527$. The unaltered sufficient amplitude is about 0.00155. Removing the longitudinal phase terms in the comparison raises it to about 0.0271. Already at $a=0.01$ the first accumulated phase correction exceeds two radians. A negative margin from the unaltered estimate at that amplitude would tell us only that the sufficient test had lost control. At $a=10^{-5}$ the phase corrections are small even before this separation.
