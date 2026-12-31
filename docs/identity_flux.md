# How charge and electric pressure travel together

[Particle identity](BHSM_PARTICLE_IDENTITY.md) · [Transport calculation](../src/bhsm/systems/identity_flux.py) · [Tests](../tests/test_systems_particle_identity.py) · [Numbers](../artifacts/systems/particle_identity.json)

## Two currents and one moving surface

Use $y=|z_1|^2=\cos^2 x$ on the reference optical three-sphere. After integrating over the angles the volume element is $dy$ with total volume one. The region $y\ge a$ is a tube surrounding the $z_1$ circle. Increasing $x$ expands the tube. Define $A=2\sqrt{a(1-a)}$ so that $\dot x=-\dot a/A$. All rates refer to the stored optical clock.

In the [saved pair](circulation_moving.md), write $f(y)=|U|^2+|D|^2$, summed over both mass components. Its compensating occupation is $g(y)=f(1-y)$. With $F=\int_a^1 f\,dy$, $G=\int_a^1 g\,dy$, define

$$
 M=F+G,\quad Q=F-G,\quad s=f+g,\quad \rho=f-g .
$$

Each occupation has the same conserved norm close to one. $M$ counts both positively. It is an occupation label and has no mass units. $Q$ is the signed occupation contrast in the positive added-column convention. The total charge of the parent is zero. There is no separate surface charge in this calculation.

Define currents toward $y=1$ by $J_f(a)=\partial_t F|_a$, $J_g(a)=-J_f(1-a)$ and $j=J_f-J_g$. The minus sign follows from reflection and constant norm. The moving balance is

$$
 \dot F=J_f-\dot a f,\quad \dot G=J_g-\dot a g,\quad
 \dot M=J_f+J_g-\dot a s,\quad \dot Q=j-\dot a\rho .
$$

This is a continuity identity for the **projected** dynamics. Expand the degree 25 density in shifted Legendre polynomials and integrate its exact instantaneous derivative from the stored Hamiltonian including the shape, fields and angular shift. Integrate from $a$ to 1 at fixed time before including motion of the lower limit. Local conservation before projection needs a separate check below.

At $a=1/2$, $\rho=0$, $J_g=-J_f$. No finite velocity can remove a nonzero $j$ there. For a smooth angle-dependent displacement from that cut, the velocity term still integrates to zero. At the two original saved states the required change is positive at 1174 and negative at 1430.

| Trip | $Q$ | $\dot Q$ at the dividing cut | Smallest possible larger crossing rate in magnitude | $\partial_y\rho$ |
|---|---:|---:|---:|---:|
| 1174 | 0.839365 | +0.338994 | 0.169497 | 6.91193 |
| 1430 | 0.914209 | −0.599867 | 0.299934 | 1.29910 |

