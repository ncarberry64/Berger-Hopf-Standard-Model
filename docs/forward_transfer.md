# What can redirected flow do at a moving surface?

[Forward pressure study](BHSM_FORWARD_PRESSURE.md) · [Moving charge](identity_flux.md) · [Code](../src/bhsm/systems/forward_transfer.py) · [Independent tests](../tests/test_systems_forward_transfer.py)

**Deflection transfers momentum. A surface that moves through a maintained incident population also gives up energy over a return to the same size.** To gain energy on such a return, the excitation needs another source or an incident population whose state has changed. The archived electromagnetic motion shows a second distinction. The field threading a loop can weaken even as its cross section shrinks, because magnetic flux can leave that section.

These are two separate controls. The first uses the [specular collision already studied on a meridian](boundary_faces.md). The second reads the actual electromagnetic state on the [1431 restart](../artifacts/systems/particle_identity_history.json). No mirror or additional population was inserted into the evolution. The identification of optical rays with forward spacetime flow is conditional. The tests concern relative normal motion, on the reference chart with optical speed one.

## Momentum from the directional flow

In a local orthonormal frame let $s$ be the outward direction cosine of a null ray and $w$ the normal speed of the face. Label the interior by $\delta=+1$ and exterior by $\delta=-1$. With incident angular energy density $I_\delta$ per normalized solid angle, the crossing factor is $[\delta(s-w)]_+$, where brackets keep the positive part. A common boost of ray and face preserves their incidence ordering. If the relative normal speed is zero there is no collision.

Transform to the rest frame of the face, reverse the normal momentum and transform back. With $\gamma=(1-w^2)^{-1/2}$ the incoming normal momentum in that frame is $E\gamma(s-w)$. The outward impulse received by the face in the chart is $2E\gamma^2(s-w)$ and its energy gain is $w$ times the impulse. The instantaneous reaction on the ray has the opposite sign. For a locally specular face this gives

$$
 P(w)=\sum_{\delta=\pm1}\int
 \frac{2\delta [\delta(s-w)]_+^2}{1-w^2} I_\delta\,d\mu,\qquad
 d\mu=\frac{d\Omega}{4\pi}.
$$

An unimpeded transmitted part contributes no kick. A fixed reflection fraction may be included in $I_\delta$. For this derivative keep each incident angular distribution fixed in the local chart, including that fraction. The crossing threshold contributes no singular derivative. Then

$$
 \partial_wP=-4\sum_\delta\int
 \frac{[\delta(s-w)]_+(1-ws)}{(1-w^2)^2} I_\delta\,d\mu\le0 .
$$

The restoring sign here is for a **change of velocity**. For a small normal displacement $u$ from a static face, the surface tilts, changing $s$ by $-\boldsymbol\ell_\parallel\cdot\nabla_S u$ with $\boldsymbol\ell_\parallel$ the tangential ray direction. Holding the illumination fixed again, the local linear response is

$$
 \delta P=-D\,\partial_t u-\mathbf b\cdot\nabla_S u,\qquad
 (D,\mathbf b)=4\sum_\delta\int[\delta s]_+ I_\delta
 (1,\boldsymbol\ell_\parallel)\,d\mu,\qquad |\mathbf b|\le D .
$$

Here $D$ damps normal motion. Directional illumination can carry a disturbance along the surface. On a homogeneous periodic face the tilt term has zero inner product with a real displacement by integration by parts. It supplies no positive static stiffness in that test. A spatial gradient of intensity, moving shadow, change in reflection fraction, delayed return or deformation of the ambient geometry requires a further variation. A tilt that changes which rays have access is outside the fixed illumination derivative.

## Required extra work from the same displacement

Allow arbitrary fixed dependence on position and on direction, including unequal illumination from the two sides. On a tube of radius coordinate $x$ write $a=\cos^2 x$, $A=2\sqrt{a(1-a)}$, $w=\dot x$. Integrate over the angles at each $x$. For every trajectory returning to its initial $x$,

$$
 \int A P(x,w)w\,dt
 \le \int A P(x,0)\,dx=0 .
$$

