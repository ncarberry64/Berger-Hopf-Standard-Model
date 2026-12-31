# When can incoming flow keep a distortion bounded?

[Seed flow](BHSM_SEED_FLOW.md) · [Surface law](identity_pressure.md) · [Flight and reflection](forward_tube.md) · [Calculation](../src/bhsm/systems/seed_launch.py) · [Independent ray check](../tests/test_systems_seed_launch.py)

**The first distortion can remain bounded if the incoming paths are correlated with the motion in a particular way.** There is one scalar condition for each real first harmonic. It can be tested at any instant, even when most rays have already returned many times. The condition is exact within a linear reflecting-tube comparison. A small error in satisfying it eventually grows.

## The same moving surface launches and receives the rays

Keep the unit optical reference and the central tube at $x=\pi/4$, where $y=\cos^2 x$. Perturb the surface by the real part of $q(t)e^{i(m\phi+n\psi)}$ with speed amplitude $v=\dot q$. Suppress the common infinitesimal amplitude. Put $\lambda=I L/\sigma$, the initial isotropic intensity times radius divided by tension. Both sides start with the same background. The two [flight times and angular advances](forward_tube.md#where-a-deflected-path-comes-back) are $T_e,\theta_e=m\alpha_e+n\beta_e$ with $e=+1$ for an outward departure into the exterior, $e=-1$ for an inward departure into the interior. Take $\mu>0$ to be the magnitude of the normal direction cosine and $d\nu=d\Omega/(4\pi)$ on one hemisphere.

Let $F_e(t,l)$ be the Fourier amplitude of the fractional optical intensity perturbation on that side at flight age $0<l<T_e$. Measure its phase from the starting longitude. It translates at unit speed in age. The incident amplitude in the frame of the current contact is $B_e=e^{-i\theta_e}F_e(t,T_e)$. The [existing elastic law](forward_tube.md#how-motion-and-tilt-alter-the-returning-pressure) and thin-layer equation give

$$
 \begin{aligned}
 F_e(t,0)&=B_e+8e\mu v,\\
 \dot v&=-K q-\lambda d,\qquad K=2(m^2+n^2)-4,\\
 d&=2\int_+\mu^2(B_+-B_-+8\mu v)\,d\nu .
 \end{aligned}
$$

The fresh term in $d$ is $2v$. Tilt causes no first-order drive against the isotropic background. Both the moving layer and every reflected intensity respond. The optical metric is held fixed in this part of the calculation. The linear equations have no externally timed reflection or damping coefficient.

Define a real inner product on the radiation perturbations,

$$
 \langle F,G\rangle=\tfrac14\operatorname{Re}
 \sum_e\int_+\mu\int_0^{T_e} F_e(l)\overline{G_e(l)}\,dl\,d\nu .
$$

The crossing weight $\mu$ times flight age reconstructs the optical volume. Integrating the transport equation in age leaves outgoing minus incident squared amplitudes. Inserting the reflection jump yields $\tfrac12\partial_t\|F\|^2=\operatorname{Re}(\bar v d)$. Thus the conserved quadratic energy per mode, with the common Fourier normalization removed, is

$$
 \mathcal E=\tfrac12\big[|v|^2+K|q|^2+\lambda\|F\|^2\big].
$$

This is perturbation energy relative to the unperturbed comparison. There is no assigned electron mass or absolute radiation energy. The argument extends by the energy norm to piecewise incident data with different one-sided traces at release. In particular the delayed series is locally integrable against the pressure measure since the number of hits up to time $t$ is at most $t/T_e$ and $\int\mu^3/T_e\,d\nu$ is finite.

**Consequence for an unprepared launch.** For $q(0)=1$, $v(0)=0$, $F(0)=0$, each first distortion has $K=-2$ and

$$
 |q(t)|^2=1+\tfrac12(|v(t)|^2+\lambda\|F(t)\|^2)\ \ge 1 .
$$

Returning disturbances cannot shrink it below its initial size. For positive $K$ the inequality reverses. A ripple with $(3,0)$ or $(2,1)$ can shrink and cannot exceed its initial amplitude in this launch. The size mode, orientations with $K=0$, and a moving reference background require their own analysis.

## The exact condition for bounded motion

Take one real first harmonic. Use the [previously computed positive growth rate](forward_tube.md#an-immense-uniform-pressure-can-slow-growth) $r$ for the same $\lambda$. Time reversal gives a decaying solution $e^{-rt}(1,-r,D)$ with

$$
 D_e(l)=\frac{-8e\mu r\,e^{rl}}{1-e^{rT_e-i\theta_e}} .
$$

One can also substitute directly. Opposite angular velocities pair the imaginary parts. With real exponent $z$ the velocity response in $d$ is proportional to $\sinh(zT_e)/[\cosh(zT_e)-\cos\theta_e]$, odd in $z$. Thus the dispersion equation is even. The decaying state has zero conserved energy, giving $\lambda\|D\|^2=2-r^2>0$.

Polarize the energy between any solution and this decaying one. The following mismatch grows exactly as $M(t)=e^{rt}M(0)$,

$$
 M=-2q-rv+\lambda\langle F,D\rangle .
$$

A bounded state must therefore have $M(0)=0$. Conversely impose $M(0)=0$ and write $w=(v,\sqrt\lambda F)$ and $w_D=(-r,\sqrt\lambda D)$. Then

$$
 w=q w_D+z,\qquad z\perp w_D,\qquad
 \|w_D\|^2=2,\qquad \|z\|^2=2\mathcal E .
$$

The energy bounds $z$. The velocity component obeys $\dot q=-rq+z_v$, so $q$ and the whole state remain bounded. This proves necessity and sufficiency. It covers both quadratures on each axis separately. It does not show attraction to this set of data. Missing the condition by any amount reintroduces the growing component.

## Minimum incoming preparation and an alternative force test

For a unit initial distortion at rest, require $\lambda\langle F_0,D\rangle=2$. Cauchy–Schwarz gives the unique minimum in the radiation norm,

$$
 F_{\min}=\frac{2}{2-r^2}D,\qquad
 \frac{\lambda}{2}\|F_{\min}\|^2=\frac{2}{2-r^2}.
$$

In this preparation $\|z\|^2=2r^2/(2-r^2)$. Orthogonality to $w_D$ bounds $|z_v|$ by $\sqrt{1-r^2/2}\|z\|=r$, giving $|q(t)|\le1$ for all positive times. The initial acceleration is $-4\lambda r/(2-r^2)<0$ from the incident pressure. The result uses a finite-energy initial sky with a possible trace mismatch at time zero. Requiring a smooth preparation through an earlier contact imposes additional conditions. For a general displacement scale both the sky and displacement together, and scale the cost by the squared amplitude.

There is a second way to apply the same result. Let the parent and charged matter supply an additional acceleration $f$ in the shape equation, with no separate input to the ray equation. The identity becomes $\dot M=rM-r f$. If the extra force ends at $T$, the remaining state is bounded precisely when

$$
 r\int_0^T e^{-rt}f(t)\,dt=M(0).
$$

For the unprepared displacement this requires an inward weighted impulse of magnitude $2/r$. Late forces count less. A finite duration gives the necessary peak magnitude $2/(1-e^{-rT})$. If the parent also changes the ray equation, its own projection on $D$ must enter $\dot M$ as well. A force budget alone cannot replace the ray calculation.

The [previous four-component release](formation_magnetic.md#three-spatial-patterns-at-equal-normalization) has only $m+n=3$ and its conjugate. Its projection onto the force above vanishes on the symmetric tube. Products that preserve the threefold symmetry retain $m+n$ divisible by three. The same restriction applies to a tilted cubic $w^3$. Such a pattern may still change the force **on an existing first distortion** through their interaction. That requires computing the changed response operator. A nonzero common pressure, even if large, cannot be counted as an independent first harmonic force.

## Test the conditions during formation

For the unprepared launch the actual overlap is $2q+rv-2e^{rt}$. Divide by the instantaneous requirement $2q+rv$ when nonzero. The ratio describes timing and direction, and can in general have either sign. It is **not** an energy fraction, an electron formation probability or a universal upper bound.

| $\lambda$ | Saved $r$ | Minimum incoming cost | Inward weighted impulse from zero initial sky | Unprepared $q(4)$ | Prepared $q(4)$ | Unprepared overlap fraction at 4 |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.676036 | 1.29620 | 2.9584 | 14.01535 | 0.17915 | 13.58% |
| 4 | 0.154092 | 1.01201 | 12.9792 | 2.35594 | 0.54347 | 22.21% |
| 16 | 0.033658 | 1.00057 | 59.4206 | 1.22832 | 0.87413 | 6.88% |

The prepared examples use the computed initial sky. No physical source of that sky is assumed. Increasing pressure slows the growth of the unprepared mode and also slows the decaying solution. All displacements are linear responses per initial amplitude. For large amplification the starting perturbation must be correspondingly smaller to stay in the linear regime.

## Retain the return times

For zero initial sky let $A_e$ send $v(t)$ to $e^{-i\theta_e}v(t-T_e)$, taking zero values before launch. The common kernel for each direction is $J=1+\sum_e\sum_{j\ge1}A_e^j$. Thus $d=16\int_+\mu^3 Jv\,d\nu$. We bin each actual delay onto the two bracketing time nodes, interpolate speed and solve the implicit trapezoid step including all contributions at the current node. The discrete work uses midpoint speed times midpoint pressure. Full radiation energy is also reconstructed independently in the tests.

For the prepared comparison, subtract the exact solution $2e^{-rt}(1,-r,D)/(2-r^2)$ from the initial data. The remainder has zero radiation and a nonzero initial velocity. Direct interpolation across that velocity jump gave a displacement change of about $0.0013$ on refinement for the lowest pressure. We instead integrate the equation once and interpolate the continuous displacement difference in the kernel. This retains the actual initial jump. The maximum change in prepared displacement fell below $1.5\times10^{-6}$.

The [record](../artifacts/systems/seed_flow.json) compares 64 and 112 polar nodes, four times as many azimuths and 192 and 384 time steps per optical unit. Unprepared displacement changes by less than $3.4\times10^{-5}$ on the common grid through time 4. The [independent check](../tests/test_systems_seed_launch.py) integrates the population at each flight age directly from its previous departures. Resolving the narrow angular dependence of $D$ required increasing the polar order from 14 to 32. At time 2 for $\lambda=4$ the directly integrated weighted overlap agrees with the mismatch identity within $10^{-4}$. All three tested modes pass the energy and directional checks. These refinements test numerical consistency and do not certify continuum error bounds.
