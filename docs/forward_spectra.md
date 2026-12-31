# One compression pattern, three measurements

[Pressure study](BHSM_FORWARD_PRESSURE.md) · [Two clock factors](binding_clock.md) · [Field measurements](forward_transfer.md) · [Calculation](../src/bhsm/systems/forward_spectra.py) · [Tests](../tests/test_systems_forward_pressure.py)

Norman P. Carberry proposes that electric current, magnetism and gravity are different spectra of folded or compressed spacetime. Here **spectrum** has an explicit testable meaning. Resolve a small geometric change by spatial wavelength and direction. For the same input ask what changes in charge transport, magnetic flux and tidal gravity. No frequency ordering, new particle assignment or compression threshold is assumed.

The first calculation reads the charged and electromagnetic fields on the existing 1431 states. The second asks what would source that same geometric change about the uniform gravitational comparison. These two tests have different backgrounds. They give conditions for joining them, with no identification of the optical calculation with a physical electron or an atomic scale.

## What counts as compression?

Write the local comparison metric, at unit reference radius and zero shift, as

$$
 ds^2=e^{2\epsilon U}\left[-F^2dt^2+d\Omega_3^2\right],\qquad
 F=1+\epsilon h,\qquad N=e^{\epsilon U}F .
$$

To first order the fractional spatial change is $U$, the clock change is $U+h$ and the volume change is $3U$. A change in the common factor alone leaves the ratio of clock rate to spatial scale unchanged. Maxwell's Hodge star on a two-form in four dimensions carries the scale power $4-2(2)=0$. Holding the charge three-form and initial fluxes fixed, common compression therefore leaves the optical field equations unchanged. A fixed nonzero magnetic flux through a comoving patch gives a field per proper area scaling as $e^{-2\epsilon U}$. This amplifies an existing field under compression. Source-free zero fields remain zero. Charged matter can itself respond, including through the mass term in the [earlier induction calculation](BHSM_INDUCTION.md). That further response cannot be inferred from volume alone.

For $h$ varying in space, the optical equations change directly. A homogeneous $F(t)$ can be absorbed into the choice of time. A relative clock gradient across a field line has a different consequence.

## Current and magnetic flux on one prepared slice

Hold initial densitized spinor and Maxwell data fixed on the reference chart. Keep the angular shift fixed. Read the contribution of the lapse variation alone. The Dirac spatial transport term has the [symmetric factors](binding_clock.md) $F^{1/2}D_A F^{1/2}$. Thus its coordinate charge flux changes by $hJ$ with unperturbed spatial current $J$ and the continuity derivative changes by $-\operatorname{div}(hJ)$. This is an instantaneous common-time flux, distinct from a local observer's proper current. A change of the occupied state requires further evolution.

Let $x$ increase outwards, $y=\cos^2 x$ and $e_x$ be the outward electric component of the initial optical displacement. The charge fixes $e_x=\lambda Q/[2\sqrt{y(1-y)}]$ by [Gauss flux](identity_flux.md). Faraday's law for the flux two-form has lapse term $-\mathrm d(F E^\flat)$, so

$$
 \delta\dot B=-\mathrm dh\wedge E^\flat-h\,\mathrm dE^\flat .
$$

A transverse gradient can therefore change magnetic flux from a purely longitudinal initial electric field even without a pre-existing transverse wave. A clock gradient parallel to that electric field has no such effect. This test presupposes Maxwell dynamics and an electric source. It cannot establish the creation of electromagnetism from an empty state. Magnetism is already one component of that field in these equations.

Take the first angular wave $h=H(y)\cos\phi$ that the [averaged dynamics](identity_angular.md) do not retain. The original fields depend only on $y$. The sine coefficients separate the relevant changes from every cosine contribution, including the original transverse field derivatives and radial advection,

$$
 [\delta\dot\rho]_{\sin\phi}= H J^\phi,\qquad
 [\delta\dot B_{x\phi}]_{\sin\phi}=-H e_x .
$$

For orthonormal flux divide the second expression by $\sqrt y$. The angular part of the transport changes with cosine coefficient $\sqrt y H J^\phi$ in the reference frame. Averaging the signed change over longitude gives zero. No charge is created. The other angle uses $y\mapsto1-y$ and $J^\psi$. The field is defined relative to this observer's slicing. A changing magnetic projection by itself does not establish radiated power or a new invariant electromagnetic state.