The positive density slopes make these strict local maxima at frozen field. [Shape variations](identity_pressure.md#check-charge-on-an-exactly-volume-preserving-deformation) show the quadratic charge penalty. At the second stop even changing shape arbitrarily cannot keep the initial amount through the next trip.

## Follow the flow before fixing a charge

For any regular cut with $s>0$ define the velocity $u=(J_f+J_g)/s$. It is the unique velocity preserving $M$. It also minimizes the larger absolute occupation crossing at each point in time. Define $D=gJ_f-fJ_g$. For any speed $v$,

$$
 g(J_f-vf)-f(J_g-vg)=D,\quad
 \max(|J_f-vf|,|J_g-vg|)\ge |D|/s .
$$

At $v=u$ the two crossings are $D/s$ and $-D/s$, attaining the bound. This prescription requires no target value of $Q$. It uses both occupation currents. It is a diagnostic following their sum, with no established identification of that sum with the local velocity of spacetime.

The equation for departure from a common carried state follows immediately,

$$
 (\partial_t+u\partial_a)Q=2D/s,\qquad Q=M-2G.
$$

The change of the local charge is exactly twice the opposite of the change of enclosed compensation. For the winding-five basis, $g(y)=O((1-y)^5)$ near the seed circle, giving $G=O((1-a)^6)$. If $f(1)>0$, then $M\sim f(1)(1-a)$ and the fractional loss $2G/M=O((1-a)^5)$. This gives a geometric reason for a well separated inner region. It relies on the winding and angular sector already present. At a node of the leading amplitude the fractional estimate must be reconsidered. Taking the radius to zero also takes the enclosed occupation to zero.

## Work backward from a required net charge

For $\rho\ne0$ the implicit function theorem gives a unique local velocity for a tube with constant $Q$. Its difference from the previous velocity and its two crossings are

$$
 v_Q=\frac{j}{\rho},\quad v_Q-u=\frac{2D}{s\rho},\qquad
 J_f-v_Q f=J_g-v_Q g=-\frac{D}{\rho}.
$$

Thus both contributions can cross together with a nonzero rate. A sealed pair requires $D=0$. Constant charge permits renewal. With $\rho$ small the motion needed to prevent net loss can become arbitrarily fast. A regular timelike reference tube requires $|v_Q|<A$. Interchanging both occupations at a fixed cut reverses $Q$ and $j$ together, leaving the two velocities intact. A coordinate reflection that also transforms the region preserves the measured charge. The calculation distinguishes a change of the source from a change of view. It does not select a charge sign at formation.

Use a quarter and a half of **one** nominal occupation as diagnostic levels for both constructions. The full pair has total occupation close to two. The tables give the original arm on the finer grid. Roots are unique on $a>1/2$ at every sample of both tests. Sampled speed bounds do not certify the continuous path.

| Occupation kept fixed | Measured net charge | Largest fractional deficit | Largest $\lvert\dot x\rvert$ |
|---|---:|---:|---:|
| 0.25 | 0.2495841 to 0.2499998 | 0.1664% | 0.815 |
| 0.50 | 0.4932367 to 0.4999494 | 1.3527% | 0.576 |

| Charge kept fixed | Largest $\lvert\dot x\rvert$ | Integrated absolute crossing of each occupation | Mean required $P/\sigma$ weighted by area |
|---|---:|---:|---:|
| 0.25 | 0.815 | 0.00234 | 3.8091 |
| 0.50 | 0.627 | 0.07197 | 2.1583 |

Absolute crossings count repeated passages, so they do not count distinct constituents. On the native grid the inner and outer charge cuts stay separated by at least 0.0506 in $y$. The intervening layer carries 0.25 with Maxwell energy between 0.00004987 and 0.0011093 in the optical normalization. The stored energy includes the radial field and both transverse fields. It excludes the separate energy of the deformed parent. No source-free range of equivalent surrounding measurements has been demonstrated.

## Can neighboring observers agree without knowing the boundary?

There is a tradeoff even at one instant. A timelike tube keeping $Q$ fixed must satisfy

$$
 |j|=|\dot a|\,|\partial_a Q|\le A\,|\partial_a Q| .
$$

Where net current crosses a fixed latitude, reducing sensitivity to the location of the cut increases the speed required to follow that charge. First-order insensitivity to all small displacements requires $\rho=0$ there and hence $j=0$ if the amount is also to persist. The central cut fails this second condition at both saved times. The two constant-charge cuts retain nonzero sensitivity. The sampled minima of $|\partial_a Q|$ are 3.16048 and 1.79249 for the quarter and half tests on the original history.

There is a stronger exact statement about this representation. An open interval of cuts with the same $Q$ requires $\rho=0$ throughout that interval. Here $\rho$ is a polynomial at every time. Vanishing on an interval implies vanishing everywhere and $Q=0$. Thus **no nonzero exact plateau of enclosed charge exists** in this finite sector. This still permits approximate agreement over a specified resolution, agreement after accounting for the charge between cuts, or an independently selected physical boundary. The proof applies to these rigid toroidal cuts and their finite polynomial profiles.

## A bound for every shape

For any measurable region $R$, including disconnected regions and all possible angular distortions, neutrality gives

$$
 |Q(R)|\le C(t)=\tfrac12\int_0^1|\rho|\,dy .
$$

Taking the region of positive density attains the bound with unrestricted shape. A constant local amount through the trip cannot exceed $C$ at even one time. This test allows the observer to choose a different best region at each instant, with no cost, velocity limit or spatial regularity. It also bounds the magnitude of any signed net occupation in a region when the sign convention is reversed.

Integrate the signed polynomial between its real roots. The number of interior roots ranges from one to five. Check the minimum independently by partitioning $[0,1]$ into 256 intervals and applying

$$
 C\le \tfrac12\sum_I\sqrt{|I|\int_I\rho^2\,dy}.
$$

A 26-node Gauss rule on each cell integrates the degree 50 square in exact arithmetic. At phase $75/384$ all five histories give upper estimates below 0.73130. At $151/768$ the original history gives 0.730873 by the roots and an upper estimate 0.730913 by the cells. This excludes 0.75 on those numerical states even with unrestricted shape. It leaves smaller charges and different physical identifications open. These are floating-point results for this history.

A separate speed obstruction appears even below this bound. At phase $119/384$ both solutions with $Q=0.70$ have $|\dot x|=1.10627$ on the reference chart. These are the only two roots, near 0.26146 and 0.73854. Both exceed the reference speed limit. This example was identified after examining the trajectory and checked on all four disturbances and the refined original. It applies to tubes of constant latitude, with no claim about other shapes.

## Pressure, charge and energy on the same moving cut

The longitudinal electric flux follows from the stored scalar constraint. Write $\lambda$ for the optical coupling. With the outward orientation the radial field and magnitude of its tensile stress obey

$$
 A E_{\rm out}=\lambda Q,\qquad
 \tau_E=\frac{E_{\rm out}^2}{2\lambda},\qquad
 A^2\tau_E=\frac{\lambda}{2}Q^2 .
$$

The contribution to the spatial normal Maxwell stress is $-\tau_E$. The parallel electric component is unchanged by a boost along the normal. One must still transform the transverse fields and include the matter and environmental terms for the full load. Along the occupation flow,

$$
 (\partial_t+u\partial_a)(A^2\tau_E)=2\lambda QD/s .
$$

Thus the same relative current that changes the charge changes this part of the stress. At fixed $M=0.25$ and $0.50$ the minimum values of $2A^2\tau_E/(\lambda M^2)$ are 0.99668 and 0.97313. At fixed $Q$ the longitudinal tension is entirely a function of size. Its value on a cut is a bulk stress. A wall feels a pressure difference, and the smooth fields have equal limits on both sides.

To ask whether a regular positive-tension skin can follow either motion, specialize the [normal balance](identity_pressure.md#derive-the-moving-normal-force) to unit scale. Put $w=\dot x$, $\gamma=(1-w^2)^{-1/2}$ and $p=A\gamma w$. The outward applied load $P$ must satisfy

$$
 \frac{d p}{dt}+\frac{2(2a-1)}{\gamma}=A\frac{P}{\sigma},
 \qquad
 \frac{d(A\gamma)}{dt}=A w\frac{P}{\sigma}.
$$

These equations use area divided by total reference volume and energy divided by the same volume times tension. They are inverse tests. No surface tension, pressure history or body force was added to the five trajectories.

**First test, sign of the impulse.** For endpoints separated by $h$, without assuming an interpolation between them,

$$
 \Delta p-2h\ \le\ \int_t^{t+h} A\,P/\sigma\,dt\ \le\ \Delta p+2h .
$$

Divide the optical trip of length $2\pi$ into 64 pieces. For the half-charge tube on piece 31 counting from zero, the impulse is above +0.3495. On piece 34 it is below −0.6130. The half-occupation tube gives bounds near +0.34765 and −0.55759 respectively. Both quarter tests also require both signs. The signs persist on all four other histories. This rules out zero or one-signed **net** pressure for a skin following these data. A positive environmental pressure on both sides can still give a reversing difference. These bounds assume regular timelike motion between the measured endpoints.

**Second test, work at equal size.** Any single-valued pressure $P(a)$ has zero integrated work between visits to the same $a$, since $Aw=-\dot a$. Adding strictly passive drag can only lower the ending energy. Use cubic Hermite interpolation of $a,\dot a$ at $a=0.95$ for the quarter tests and $a=0.90$ for the half tests. Compare ordered pairs of visits on the finer history.

| Carried quantity | Largest rise in $A\gamma$ | Largest fall in $A\gamma$ |
|---|---:|---:|
| Occupation 0.25 | +0.21903 | −0.21344 |
| Charge 0.25 | +0.22031 | −0.21471 |
| Occupation 0.50 | +0.06918 | −0.06864 |
| Charge 0.50 | +0.07510 | −0.07335 |

These values compare different return intervals. The half-charge tube's total work over the whole trip on the native grid is only −0.000251. A small total can hide substantial exchange. A fixed-charge radial electric stress by itself would be size-only even if supplied on just one side. In a physical skin interpretation some other degree of freedom would have to supply work and take it back. The moving parent has such degrees of freedom. Their local traction on the child remains unselected. A diffuse pattern would need a balance integrated through its actual thickness instead.

## Verification and limits

The projected equations supply exact instantaneous integrated rates up to roundoff. Using the independent [scalar potential reconstruction](sm_surface_flux.md) on moving cuts verifies Gauss flux and the two relative rates within $10^{-9}$. Integrating signed crossing over the finer trip agrees with the change of enclosed compensation within $2\times10^{-10}$. The second time grid bisects the previous outgoing spline and tightens the time integration tolerance tenfold. Shared-time charge observations agree to $10^{-9}$. Extra samples resolve a slightly lower minimum. The native history remains the continuation point.

For a local comparison, the free radial principal term maps the lower spinor to the upper with coefficient $-2\sqrt{y(1-y)}$ on the derivative. The [strain variation](../src/bhsm/systems/directional_vertices.py) adds $+2h_{rr}\sqrt{y(1-y)}$ by integration by parts. Before projection the single-column current toward larger $y$ is therefore

$$
 J_{f,\rm loc}=4\sqrt{y(1-y)}(1-h_{rr})
 \operatorname{Im}(U_0^*D_0-U_1^*D_1).
$$

The maximum single-column discrepancy over the native spatial nodes and time samples is $7.25\times10^{-6}$ in the original history. For the two fixed-charge paths the net discrepancies stay below $5.4\times10^{-6}$. The [angular product check](identity_angular.md#read-the-saved-cuts) shows why even a small absolute error can dominate a weak signal. Refining the time grid leaves the radial truncation in place. No continuum stability, empirical charge, selected material boundary or measured mass follows from these numbers.
