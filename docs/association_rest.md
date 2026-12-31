# Which passing paths stay on one side of the charge zero?

[Author's account of carrying](BHSM_CARRIED_SUPPORT.md) · [Stationary streams](circulation_streams.md) · [History control](contact_history.md) · [Calculation](../src/bhsm/systems/association_rest.py) · [Checks](../tests/test_systems_association_rest.py)

**All the tagged rays are back in the positive half at optical time $\pi$. Only 20.80% by initial optical energy stayed inside throughout.** The stationary flow keeps the region populated while constituents cross it. Continuous residence, presence at the end and association with the seed at a particular passage are three distinct questions in Carberry's account.

Tag the complete optical rays initially in $y>1/2$, the positive signed charge half of the saved smooth winding-five comparison in its stationary normal frame. This solid torus is a diagnostic. No identification with a mouth between seed features, a wall or a particle radius follows. A stationary normal observer at $y$ accumulates $RS(y)\,dt$ in proper time for optical interval $dt$. The rays have no proper clock.

## A return can hide first exits

Write $p=X+Y$, $q=X-Y$ for the [reference orbit projections](timing_orbits.md). They have uniform product probability measure on the square before weighting by $W=1,I,I^{3/4}$. At initial orbital phase $\theta$, stationary paths obey

$$
 2y(t)-1=pq+\sqrt{(1-p^2)(1-q^2)}\cos(2\theta+2t).
$$

The radius repeats at $\pi$, when the point is antipodal. The point and tangent repeat at $2\pi$. In the disk $D:p^2+q^2<1$, the ray crosses the charge zero and spends a length
$$
 L=\operatorname{atan2}(\sqrt{1-p^2-q^2},-pq)
$$
inside per period $\pi$. Outside the disk it stays on the side selected by the sign of $pq$. The grazing set has zero phase volume.

For a crossing orbit with uniform initial phase, the fraction of **all** its phases that start inside and stay until $t$ is $[L-t]_+/\pi$. The fraction inside at both endpoints is $([L-u]_+ +[L+u-\pi]_+)/\pi$ for $u=t\bmod\pi$. This second expression is the overlap of two arcs on the phase circle. For a noncrossing orbit both fractions are the indicator of $pq>0$.

Both populations are even in $p$. Changing its sign interchanges the two halves after a phase shift. Thus initial tags carry exactly half of each total weight. The surviving fraction of that cohort for any $t\ge\pi$ is
$$
 R_W=1-\frac{\langle W\,1_D\rangle}{\langle W\rangle}.
$$
With uniform weight this gives $1-\pi/4$. The other two rows use the [canonical optical weights](formation_inventory.md) for the saved population.

| Initial weights | Stayed through $\pi/2$ | Inside at $\pi/2$ | Stayed through $\pi$ or longer | Inside at $\pi$ and $2\pi$ |
|---|---:|---:|---:|---:|
| Phase volume | 28.8991% | 36.3380% | 21.4602% | 100% |
| Canonical energy | 28.2878% | 35.7791% | 20.7966% | 100% |
| Optical inventory | 28.4290% | 35.9084% | 20.9497% | 100% |

The one-way energy crossing per optical time is $\langle I\,1_D\rangle/\pi=355.03033$ in the saved units. Each crossing ray leaves once per $\pi$ and enters once, giving zero net flux. Multiplying this gross rate by a long time would count repeated exits of the same tags.

## Pressure and directional support

Only crossing rays supply the normal ray pressure at the charge zero, 473.55330 optical units. At the cut $v_r^2=1-p^2-q^2$. Projecting the local sky onto the disk gives pressure $2\langle I\,1_D\sqrt{1-p^2-q^2}\rangle/\pi$, taking the integrand as zero off the disk. The solver checks pressure and one-way flux against direct sky integration. Along each orbit $v_r^2=1-X^2/y-Y^2/(1-y)$. The phase means of $1/y$ and $1/(1-y)$ are $1/|X|$ and $1/|Y|$ away from degenerate orbits. Thus the orbit mean of $v_r^2$ is $1-\max(|p|,|q|)$. The noncrossing orbits supply **5.6433%** of the integrated radial ray pressure.

The [matched preparation](contact_history.md) adds $dP_3(q)$ with $d\simeq75.17875545$. Reversing both projections preserves the residence and pressure tests and reverses the correction. The two histories have identical energy-weighted residence at every time. The nonlinear inventory weighting changes the resident share slightly to 20.9519%.

The [weighted momentum](moving_momentum.md) gives a different distinction. Using $\bar y=(1+pq)/2$, its phase-averaged integrand is $-q(1+p^2)I/4$. Divide this whole-parent moment into noncrossing orbits on both sides and crossing orbits.

| Preparation | Noncrossing | Crossing | Total |
|---|---:|---:|---:|
| Saved | 4.669933 | −0.027818 | 4.642115 |
| Matched | 3.401383 | +1.240732 | 4.642115 |

The disk contribution shifts by $11\pi d/2048$, using disk averages $\langle q^2\rangle_D=1/4$, $\langle q^4\rangle_D=1/8$, $\langle p^2q^2\rangle_D=1/24$, and $\langle p^2q^4\rangle_D=1/64$. The complementary shift has the opposite sign. The distribution of angular momentum can change even when the energy staying inside and the normal pressure agree. These are two different preparations. The comparison supplies no causal proof that one partition controls stability.

## Numerical and analytic checks

At $\pi/2$ the excess positive duration on the first quadrant of $D$ is $\arctan(pq/\sqrt{1-p^2-q^2})$. With $q=\sqrt{1-p^2}\sin b$, its integral over that quadrant is $\int_0^1[(\pi/2)\sqrt{1-p^2}-\arccos p]\,dp=\pi^2/8-1$. This yields the uniform endpoint fraction $1-2/\pi$. For the weighted integrals, polar radius $\cos v$ smooths the disk edge. Split the folded angular and $v$ rectangle into a pair of triangles at their shared corner to resolve the phase singularity. Increasing Gauss orders from 48 to 72 changes each reported entry by less than $2\,10^{-11}$ in absolute units. This checks floating-point convergence on the supplied profiles. A moving metric or marker requires evolving the actual paths and boundary together.
