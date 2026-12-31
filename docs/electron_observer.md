# Can motion align the charge zero and the steepest flow gradient?

[Stationary profile](electron_profile.md) · [Observer calculation](../src/bhsm/systems/electron_observer.py) · [Checks](../tests/test_systems_electron_observer.py)

**A moving observer can measure zero signed charge at the original steepest gradient. That observer measures a different gradient there.** On the saved smooth branch no rigid observer turning both angles at the same constant optical speed can make the two features coincide anywhere on the fitted profiles.

## Measure both quantities in one frame

Use the optical geometry, units and stationary opposed occupations in the linked profile. Let $k=(\sqrt y,\sqrt{1-y})$ in the orthonormal angular directions. The common Hopf vector extends smoothly across both axes. A future timelike observer with constant $|\beta|<1$ has

$$
 U=\frac{\Gamma}{RS}\,[\partial_\tau+\beta(\partial_\phi+\partial_\psi)],
 \quad \Gamma=(1-\beta^2)^{-1/2},
 \quad d t_{\rm proper}=RS\,d\tau/\Gamma .
$$

Write $(q,\mathbf J)$ for the optical signed current with angular components $(\sqrt y\,j_1,\sqrt{1-y}\,j_2)$. Write $I,\mathbf F,\Pi$ for optical energy, momentum and stress of the passing paths. Use the isotropic bath minus the stored target tensor, including $\mathbf F=-\mathbf F_{\rm target}$. Then

$$
 j=k\cdot\mathbf J,\quad q_\beta=\Gamma(q-\beta j)/S^3,\qquad
 N=I-2\beta k\cdot\mathbf F+\beta^2 k^T\Pi k,\quad
 E_\beta=\Gamma^2 N/S^4.
$$

At $y=0.9000526421$ the optical signed norm $\mathbf J^2-q^2$ is $+0.00084961$. A difference of two causal occupation currents can be spacelike even though each constituent remains causal. This permits a neutral reading without superluminal transport. The required $\beta=0.9999661753$ gives $\Gamma=121.58$. The proper absolute gradient there is about $667$. Another extremum near $y=0.10006981$ gives $4.186\times10^6$ and signed density $-861.1$.

## Exclude coincidence throughout this observer family

The radial direction remains orthogonal to $U$. With $W=4y(1-y)$ and primes in $y$ **at fixed speed**, the proper gradient magnitude and the interior stationarity equation are

$$
 G=SN'-4S'N,\qquad |\partial_r E_\beta|=\Gamma^2\sqrt W\,|G|/S^6,
 \qquad H=S(W'G+2WG')-12WS'G=0.
$$

A nonzero local maximum requires this equation. Both axes give zero slope. A zero maximum would require an interval of zero slope and hence $H=0$ by analyticity. Only now impose $q_\beta=0$. Writing $H=H_0+\beta H_1+\beta^2 H_2$, a coincidence requires

$$
 H_0 j^2+H_1 qj+H_2 q^2=0.
$$

The calculation bounds $j>0.375$ and this last polynomial below $-0.423$ throughout $0\le y\le1$. It treats the binary Chebyshev coefficients as exact rationals, bounds orders above 18 by their absolute sum and bounds the remaining polynomial by Bernstein coefficients on sixteen equal subintervals. The bounds cover the finite interpolants. They omit numerical error in the input solution and truncation of the underlying fields.

This compares local measurements along a stationary rotating congruence. It assumes no global rotating simultaneity slice. Differential rotation, other directions, evolving states and other definitions of the differential require separate tests. The calculation identifies no preferred observer or physical particle.
