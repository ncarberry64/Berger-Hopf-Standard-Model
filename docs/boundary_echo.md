# What returns to one moving meridian?

[Study](BHSM_MOVING_BOUNDARY.md) · [One collision](boundary_faces.md) · [Passing sky](circulation_streams.md) · [Calculation](../src/bhsm/systems/boundary_echo.py) · [Checks](../tests/test_systems_boundary_echo.py)

**The first opposition to a moving face need not last.** In a closed, lossless optical comparison the same flow can deliver the energy back on the next encounter. A persistent supply of undisturbed incoming paths would change the result.

## Which surface meets a ray again?

Use one two-sided meridian $\phi=\Phi(\tau)\bmod 2\pi$ spanning $0<y<1$. The opposite half at $\Phi+\pi$ is open. This doubles the undisturbed return time relative to an entire meridian plane. Take the same ideal specular law on each side and fixed optical geometry between encounters. Ignore edge diffraction and the measure-zero set of exactly grazing or rim hits. Let $r=\sqrt y$, $u=p_\phi/E$, $v=p_\psi/E$, $x=u/r$ and $\Omega=\dot\Phi$. The face speed is $r\Omega$.

At rest, after departing the face, a ray has
$$
 e^{-i\Phi}z_1(t)=r\cos t+(\dot r+i x)\sin t
$$
in elapsed time $t$. At $\pi$ the real part is negative. The next encounter is at $T=2\pi$ with identical position and velocity just before reflection as immediately after the previous reflection. Each hit flips $u$. After two hits the full path state recurs. This exact recurrence applies to the static control. At constant $|\Omega|<1$ the unwrapped ray azimuth advances by $2\pi\operatorname{sgn}u$ per free return. The relative azimuth must therefore reach the moving meridian by $T\lceil1/(1-|\Omega|)\rceil$ if no earlier hit occurs. Individual return times can differ.

The normalized spatial volume is $dy\,d\phi\,d\psi/(4\pi^2)$. After integration over $\psi$ the sheet area relative to that volume is $dy/(2\pi r)$. Combine the relative flux $|x-r\Omega|$ with the opposite angular kick on the sheet. With normalized local sky average in angle brackets and incident intensity $I_{\rm in}$, the torque **on the face** is
$$
 \mathcal T=\frac1\pi\int_0^1
 \left\langle\frac{(x-r\Omega)|x-r\Omega|}{1-r^2\Omega^2}\,I_{\rm in}\right\rangle dy .
$$
For the saved asymmetric sky the first static torque is $-5/\pi$. Every path reflects once per $T$ and the net ray angular momentum changes from $-5$ to $+5$. Face impulses of $-10$ and $+10$ alternate, with zero work for a held sheet. The support carries that reaction.

## Why constant rotation cannot continually extract work

For a prescribed constant $\Omega$ both the flight and reflection conserve $K=E-\Omega p_\phi>0$ and $p_\psi$. Since $|p_\phi|\le E$,
$$
 -\frac{K}{1+\Omega}\le p_\phi\le\frac{K}{1-\Omega},\qquad
 \left|\sum\Delta p_\phi\right|\le\frac{2K}{1-\Omega^2},\qquad
 \sum\Delta E=\Omega\sum\Delta p_\phi .
$$
For a closed population with finite integrated $K$, the mean torque and mean power over increasing intervals tend to zero. The result does not demand periodic motion. In rotating coordinates the Hamiltonian is $|p|-\Omega p_\phi$. The finite energy-shell measure is proportional to $K^2(1-\Omega u)^{-3}d{\rm vol}\,d\Omega_v$. Reflection preserves its crossing flux by matching tangential momenta and reversing relative normal velocity in the local rest frame. The complete regular billiard is reversible and preserves phase volume. Distances in the transported square-integrable occupation on that shell are conserved. Individual moments can still dephase. This argument neither excludes transfer to other sectors nor proves convergence of a local observable.

## First-order return for a small change of speed

