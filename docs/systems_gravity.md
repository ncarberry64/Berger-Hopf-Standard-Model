# Motion, light and the screened exterior

**One constant screening length cannot reproduce both exterior bands of the retained nonlinear spherical R1 response.** This is an incompatibility between conditional equations. No lens, cosmic history or microscopic BHSM state is selected by this result.

## Physical inputs and branch choices

Project NightCrawler's *A Unified Geometric Field Equation for Laboratory Gravity and Cosmological Structure*, equations 3 and 17, proposes a density operator and a weak metric. In an attractive convention let the time potential obey

\[
 (1-\ell^2\Delta)\Delta\Phi=4\pi G\rho,\qquad
 W=(1+s)\Phi/2,\quad 0<\ell<\infty .
\]

Here \(s\) is a constant ratio of the spatial to time potential, \(W\) the potential for light, and motion follows the time potential without an independent force. This requires **negative** Fourier \(\Phi/\rho\) at nonzero wave number for \(G>0\). It leaves the historical sign and normalization choice explicit. The length, coupling and source identification still need derivation. The displayed auxiliary completion in *Curvature Topographic EFT* cannot by itself supply this length if its auxiliary square is eliminated completely.

Project along the entire line of sight in a flat static patch, with vanishing longitudinal derivative boundary terms. The optical density \(Y=\int\Delta W\,dz/(4\pi G)\) then satisfies
\((1-\ell^2\Delta_\perp)Y=(1+s)\int\rho\,dz/2\). This is also the form of the empirical screened law applied to an **extra** response and a specified tracer. The former acts on a total source. The latter counts ordinary gravity separately. Equating their amplitudes would require new physical input. On any annulus exterior to both compact sources, their azimuthal means obey the same homogeneous equation. A compact ordinary density adds zero there. The exterior test also admits a constant sheet and any nonzero common gain.

The comparison branch is the conditional cosmological effective action of *Cubic-Galileon Scalar-Metric Bridge* and its regular spherical solution in the *R1 local coupling derivation*. It contains Einstein gravity, a canonical rolling field with potential, and a cubic derivative term \((\nabla T)^2\Box T/\Lambda^3\), with common metric coupling. Retain weak fields and quasi-static leading derivatives including the nonlinear scalar Hessian, negligible matter pressure in those rows, and no direct scalar forcing. The effective action alone does not derive the reduction from the BHSM strata. In particular, identical field names do not identify a displacement, scalar state, clock or matter stress.

## A fixed motion-to-light relation

For exterior radius \(r\), positive compact mass \(M\), and positive screening radius \(r_V\), the fractional force excess is \(\epsilon F\), with \(\epsilon>0\) the unscreened enhancement. With \(W=\Phi\) on this branch, set

\[
 t=\big[1+(r_V/r)^3\big]^{-1/2},\qquad
 F=2t/(1+t),\qquad r=R/\cos\theta .
\]

Rays at impact radius \(R\) have fractional deflection excess \(\epsilon\int_0^{\pi/2}\cos\theta\, F\,d\theta\). This follows by projecting the transverse acceleration with the straight-ray substitution \(z=R\tan\theta\). The result strictly exceeds the local fractional excess at \(R\), since \(F\) increases outwards and the weights integrate to unity. It remains below \(\epsilon\). The projected excess mass equals \(M\) times that deflection ratio. Its derivative divided by \(2\pi R\) gives the exterior optical density.

For \(D=R\,d/dR\), each angular contribution to the density is proportional to \(y=R^{-2}DF\) with positive weights. Within a fixed exterior annulus the integrands and derivatives used here are bounded at both angular endpoints. Differentiation gives

\[
 Dt=\tfrac32t(1-t^2),\quad DF=3t(1-t)/(1+t),\quad
 Dy=-a y,\quad a=(1+6t+3t^2)/2 .
\]

Put \(p=a^2-Da,\ n=(a+2)p-Dp\). Since \(\Delta_\perp=R^{-2}D^2\) for circular means, \(R^2(\Delta_\perp y)'/y'=n/a\). For \(36r_V^3\le13R^3\), every ray has \(6/7\le t\le1\). Substituting \(t=(6/7+u)/(1+u)\) in \(n-18a\) and \(35a-n\) and clearing the positive sixth power of \(1+u\) gives nonnegative coefficients for \(u\ge0\). The code checks each coefficient exactly. All derivatives \(y'\) have the same sign away from the vanishing endpoint, so the ratio for the integrated density is a weighted mean. Hence

\[
 \frac{18}{R^2}\le\frac{(\Delta_\perp Y)'}{Y'}\le\frac{35}{R^2}.
\]

## A two-band test without differentiating the map

Use any nonnegative, nonzero smooth radial weight \(w\) on each band with \(w,w',w''\) zero at its ends. A product of fourth powers of distances to the edges suffices. All integrals here use \(dR\) on the circular mean. Define

\[
 A=-\int wY'=\int w'Y,\qquad
 B=-\int w(\Delta_\perp Y)'=\int [w'''-(w'/R)']Y .
\]

The ratio \(B/A\) eliminates uniform sheets and gains. Require \(A\ne0\). Every screened exterior has \(B/A=1/\ell^2\). For an R1 body and tracer supported inside \(r_V\), take two illustrative bands in units of \(r_V\).

| Band | Consequence for \(r_V^2 B/A\) |
|---|---|
| \([3/2,8/5]\) | At least \(225/32\) |
| \([5,11/2]\) | At most \(7/5\) |

Writing these bounds as \(P>Q\), the maximum of the two absolute normalized residuals \(|1-\ell^2 B/A|\) is at least \((P-Q)/(P+Q)=901/1349\). Balance the two enclosing lines at \(\ell^2/r_V^2=2/(P+Q)\) to see this. This conservative bound refers to an equation residual. It gives no percentage error in flux, mass or deflection. An extended tracer, varying slip, omitted environmental or boundary terms, and reconstruction errors would have to supply at least this much combined normalized residual in one band to reconcile the equations there. Uncontrolled terms leave physical applicability open.

A stationary complete isolated stress can have vanishing integrated spatial stress. A pressure-sensitive probe requires independent finite-wavelength stress information. The calculation above uses only the spherical matter branch. It cannot reconstruct a full tensor response from the monopole.

## Replay and admission

Run `python -B -m pytest -q tests/test_systems_gravity.py` from the checkout. The [module](../src/bhsm/systems/gravity.py) returns a JSON-safe exact control through `response()`. Its `annular_gap` routine checks rational radii and source support in common units. Overlapping bounds are inconclusive. No empirical inputs enter.

A physical comparison needs a common source and observer metric with controlled state reduction, an independently justified tracer, outer matching with bounds on finite-distance and time corrections, and registered optical-density moments with joint errors. On a closed spatial slice the static divergence equation also needs a compatible zero mode or a background subtraction. Neither the ideal infinite ray nor a flat finite-body ansatz settles that requirement.