Reconstruct the spatial current from the [two spinors](circulation_moving.md#why-the-two-motions-add-to-the-current) using Hermitian contractions and the real part of the mixed term. Project it back onto the 27 stored Maxwell basis functions as a check. Use the previous scalar constraint for the electric field. This is an angular variation **before** restriction to the saved Fourier sector. There is no new angular signal in the unperturbed restart.

## What gravity requires of the same wave

For the static comparison use the [optical Einstein convention](circulation_streams.md#determine-the-stress-the-parent-must-carry) with positive background radiation, $\Lambda L^2=3/2$ and $\gamma\rho_0=3/2$ in normalized units. Here $\gamma$ converts the optical source to the unit-radius Einstein equation. Physical density and pressure changes below are in the local orthonormal frame with the background normalization held fixed. Take $-\Delta h=k h$ on the unit three-sphere and $U=u h$. Keep the cosmological term fixed and test a change with zero stress-energy trace.

The spatial scalar curvature varies by $-12U-4\Delta U$ and the four-dimensional one by $-12U-6\Delta U-2\Delta h$. The static Hamiltonian constraint uses half the spatial curvature. The orthonormal time-time Ricci component is $\Delta(U+h)$ to first order. Thus

$$
 u=-\frac{k}{3(k-2)},\qquad
 \gamma\delta\rho=2(k-3)u h,\qquad
 \delta R_{\hat0\hat0}=-k(1+u)h=\gamma\delta\rho .
$$

The tidal trace is accompanied by a directional source. The spatial Ricci variation contains $-\nabla_i\nabla_j U$ and the lapse adds $-\nabla_i\nabla_j(U+h)$. Their trace-free part requires

$$
 \gamma\delta S^{\rm TF}_{ij}=-(1+2u)(\nabla_i\nabla_j h)^{\rm TF}.
$$

Its norm relative to the wave is $|1+2u|\sqrt{2k(k-3)/3}$ by integration by parts with unit-sphere Ricci tensor $2g$. The isotropic pressure change is $\delta\rho/3$. Together the two terms obey the static divergence constraint, including the lapse force of the background. The spatial and temporal factors have opposite signs in this static trace-free test for $k>3$. A simultaneous shortening of both at the same location would need a different source or dynamics.

**Can the uniform background do this unaided?** In a static collisionless population isotropic in conserved energy the proper density scales as $N^{-4}$. It gives $\gamma\delta\rho_{\rm free}=-6(1+u)h$ and no trace-free stress. Dividing by the required density gives exactly $6/k$. For odd spatial degrees the remaining static freedom to change the incident occupation cannot repair the missing odd response on unbroken great circles. Subtract the conserved-energy solution. The homogeneous linearized correction is constant along each unperturbed orbit and therefore invariant under the antipodal map after time $\pi$. Its integrated energy density has no odd component. Scattering, moving sources and charged or massive matter are outside this obstruction.

## Six tests on the saved state

Use $H(y)=\sqrt y P_r^{(0,1)}(2y-1)$ for $r=1,\ldots,6$, $\ell=2r+1$, $k=\ell(\ell+2)$. Substitution in $4\partial_y[y(1-y)\partial_y H]-H/y$ yields $-kH$. The first profile is $\sqrt y(3y-2)$. Degree one is omitted because the trace-free Hessian vanishes and the gravitational comparison is degenerate. Each spatial amplitude is normalized by its own root mean square on the reference sphere.

| Degree | $k$ | Angular current change | Charge rate, sine | Magnetic flux rate, sine | Fraction of required density from free radiation |
|---:|---:|---:|---:|---:|---:|
| 3 | 15 | 2.8084 | 2.9585 | 0.005105 | 40.00% |
| 5 | 35 | 2.9015 | 3.1744 | 0.005745 | 17.14% |
| 7 | 63 | 2.8828 | 3.3971 | 0.006069 | 9.52% |
| 9 | 99 | 2.8668 | 3.6821 | 0.006203 | 6.06% |
| 11 | 143 | 2.8474 | 3.9616 | 0.006255 | 4.20% |
| 13 | 195 | 2.8295 | 4.2311 | 0.006291 | 3.08% |

The three electromagnetic columns are root mean squares for the original arm, each with its own optical units. Their ratios to one another do not assign an energy hierarchy. The first degree was also tested on the four existing disturbances and both angular directions. At $k=15$ the required source is $-120h/13$, of which the free population supplies $-48h/13$. The residual is $-72h/13$ plus the missing directional stress $-3(\nabla\nabla h)^{\rm TF}/13$. These are source coefficients in this comparison. The percentages describe the density response of a specific background, not fractions of gravity observed in nature.

The test gives three distinguishable responses to one prescribed variation. To turn this into a shared physical mechanism, derive the variation from the interacting parent and charged excitation, include their reaction in the gravitational source, and recover all three measurements on the self-consistent state. A measurement of stronger compression alone leaves the orientation and the occupation unresolved.