To isolate the response, take the paired control $I_0=[I(u,v)+I(-u,v)]/2$ using the same saved illumination. It is stationary under reflection at rest. The following calculation concerns only this component. The actual sky also carries the alternating imbalance above. Its torque is even under simultaneous reversal of the motion when acting on the part odd in $u$, by reflection of $\phi$ and linearity in illumination. The static pulses of that part must be accounted for separately, particularly at the switching fronts.

For a small smooth speed on a fixed finite observation interval, let $Z=4I_0+uI_{0,u}+vI_{0,v}$. In outgoing coordinates the reflection law gives $E_{\rm in}/E_{\rm out}=1-2\Omega u+O(\Omega^2)$, $u_{\rm in}=-u+2\Omega(y-u^2)+O(\Omega^2)$ and $v_{\rm in}=v+2\Omega uv+O(\Omega^2)$. Conservation of phase occupation gives the factor $(E_{\rm in}/E_{\rm out})^{-4}$ in the energy-weighted intensity. The new outgoing perturbation is therefore the reflected incident perturbation plus
$$
 D\Omega,\qquad D=2(uZ-y I_{0,u}).
$$
This coefficient is odd in $u$. At first order the flight of this perturbation uses the undisturbed path. It returns to the same $y,u,v$ after $T$, and the next reflection changes its sign. With the face initially stationary, the incident perturbation at time $\tau$ is
$$
 D\sum_{j\ge1}(-1)^{j-1}\Omega(\tau-jT) .
$$

This expansion takes the small-speed limit at fixed elapsed time. For $\Omega=\epsilon f$ with smooth bounded $f$ and bounded total variation, the exact $K$ obeys $\dot K=-\dot\Omega p_\phi$ between hits and is continuous at them. Hence the energy ratio is uniformly bounded even near grazing. The region $|u|\le\epsilon^\alpha$ with $1/2<\alpha<1$ contributes $O(\epsilon^{2\alpha}+\epsilon^2)$ to the torque by integrating $x^2+\epsilon^2$ with $dy=2r\,dr$. Elsewhere the relative angular rate has fixed sign per flight for sufficiently small speed. The hit time differs from $T$ by at most $O(\epsilon^{1-\alpha})$ per return, since the unperturbed angular rate has magnitude at least $|u|$. A bounded number of hits changes $|u|$ by $O(\epsilon)$, so smooth intensity differences divided by $\epsilon$ remain bounded there. The even stationary control removes a zeroth-order jump at the flight fronts. No uniform small-speed expansion over arbitrarily many returns is claimed.

The direct torque coefficient is $-G$ with
$$
 G=\frac2\pi\int_0^1 r\langle |x|I_0\rangle dy \simeq 297.7734363.
$$
On the unit direction sphere $D=2r(4xI_0-\nabla x\cdot\nabla I_0)$. Using $|\nabla x|^2=1-x^2$ and $\Delta x=-2x$, integration by parts gives $\pi^{-1}\int\langle x|x|D\rangle dy=2G$. Consequently
$$
 \mathcal T^{(1)}=-G\left[\Omega(\tau)+2\sum_{j\ge1}(-1)^j\Omega(\tau-jT)\right].
$$
Quadrature at orders 28 and 38 checks the first torque and both response coefficients. An independent finite difference uses the exact inverse moving reflection.

## A work check without a sink

For a compact speed history zero before launch, group all times by their remainder $s$ modulo $T$. The leading work supplied to the even population is
$$
 -\int \Omega\mathcal T^{(1)}d\tau
 = G\int_0^T\left[\sum_{j\ge0}(-1)^j\Omega(s+jT)\right]^2ds .
$$
Two identical speed pulses one return apart give zero net work at this order. Reversing the second pulse gives four times the single-pulse work. An instantaneous damping approximation would give twice the work in either case. This control shows exactly where the history of the returning flow matters. The geometry is prescribed, and the work on a freely reacting boundary and its coupling to a charged state remain open.
