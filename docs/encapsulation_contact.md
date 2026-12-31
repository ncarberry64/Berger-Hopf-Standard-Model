# Do the charge boundary and the contact move together?

[Overview](BHSM_ENCAPSULATION.md) · [Calculation](../src/bhsm/systems/encapsulation_contact.py) · [Tests](../tests/test_systems_encapsulation_contact.py) · [Data](../artifacts/systems/encapsulation.json)

**The charged state responds, but the first growing bend in each tested projection moves almost independently of the zero of charge density.** This is a new linear calculation around the [stationary solution](circulation_streams.md). The [five moving histories](grounding_cycle.md) have neither of the required angular perturbations. They remain at trip 1432. No pulse, angle of tilt or independent perturbation of the incoming population was supplied.

## A test of relative motion

Place the existing [reflecting tube](forward_tube.md) at $x=\pi/4$, the symmetry surface of the charged state, with $y=\cos^2x$. This is a candidate interaction. An arbitrary surface drawn through the smooth charge has [zero stress jump](identity_pressure.md). The additional pressure here comes from deflection of the surrounding paths. The material surface has no added charge or adjustable spring.

Use a normal displacement $q\exp(zt+i\phi)$, with its conjugate for a real solution. Write $\rho_0$ for the signed density in the reference measure and $\delta\rho$ for its first harmonic. At the central surface $\rho_0=0$, $\partial_y\rho_0=3.75196733$ and $\partial_x y=-1$. Thus the zero moves by

$$
 q_\rho=\delta\rho(1/2)/\partial_y\rho_0(1/2),\qquad q_{\rm rel}=q-q_\rho .
$$

The same relation holds for the proper density because a common volume variation multiplies zero there. A first-order change of radial coordinate moves both markers equally. There is no first-order change in the integrated hemisphere charge from this harmonic. Angular integration kills the bulk term and the boundary term vanishes pointwise. Thus the signed inventory of 0.968722 can be unchanged to first order even while the two surfaces move apart. The zero is a reproducible marker of separation. The physical edge of the seed remains unspecified.

The opposite angular calculation follows by exchanging the two complex coordinates, reversing the normal and conjugating the charge and angular passage of the occupied and missing columns. The stationary ray density obeys $I(Y,X)=I(-X,-Y)$, the radial geometry is symmetric, and the Maxwell and spin blocks exchange under the same reflection. The two growth rates agree and the phase drifts are opposite. Arbitrary longitude shifts supply both real phases. This uses the opposed stationary pair. An evolving asymmetric state requires both angles independently.

## The stationary contact imposes a jump

