# Which redirected paths restore an electron-sized loop?

[Study](BHSM_FORWARD_PRESSURE.md) · [Tube calculation](../src/bhsm/systems/forward_tube.py) · [Checks](../tests/test_systems_forward_pressure.py) · [Existing shape criterion](identity_pressure.md)

**The direction of the returning flow can turn a destabilizing pressure response into a restoring one at exactly the same initial pressure.** The initial energy, momentum and entire stress tensor can agree everywhere. This result concerns a regular optical tube with a reflecting interface. The physical meaning and strength of that contact remain open. No physical length is assigned.

## What needs to change

Let $y=|z_1|^2=\cos^2 x$ and take the inside to be $y\ge a$. Write $c=\sqrt a$, $b=\sqrt{1-a}$. Use the reference radius for length, light travel time across that radius for time and $\sigma/L$ for the pressure unit when comparing with tension $\sigma$. The [previous result](identity_pressure.md#test-shape-during-motion) gives the bare linear stiffness of a stationary tube under an angularly uniform balancing load,

$$
 K_{mn}=(m^2-1)/a+(n^2-1)/(1-a).
$$

For $a=1/2$ equal pressures balance the curvature. Size has stiffness $-4$. Both first shape harmonics have stiffness $-2$, each with sine and cosine components. At other latitudes a separate balancing difference is needed, so only the response coefficients are compared there.

Trapping free paths inside the tube alone cannot supply the missing boundary force. Use the conserved labels $X=c u,Y=b v$ at impact, with $u,v$ the two tangential velocity components. On a free path with the same labels the radial speed satisfies

$$
 v_r^2=1-X^2/y-Y^2/(1-y)
       =(y-y_-)(y_+-y)/[y(1-y)].
$$

For a path confined to $y\ge a$ we have $y_-\ge a$. At $y=a+\delta$ this gives $|v_r|\le\sqrt{\delta/y}$. Integrating $v_r^2$ over that band of sky bounds the pressure by $I_{\max}(\delta/y)^{3/2}/3$ for bounded intensity. Both the pressure and its first slope vanish at the edge. A smooth common population crossing an imaginary surface also has no pressure jump. We therefore test the existing [elastic redirection law](boundary_faces.md) on a two-sided tube. This is a separate comparison, with **no new mirror in the archived evolution**.

## Where a deflected path comes back

Both sides initially have the same nonnegative intensity $F(X,Y)$ per normalized solid angle. The labels are conserved on [complete great circles](circulation_streams.md) and at radial reflections of the resting tube. Let $\mu>0$ be the absolute normal direction cosine, with $\mu^2+u^2+v^2=1$. At zero initial angles the inward departure has

$$
 z_1(t)=c\cos t+(b\mu+i u)\sin t,\qquad
 z_2(t)=b\cos t+(-c\mu+i v)\sin t .
$$

Put $D=c^2-b^2\mu^2-u^2$, $H=2cb\mu$ and $S=\sqrt{D^2+H^2}$. Then $|z_1|^2-a=\sin t(H\cos t-D\sin t)$. The first subsequent hit occurs at $T=\operatorname{atan2}(H,D)$ with phases

$$
 e^{i\alpha}=(D+2b^2\mu^2+2i b\mu u)/S,\qquad
 e^{i\beta}=(D-2c^2\mu^2+2i c\mu v)/S .
$$

For the outer departure the time is $\pi-T$ and the phases are $-e^{-i\alpha},-e^{-i\beta}$. These results follow from the second intersection, including the sign of the real part. In particular the **sum of the two complementary flight times is $\pi$** in this clock for every nongrazing direction. No intensity appears. This compares two departures, not two accessible legs of one ray across an impermeable surface.

## How motion and tilt alter the returning pressure

Perturb $x$ by $\xi e^{zt+i(m\phi+n\psi)}$ with $\operatorname{Re}z>0$. For one ray write $\theta=m\alpha+n\beta$, $Z=4F+X F_X+Y F_Y$ and $J=mF_X+nF_Y$. Let $\epsilon=1$ for incident rays from inside, $-1$ for incident rays from outside. Inverse reflection at a specified outgoing direction gives, through first order,

$$
 E_{\rm in}/E_{\rm out}=1+2\epsilon\mu\dot\xi,\qquad
 \Delta(X,Y)_{\rm in}=-2\epsilon\mu[(X,Y)\dot\xi+(\xi_\phi,\xi_\psi)].
$$

Here the mode factor is understood in $\xi$. Tangential momentum changes because the normal tilts. The inverse fourth power of the energy ratio converts phase occupation into outgoing intensity. The added outgoing intensity is $-2\epsilon\mu(zZ+iJ)\xi$. As $F$ is constant along each unperturbed flight, the returning disturbance acquires a factor $r=\exp(-zT-i\theta)$ per trip. Starting with no independent incident disturbance gives the sum $r/(1-r)$. This is a causal linear response about a stationary preparation, without an assumed independent clock for each direction.

Take outward pressure as inside minus outside. For $d\nu=d\Omega/(4\pi)$ on the incident hemisphere the fresh velocity and tilt terms of [one impact](forward_transfer.md) reduce by integration by parts to $-2\int\mu^3(zZ+iJ)\xi\,d\nu$ on each side. For instance, $\int\mu^3 F_X\,d\nu=(2/c)\int\mu uF\,d\nu$ using $d\nu=du\,dv/(4\pi\mu)$. The two background pressure derivatives from sampling another latitude cancel because both populations match. Combining the fresh and previously deflected contributions gives

$$
 \delta P=-\mathcal K_{mn}(z)\xi,\qquad
 \mathcal K_{mn}(z)=2\sum_{\rm sides}\int_+\mu^3(zZ+iJ)
          \frac{1+r}{1-r}\,d\nu .
$$

The optical load multiplies $L/\sigma$ in the mode equation $z^2+K_{mn}+(L/\sigma)\mathcal K_{mn}(z)=0$. Uniform forward flow supplies no numerical value of this ratio.

## An immense uniform pressure can slow growth

For isotropic $F=I$, the size response as $z\downarrow0$ is $16 I\int\mu^3(1/T+1/(\pi-T))d\nu>0$. For a first angular mode the phase is nonzero modulo $2\pi$ almost everywhere. The slow response vanishes. The bound $z\coth(zT/2)\le z+2/T$ suffices for real $z>0$, since $\sin T=H/S$ and $\mu^3/T$ is integrable. The same holds for the outer time. When averaging over signs, the real factor is $z\sinh(zT)/(\cosh(zT)-\cos\theta)$. It increases with positive $z$ since the worst derivative numerator occurs at $\cos\theta=1$ and reduces to $(\cosh(zT)-1)(\sinh(zT)-zT)$. Thus each first mode at the central tube has one positive real growth rate for every finite $I L/\sigma$. The [calculation](../artifacts/systems/forward_pressure.json) gives 0.67604, 0.15409 and 0.03366 for the diagnostic ratios 1, 4 and 16. High pressure can hide growth on a short observation interval.

## A directional population that can restore both first harmonics

For the real, in-phase part at small positive $z$, only the component even in $X$ and $Y$ contributes to either first harmonic. Write that part as $F_e$. The interior angular factor for the first mode is $\cot(\alpha/2)$ and its partner from the other side is $\tan(\alpha/2)$. Their sum is $2/\sin\alpha$. The analogous identity holds for $\beta$. This gives

$$
 \mathcal K_\phi(0)=\frac{2}{b}\int_+\mu^2 S\,\frac{F_{e,X}}{u}\,d\nu,
 \qquad
 \mathcal K_\psi(0)=\frac{2}{c}\int_+\mu^2 S\,\frac{F_{e,Y}}{v}\,d\nu .
$$

The expressions extend across zero tangential speed by continuity for the even polynomials used here. The finite-$z$ slope term is bounded by its absolute zero-rate cotangent expression on each side. Odd occupation can also drive a response shifted in angle. The in-phase test alone cannot establish stability of a general circulating sky.

Use the lowest symmetric nonconstant even comparison $F=I+D_2(X^2+Y^2)$ with $I,D_2>0$. This is a family of conserved path weights, not a fitted physical distribution. At the central tube,

$$
 \mathcal K_\phi(0)=\mathcal K_\psi(0)
 =4D_2\int_+\mu^2S\,d\nu \simeq 0.517328D_2 .
$$

A bulge changes the labels feeding later impacts. When intensity rises toward higher conserved angular momentum, those returning paths press the displacement back. Overcoming the negative first-mode stiffness requires $D_2 L/\sigma>3.86602$ in this family. The threshold is numerical. The size load is bounded below by $8I/\pi$ since $1/T+1/(\pi-T)\ge4/\pi$. Increasing only $I$ cannot change the first-mode threshold.

**Check the full linear delay.** For $D_2\le2I$, the pressure response divided by $z$ after subtraction of its static pole has nonnegative real part for $\operatorname{Re}z>0$ in the size and first modes. Here is the sign argument. Expand the hyperbolic cotangent $(1+r)/(1-r)$ in paired simple poles $2/[T(z-i\omega_j)]$ where $\omega_j=(2\pi j-\theta)/T$. This follows from the logarithmic derivative of the product for $\sinh$, with symmetric pairing. Multiplication by $Z+iJ/z$ gives nonzero-frequency residues proportional to $Z+J/\omega_j$. The residual pole at zero has coefficient given by the static response. Pairing opposite ray directions cancels imaginary constants. For size, $J=0$, and the zero-frequency flight pole contributes the size term above.

For the first $\phi$ mode, the angular advance on either leg has the sign of $u$ and magnitude at most $\pi$. This follows from the argument of $z_1(t)$ on a segment shorter than $\pi$. Its magnitude is at least $T|X|$ because the angular speed is $X/y(t)$. Thus $|\omega_j|\ge |X|$ and $|J/\omega_j|\le2D_2$. For the other first mode replace $X$ by $Y$. With $Z\ge4I$ all these residues are nonnegative. After the static pole is removed the paired terms have nonnegative real part. The paired expansion converges off the imaginary axis and the hemisphere integral is finite for positive real part. A mode with positive combined static stiffness therefore has no growing exponential solution. Divide its characteristic equation by $z$ to obtain $z$ plus a positive stiffness divided by $z$ plus that passive remainder.

Consequently **$D_2\le2I$ and $D_2L/\sigma>3.86602$ suffice numerically for the size and four first real shape components at the balanced central tube**. The exact threshold is $2/(4\int\mu^2 S\,d\nu)$. These hypotheses also imply $I L/\sigma>\pi/2$ for size. This test covers neither all higher modes nor nonlinear restoration, damping, a moving base trajectory or formation. Specular reflection of an unperturbed isotropic sky cannot on its own prepare this directional population.

## What the existing BHSM state selects

The [stationary stream calculation](circulation_streams.md) saved its stress and bounds. Its angular polynomial is reconstructed from the existing solver because the coefficients were not in the archive. The central pressure agrees with the archived value. We also freeze the two initial charge latitudes from the previous [identity study](identity_flux.md) only to assess geometric sensitivity. The stationary comparison does not supply the physical paths of the moving 1431 state.

| Reference $a$ | Pressure on each side | Size load slope | First $\phi$ slope | First $\psi$ slope |
|---|---:|---:|---:|---:|
| 0.5 | 473.5533 | 3716.69 | −1.53909 | −1.53909 |
| 0.90555 | 471.9139 | 5917.03 | −30.73085 | +0.00724 |
| 0.96437 | 471.2386 | 8928.85 | −62.07138 | +0.00621 |

The existing stationary sky fails the restoring sign test for at least one direction on each cut. Multiplying its intensity by any positive compression factor preserves that sign.

### An exact ambiguity in the gravitational source

Keep the full signed angular distribution and change only the weight of

$$
 H_4(X,Y)=\tfrac12[P_4(X+Y)+P_4(X-Y)] .
$$

At each position $X\pm Y$ is the projection of the unit sky onto a unit Hopf direction. Orthogonality of degree four to every polynomial of degree at most two makes this change invisible to the entire local energy, momentum and stress tensor. The pressure, stationary gravitational source and electric preparation all remain unchanged. The function is constant along free flights and resting reflections, with $|H_4|\le1$. Both $F\pm d H_4$ are nonnegative for all $0\le d\le259.72633$ by the existing coefficient bound. This is a sufficient interval, with no optimization against the outcome.

At the center $S$ is invariant under $u\leftrightarrow v$. Pairing these directions reduces the change of either shape slope per unit $d$ to

$$
 \frac52\int_0^1 \mu^2(4-7\mu^2)\langle S\rangle_{\rm azimuth}\,d\mu .
$$

Since $\mu\le S\le(1+\mu^2)/2$, split the integral at $\sqrt{4/7}$. Upper and lower estimates are −0.33027 and −0.41973 with outward rounding. Numerical quadrature gives −0.372492. At the ends of the guaranteed interval the aligned shape slopes are approximately **−98.29 and +95.21 at the same pressure of 473.55**. This demonstrates the missing information, without promoting the positive example to a stable electron. The fourth angular moment is a discriminator for this pair of histories. Other moments can also contribute.

The [tests](../tests/test_systems_forward_pressure.py) check both great-circle intersections, exact stress cancellation, differentiated reflection, explicit repeated hits, the static reduction and the sign of the delay remainder. Increasing the quadrature from 64 to 128 polar nodes with four times as many azimuths changes the tabulated load coefficients by less than $2\times10^{-6}$. The growth calculation uses 128 and 240 polar nodes. These are numerical comparisons without interval certification.
