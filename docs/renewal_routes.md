# How a sustained field forms and renews around a fixed pair of gaps

[Main study](BHSM_RENEWAL.md) · [Saved paths](support_routes.md) · [Tip stress](spike_skin.md) · [Calculation](../src/bhsm/systems/renewal_routes.py) · [Tests](../tests/test_systems_renewal_routes.py)

**An incident field can build the local pattern and flush a later disturbance out along the open paths.** For this to work here, the surrounding region must accept outgoing waves. The obstructions also need a reaction to keep the paths fixed. The same example shows why returning to the original field and balancing all pressures are separate questions.

## What is assumed

Use the saved strip $|y|<1$ with two cuts at $x=0$ and ends $(-5/8,-1/4,1/4,5/8)+1/8$. Hold the same seed and the same openings throughout. As a comparison on the spacetime side, take perfectly reflecting faces and one source-free Maxwell polarization, in units with wave speed and impedance one. All quantities are dimensionless, per unit length in the unused direction. This supplies a specific propagation law for the old scalar example. It gives no material properties to the pure-energy seed.

Put $\mathbf j=\nabla\phi$, $\mathbf E=(\phi_y,-\phi_x,0)$ and $B_z=\phi_t$. Maxwell's equations give $\phi_{tt}=\Delta\phi$, with $\partial_n\phi=0$ on faces and walls. Here $\mathbf j$ is a route variable. The energy flux and momentum density are both $\mathbf S=-B_z\mathbf j$. The in-plane Maxwell stress on the surrounding material is

$$
 \sigma=\tfrac12(|\mathbf j|^2-B_z^2)I-\mathbf j\otimes\mathbf j .
$$

The stationary electric term is exactly the [saved stress](spike_flow.md). Let the two incoming electric amplitudes be $A u(t-x)$ from the left and $B u(t+x)$ from the right, measured as $j_x$. Choose $A+B=1$, $W=A-B$. A unit steady drive gives the saved electric path solution and uniform $B_z=-W$. The Poynting flux is $W\mathbf j$. Thus the earlier excess current moment becomes a field angular momentum $W\,0.060612354$ in this polarization. Driving only from the opposite side reverses it. Splitting the same electric input equally sets it to zero. An open gap and electric field alone do not select the momentum.

## Solve for the field on the two sides

Use $e^{-i\omega t}$ and $0\le\omega<k=\pi/2$. The incident normal derivative at the cuts is one. Reflection in $x$ and continuity across the openings permit a scattered potential

$$
 \operatorname{sgn}(x)\sum_{n\ge0}q_nY_n(y)e^{-\kappa_n|x|},
 \quad Y_0=1/\sqrt{2},\quad Y_n=\cos(nk(y+1))\quad(n\ge1),
 \qquad \kappa_0=-i\omega,\quad \kappa_{n>0}=\sqrt{(nk)^2-\omega^2}.
$$

The half-jump $q=\sum q_nY_n$ vanishes on openings. On the cuts impose $\sum \kappa_n q_n Y_n=1$. This is the outgoing solution. The real part of the homogeneous form is positive on nonzero supported traces because the only zero of the nonconstant sum would be constant over the whole width. In fact the fraction of the squared norm in the constant mode is at most the cut length divided by two. There is no freely trapped oscillation in this band with those data.

Write $Q_\omega=\int q\,dy$, $C_\omega=\int yq\,dy$. For left incidence the magnitudes of the reflected and transmitted electric amplitudes are $|R|$ and $|1-R|$ with $R=-i\omega Q_\omega/2$. The signed outgoing amplitudes for both inputs are $B-R,A-R$. Testing the boundary equation against $\bar q$ gives $\operatorname{Im}Q_\omega=\omega|Q_\omega|^2/2$, hence $\operatorname{Re}R=|R|^2$. There is no loss at a fixed face. At zero frequency the [wall drop and angular moment](support_routes.md) give $Q_0=0.118158608$ and $4C_0=0.060612354$.

For the numerical solve, on a cut of midpoint $m$ and half-length $l$ use $\sqrt{1-u^2}\,U_{j-1}(u)$, $u=(y-m)/l$, $1\le j\le10$. The static kernel is the finite part of