This holds for an outward and return motion even if the two speeds differ greatly. Position-dependent memoryless forces can restore a size while this work is zero or negative. The [measured positive changes of the candidate skin energy](identity_flux.md#pressure-charge-and-energy-on-the-same-moving-cut) require another contribution.

One can quantify how much an immense common pressure would cost in this control. Suppose the reflected incident intensities have an isotropic floor $I_0$ on both sides at every sampled position. The interior and exterior contributions from this floor are $I_0(1-w)^3/[3(1-w^2)]$ and $-I_0(1+w)^3/[3(1-w^2)]$. Their common pressure cancels at rest. Their difference in motion gives an energy loss rate $I_0 A L(w)$ with

$$
 L(w)=\frac{2w^2(1+w^2/3)}{1-w^2}.
$$

For a time segment of length $h$ between endpoints $x_0,x_1$, timelike motion confines $x$ to $[(x_0+x_1-h)/2,(x_0+x_1+h)/2]$ within the chart. Let $A_*$ be the largest $A$ there and $B=\int A\,dt$. Since $Aw=-\dot a$, the even convex function $L$ gives

$$
 \int A L(w)\,dt \ \ge\ B L(\Delta a/B)
 \ \ge\ h A_* L(\Delta a/(h A_*)).
$$

The last inequality uses $B\le hA_*$ and $L(0)=0$. Convexity follows from the positive even powers of $w$ in the series. This needs only the endpoints of each segment. Sum over the saved native samples within each gain interval, using the previously interpolated crossing times at its ends.

| Net charge contour | Same-size interval in optical time | Minimum additional work per tension |
|---|---:|---:|
| 0.25 | 1.91545 to 5.76322 | $0.22050+0.65075\, I_0/\sigma$ |
| 0.50 | 2.29470 to 5.79231 | $0.07509+0.51467\, I_0/\sigma$ |

Here the unit-scale skin energy per tension is $A\gamma$. Values are rounded down on the stored numerical endpoints without a continuum error certificate. Each line tests a different candidate enclosure. They are not two loads to add. A co-moving or returning population can exchange stored energy in ways a maintained sky cannot. The work bound for the fixed part says how much such exchanges must supply if that part is present. It does not set $I_0$.

## What magnetic compression would conserve

Use the same fixed optical metric and the [stored vector potential](circulation_moving.md). Take the section of the tube at fixed $\phi$, forming a disk with rim in the $\psi$ direction. Define $z=1-y$, $b=1-a$ and $H(z)=zp(z)$ where $p$ is the instantaneous vector potential profile. Normalize area and flux by $2\pi$. Choose the flux orientation in which

$$
 S=1-\sqrt{1-b},\quad \Phi=H(b),\quad
 B_\phi=2\sqrt{1-z}\,H'(z),\quad B_\psi=2\sqrt z\,H'(1-z).
$$

Indeed $dS=dz/(2\sqrt{1-z})$, so integration of $B_\phi$ gives $H(b)-H(0)$. The field along the loop averaged over the disk is $\bar B=\Phi/S$. For its moving rim,

$$
 \dot\Phi=b\,\partial_t p(b)+B_\phi(b)\dot S,\qquad
 \frac{d}{dt}\log|\bar B|=\frac{\dot\Phi}{\Phi}-\frac{\dot S}{S}.
$$

The first term in $\dot\Phi$ uses the full derivative of the potential in the evolution, including the response to parent deformation. The canonical field momentum alone differs. If magnetic flux moves exactly with the rim, contraction amplifies $|\bar B|$ in inverse proportion to area. The actual condition for amplification is $\dot\Phi/\Phi>\dot S/S$ when $\Phi\ne0$. At a flux zero use the signed equation. These are optical areas, with no inferred clock or physical size inside the seed.

The three-dimensional reference volume of the tube is $b$ in Haar units. For each magnetic component write $e_i=B_i^2/(2\lambda)$ with the inherited coupling. Its mean obeys

$$
 U_i=\frac{1}{b}\int_0^b e_i\,dz,\qquad
 \dot U_i=\frac{1}{b}\int_0^b\partial_t e_i\,dz
  +\frac{\dot b}{b}(e_i(b)-U_i).
$$

These are component energy densities in the optical frame. The electromagnetic field and the moving surface need separate energy ledgers. Since both magnetic components are tangent, $U_\phi+U_\psi$ is also their contribution to the mean radial Maxwell stress in that frame. It is neither the total Maxwell stress nor a jump.

## Read the existing cuts, with no extra flight

Carry each tube with the summed occupation current, using the [moving balance](identity_flux.md#follow-the-flow-before-fixing-a-charge). The first two markers are the previous 0.25 and 0.50 **total occupations**. Add the next quarter, 0.75, as an exploratory outer marker. It carries about 0.74238 net at this stop. It is not a constant 0.75 charge contour. The final two rows use the two resolved interior zeros of this velocity on $1/2<a<1$ at trip 1431. All rates in the table are fractional changes per unit optical time. The energies refer to squared components, while the flux and field columns refer to magnitudes.

| Marker | $a$ | Volume | Disk area | Flux | Mean field | $U_\phi$ | $U_\psi$ | Sum energy density |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.25 | 0.96339 | +5.182 | +5.231 | +4.902 | −0.329 | −0.318 | +22.735 | +2.219 |
| 0.50 | 0.90295 | +1.580 | +1.621 | −1.438 | −3.059 | −4.954 | +10.595 | −0.396 |
| 0.75 | 0.77322 | −3.020 | −3.228 | −7.396 | −4.168 | −6.503 | +6.367 | +0.045 |
| Outer stationary cut | 0.62794 | 0 | 0 | −7.325 | −7.325 | −9.748 | +7.463 | +0.673 |
| Inner stationary cut | 0.87805 | 0 | 0 | −3.627 | −3.627 | −5.842 | +8.152 | −0.934 |

The compressed disk loses flux faster than it loses area. Its two components change in opposite directions. At fixed instantaneous volume the net magnetic energy density can increase or decrease. All four saved disturbances have these same signs. Replacing the projected velocity zeros with those from the local radial current shifts each latitude by less than $3.2\times10^{-8}$. This is a local consistency test at one time.

Thus the magnetic response of these moving regions depends on what crosses them and which direction it takes. The observation excludes a memoryless law based on this volume alone. It leaves open whether a different physical measure of spacetime compression determines the responding magnetic state. No additional pressure, magnetic transition threshold or physical identification of the toroidal cuts has been fitted.