There is a direct test before making any small bend. Keep the same regular scale $S$, lapse factor $F$ and positive surface tension with no extra surface sources. Let $[a]=a(x_0^+)-a(x_0^-)$ at the resting contact $x_0$. Take $S,F$ continuous and allow one-sided derivatives. In the [static scalar action](selection_joint.md#gravitational-equations-and-constraints), after multiplication by $\gamma$ and removal of the common area measure, the radial derivative terms are

$$
 3F S_x^2+2S S_x F_x .
$$

The surface action contributes $-\tau S^3 F$ at the contact with $w=\tau S(x_0)^3$. Vary $F$ and $S$ independently, integrating by parts separately on the two sides. The two normal momenta must satisfy

$$
 [2S S_x]=-w,\qquad [6F S_x+2S F_x]=-3w F/S .
$$

Since $S,F>0$, eliminating the first jump from the second gives

$$
 \boxed{[S_x]=-w/(2S),\qquad [F_x]=0 .}
$$

The older stationary solution is smooth and has $[S_x]=0$. At its central scale near one the two nonzero test strengths would instead require jumps near −0.1875 and −0.046875. Even identical normal pressures on both sides cannot supply this missing distributional term. No regular change of the bulk fields or of a bounded angular intensity creates a delta source at the cut.

**The inherited stationary solution plus a separately added positive-tension surface cannot be a stationary solution of the same scalar action.** This is an exact incompatibility for that combination. A new equilibrium with a slope change is possible in principle. A distributed interaction would require a resolved stress profile in place of this jump. If the candidate surface only marks the charge pattern and carries no energy of its own, it cannot simultaneously be assigned this independent tension. The subsequent angular comparison diagnoses the missing reaction and cannot certify stability of the inherited background.

## Include the returning paths in the geometry equation

Take the [optical intensity and derivatives](selection_rays.md) of the stationary matter and compensating streams. Write $X=p_\phi/E$, $Y=p_\psi/E$, $\gamma=\lambda_{\rm EM}/3$ and

$$
 Z=\gamma(4I+XI_X+YI_Y),\qquad J=\gamma I_X .
$$

Use $H_j= z_1\sqrt{2j+2}P_j^{(0,1)}(2y-1)$ with $j=1,\ldots,N$. These unit complex scalar profiles have degrees $3,5,\ldots,2N+1$. Degree one has zero trace-free Hessian and is omitted as in the [earlier scalar calculation](forward_spectra.md). Let $H$ denote the vector of profiles and $h$ their lapse coefficients. For one free direction, the linear brightness times $\gamma$ obeys

$$
 (z+D) f= (-Z D+iJ)H^T h ,
$$

where $D$ differentiates along the great circle. Its solution on a complete passing orbit is $-ZH^Th+(zZ+iJ)R^Th$ with $R=\int_0^\infty e^{-zl}H(-l)\,dl$. For the density projection use the original passing susceptibility

$$
 \chi=\sum_k \left\langle\overline H_k H_k^T(kZ-J)\right\rangle/(iz-k) .
$$

The average is over the full orbit diamond, including orbits that miss the tube. The frequency list $k$ consists of odd integers through the highest degree with both signs. Each profile is a polynomial on the reference great circle, so its Fourier expansion terminates.

At the contact let $e=+1$ for an outgoing exterior leg and $-1$ for an interior leg. Let $\mu>0$ be the absolute normal speed, $u$ the first tangent speed, $c=1/\sqrt2$, and take both starting angles zero. Then $z_1(l)=c\cos l+(-ec\mu+iu)\sin l$. The [flight times and angles](forward_tube.md#how-motion-and-tilt-alter-the-returning-pressure) give $r_e=e^{-zT_e-i\theta_e}$. Define

$$
 W=(R_--R_+)/(2\mu),\qquad
 B_e=2e\mu(zZ+iJ)(q+W^T h)/(1-r_e).
$$

The outgoing correction $B_e$ adds the moving-reflection jump and the difference between the incoming and outgoing free solutions. Its value at age $l$ is $e^{-zl}B_e$ in the starting frame. No returning ray is counted twice.

For the surface use the sum of incident and departing corrections weighted by $e\mu^2$. For the density use the same correction weighted by the phase volume $\mu\,dl$ and the conjugate profile. Reversing the great circle gives the integral $R_{-e}-r_e R_e$ for the conjugate test along that leg. The part proportional to $(1-r_e)(R_{-e}+R_e)$ cancels in the side sum. The resulting pressure and density responses to $(q,h)$ form one symmetric matrix,

$$
 \mathcal R=
 \begin{pmatrix}0&0\\0&\chi\end{pmatrix}
 +2\sum_e\int_+\mu^3(zZ+iJ)\frac{1+r_e}{1-r_e}
 \binom{1}{W}(1,W^T)\,d\nu .
$$

The transpose is bilinear in this complex frequency convention. The off-diagonal entries agree before the angular integral. The tests reconstruct them independently by integrating the prior great circle and each actual returning segment. This incorporates all repeated reflections for $\mathrm{Re}\,z>0$.

## Let the charge, field, scale and lapse respond

Use the [signed spinor and Maxwell equations](selection_modes.md) at angular number one. These keep both signs of the sidebands in the two columns, Gauss response and both transverse polarizations. The [scalar action](selection_joint.md#gravitational-equations-and-constraints) gives the time metric $G_X$, generator $A$ and the two reciprocal vertices $V=(M_s,V_h)$ for spatial scale and lapse. For scale coefficients $u_s$ and lapse coefficients $h$ the induced amplitude is

$$
 X_c=(iz-A)^{-1}G_X^{-1}V\binom{u_s}{h}.
$$

Return $\gamma V^T X_c$ to those same two equations. This includes nearby charged levels, with their strengths solved from the displacement. No single transition or threefold pattern is selected. The net perturbation of the electromagnetic and matter bulk stress is smooth. It enters via the geometry and receives no additional thin-wall force.

Let $S$ be the stationary optical scale, $s=S(\pi/4)$, $f=H(\pi/4)$ and $g=\partial_x H(\pi/4)$ after removing the common phase. At the center $S_x=0$. Define $w$ as the coefficient of the surface kinetic term in the normalized action multiplied by $\gamma$, so the diagnostic ratio of uniform background intensity to effective surface tension is $\lambda=1.5/w$. The three old ratios are comparisons without a physical calibration. The [surface area action](identity_pressure.md#derive-the-moving-normal-force) contains $S^3 F\cos x\sin x$ at rest. Its mixed variations with position are $3wg/s$ and $wg$. With $K,D$ the spatial and mixed matrices of the scalar action, the remaining block in the order $(q,u_s,h)$ is

$$
 \begin{pmatrix}
 w(z^2-2+3 S_{xx}/s)&3wg^T/s&wg^T\\
 3wg/s&-\gamma K-6z^2{\bf 1}+6wff^T/s^2&-\gamma D+3wff^T/s\\
 wg&-\gamma D^T+3wff^T/s&0
 \end{pmatrix}.
$$

Add $\mathcal R$ in the $(q,h)$ rows and the charged reaction in the $(u_s,h)$ rows. Eliminate the two geometric variables and solve for a zero of the remaining scalar at $q=1$. A positive real part indicates growth of an infinitesimal perturbation. This calculation finds a branch and makes no enumeration of the other modes.

## Measured response

The [separate size comparison](encapsulation_size.md) already gives growth for $\lambda=1$. For the two higher settings, compare the new growing bend to the old uniform growth rates 0.15409226 and 0.03365836. The frozen column retains the same stationary stress and streams but sets the variation $X_c$ to zero as a control.

| $\lambda$ | Profiles | Growth | Phase rate | Growth with charge and field held fixed | Relative amplitude |
|---:|---:|---:|---:|---:|---:|
| 4 | 1 | 0.10711923 | −0.008095 | 0.10711829 | 0.999764 |
| 4 | 2 | 0.08180493 | −0.008704 | 0.08180426 | 1.000168 |
| 4 | 4 | 0.02726751 | −0.010196 | 0.02724941 | 0.996202 |
| 16 | 1 | 0.03204435 | −0.010095 | 0.03204402 | 0.999855 |
| 16 | 2 | 0.03065493 | −0.010134 | 0.03065468 | 1.000893 |
| 16 | 4 | 0.02739348 | −0.010227 | 0.02739341 | 1.000710 |

For the first row the real parts of the bare, radiation and geometric terms are −0.745722, +0.539056 and +0.206666. The complex sum vanishes to the numerical tolerance. A balanced equation on an exponentially growing motion is not a stability criterion.

The seed and parent communicate through the same equations, and a mode of separation survives. Holding the profile count fixed, increasing spin order 15 to 19, transverse order 38 to 45 and angular quadrature 48 to 88 changes the complex growth coordinates by less than $10^{-10}$ and the zero displacement coordinates by less than $5\times10^{-11}$. Changing the number of scalar profiles has a much larger effect.

**The radial background is inherited, with no static readjustment to the added surface.** The angular projection has zero first variation by symmetry. The angle-independent equations would receive the surface's resting stress. A [common rotation test](encapsulation_rotation.md) shows why the apparent gain with more profiles cannot be used as evidence of convergence. This calculation also omits independent shift and tensor variations, transmission and nonlinear effects. The results concern the restricted linear comparison, without a prediction of physical growth or a proof against encapsulation.