$$
 -\frac{\pi}{16}\left[\csc^2\frac{\pi(y-y')}{4}
 +\csc^2\frac{\pi(y+y'+2)}4\right].
$$

Subtract the full-line self term $-1/[\pi(y-y')^2]$ on each cut. Its matrix is diagonal with entries $\pi j/2$ by the Chebyshev Hilbert transform. The remainder is smooth. Add the frequency difference $\kappa_n-nk$ using the exact nonconstant overlaps $\pi l j J_j(nkl)\cos(nk(m+1)+(j-1)\pi/2)/(nkl)$ and the outgoing constant mode as a rank-one correction.

## Formation and work

Raise the incident amplitude smoothly from zero to one. For $\Omega=3k/4$ choose the example $\dot u(t)=(3\Omega/8\pi)[\sin(\Omega t/4)/(\Omega t/4)]^4$. Its spectrum $h$ is the normalized cubic spline used in the calculation. This front has weak tails extending into the past. There is no sudden turn-on. The integrated half-jump becomes

$$
 Q(t)=Q_0/2+\frac1\pi\int_0^\Omega h(\omega)\,
  \operatorname{Re}\big(iQ_\omega e^{-i\omega t}\big)\frac{d\omega}{\omega}.
$$

Subtract $Q_0 u(t)$ and the remaining frequency integral has an integrable amplitude, so it vanishes at both long-time limits. The same argument applies to the local fields away from tips. At the front midpoint, the drive is at 50% and the integrated half-jump reaches 49.17%. The final pattern follows from the forced problem.

At the outward ends, compare signals at equal retarded times. Subtract $\dot Q/2$ from each unobstructed outgoing wave. Relative to the empty strip the work retained is

$$
 \int_{-\infty}^{\infty}(2u\dot Q-\dot Q^2)\,dt
 = Q_0+\frac1\pi\int_0^\Omega h^2
 \left(\frac{2\operatorname{Im}Q_\omega}{\omega}-|Q_\omega|^2\right)d\omega=Q_0 .
$$

The interference term is 0.119571506 and the pure scattered energy is 0.001412898. Their difference deposits precisely the stationary excess energy. A sustained flow thereafter transports energy without buying the same stored field again.

For left incidence the face force density in $x$ is $2u\dot q$. The screen torque impulse is $-C_0-D$ where $D=(2/\pi)\int_0^\Omega h^2\operatorname{Im}C_\omega\,d\omega/\omega$. The wall impulse is $-3C_0+D$. To obtain the latter, take the difference of the top and bottom $\sigma_{yy}$, fold at $x=0$ and weight by the moment arm. For each decaying mode the static integral is $\int_0^\infty x(1+nkx)e^{-nkx}dx=3/(nk)^2$. The frequency correction uses $\int_0^\infty xe^{-\kappa_n x}(\cos\omega x-\kappa_n\sin(\omega x)/\omega)dx=-1/(nk)^2$. Sum with $[Y_n(1)-Y_n(-1)]/(nk)^2=\int yY_n\,dy$. The screen and walls receive −0.015334351 and −0.045278003, balancing the field angular momentum. Both impulses scale by $W$.

## Renewal and pressure

On the sustained field send a finite-energy perturbation $\int g(\omega)\cos(\omega t)\,d\omega$, with $g=30v^2(1-v)^2/k$ for $v=2(\omega-k/4)/k$ between zero and one, zero elsewhere. Its peak is one half and its time integral vanishes. This is a chosen test pulse in the open strip. No relaxation rate or reset enters. The local perturbation tends to zero by Fourier decay. All the packet energy leaves in the outgoing waves.

| Incident perturbation | Incoming energy | Out left | Out right | Impulse along strip | Transverse tip impulse |
|---|---:|---:|---:|---:|---:|
| Left only | 2.857143 | 0.006350 | 2.850793 | 0.012699 | 0.011255 |
| Same total electric amplitude split equally | 1.428571 | 0.714286 | 0.714286 | 0 | 0.011255 |

The two drives match the electric input at the cuts. Their powers differ. The energy measure is $2\pi g^2 d\omega$. For one-sided incidence the longitudinal impulse equals twice the reflected energy. A screen-end trace $q\sim 2d_i\sqrt{|y-y_i|}$ gives signed transverse traction $\pi(-1)^i d_i^2$ for real fields, indexing the four ends from one. This follows by [integrating the tip stress](spike_skin.md). The bounded magnetic term drops out on a shrinking circle. For the pulse the integrated excess traction is $\pi^2(-1)^i\int g^2|d_i(\omega)|^2d\omega$. All linear cross terms with the sustained field integrate to zero. The peak-time change in the four leading trace coefficients reaches 50.16% of the initial coefficient. At $t=32$ the largest absolute relative change is below 0.083%.

**The static transverse load remains +0.00707736.** Equal counter-illumination can cancel longitudinal impulse while the same tip loads remain. Fixed paths require the opposite reaction. A finite parent can return the outgoing waves. These calculations establish neither a free pressure balance nor the recovery of a charged excitation on that parent.

The numerical comparison increases basis functions per cut from 10 to 12, decaying modes from 1024 to 2048 and frequency quadrature order from 48 to 64. Reported samples and integrals change by less than $2\times10^{-8}$. The tests separately check time-integrated work and differentiate the real boundary compliance with respect to the cut offset to check the tip force. This is a convergence check, with no physical size, clock or conversion to the parent torque inferred.
