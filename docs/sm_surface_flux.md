# How much charge lies inside a round surface?

[Study](BHSM_SM_SURFACE.md) · [Saved histories](../artifacts/systems/equilibrium_history.json) · [Calculation](../src/bhsm/systems/sm_surface_flux.py) · [Tests](../tests/test_systems_sm_surface_flux.py)

**At trip 1152 the measured contrast is 0.89291 across a torus. Every round geodesic ball in the same reference geometry contains less than 0.290 in absolute net charge.** The saved pattern separates the two linked regions very effectively. Its angular symmetry prevents a single ball from surrounding nearly all of one unit occupation while excluding its partner.

Use the [previous working state](BHSM_EQUILIBRIUM.md#resume-from-the-tested-history), including its instantaneous transverse Maxwell data. This is an equal-time measurement. There is no new time evolution, new charge assignment or fit to an electron. Throughout, unit charge means the weight of one occupation in the optical model.

## An obstruction independent of time

On the unit reference three-sphere let $y=|z_1|^2$ in the two complex planes. The [retained column](circulation_moving.md) has density $f(y)$ with normalized Haar integral $N$ close to one. Its partner has density $f(1-y)$ with the same integral. The net density is $\rho=f(y)-f(1-y)$. Each density is unchanged by $(z_1,z_2)\mapsto(-z_1,-z_2)$. A ball of radius at most $\pi/2$ and its antipodal image have disjoint interiors and contain equal amounts of each occupation. Each therefore contains at most $N/2$ of each occupation. Their difference in either ball has magnitude at most $N/2$. A hemisphere contains exactly half of each. Use neutrality and the complementary ball for larger radii.

This bound holds at every time in this angular sector, for any center and any time average. It also applies to any region disjoint from its antipodal image. Refining the radial grid or following this sector longer cannot overcome the symmetry. In contrast, the cut $y=1/2$ separates two **solid tori**. Each includes its own antipodal image. Integrating over $y>1/2$ gives precisely the [half-region contrast](../src/bhsm/systems/loop_launch.py). A local, nearly unit-charge round enclosure on this chart would require changing the spatial dependence. This argument does not exclude a different relation between the optical chart and the physical surface.

## Check every center at the saved endpoint

Expand $\rho(y)=\sum_j b_j P_j(2y-1)$ for the odd scalar degrees $1,3,\ldots,25$. The existing normalized Gauss moments multiply by $\sqrt{2j+1}$ to give $b_j$. For each degree the radial mean about a center with $y=y_0$ satisfies

$$
 u''+2\cot r\,u'+4j(j+1)u=0,\qquad u(0)=P_j(2y_0-1),\quad u'(0)=0.
$$

This follows by integrating the sphere Laplacian over the directions around the center. The angular Laplacian integrates to zero. Multiplying $u$ by $\sin r$ reduces the equation to a harmonic oscillator of frequency $2j+1$. Integrate with normalized shell measure $(2/\pi)\sin^2r\,dr$. The enclosed charge is

$$
 Q(r,y_0)=\sum_j \frac{b_j P_j(2y_0-1)}{\pi(2j+1)}
 \left[\frac{\sin(2jr)}{2j}-\frac{\sin((2j+2)r)}{2j+2}\right].
$$

Use $|P_j|\le1$ and take the sum of absolute summands with the center factor removed at 2049 equidistant radii on $[0,\pi/2]$. The sum of the absolute second derivative bounds of the signed terms is at most $2\sum_j|b_j|/\pi$. Linear interpolation of each signed term therefore adds at most $h^2\sum_j|b_j|/(4\pi)$ to the combined bound for grid spacing $h$. This bounds all intermediate radii. The calculation uses numerical coefficients without interval arithmetic.

| Endpoint | Torus contrast | Example $Q$ at $y_0=1$ | Upper estimate for all balls | Mean pressure of charged pair and Maxwell field |
|---|---:|---:|---:|---:|
| Original continuation | 0.894916 | 0.275062 | 0.289313 | 2.614081 |
| Reconstructed trace | 0.892911 | 0.274730 | 0.289215 | 2.611893 |
| Energy preserved | 0.892912 | 0.274727 | 0.289213 | 2.611827 |
| Finer, energy preserved | 0.892912 | 0.274727 | 0.289213 | 2.611827 |

The example radius is found by a one-dimensional search, with $r=1.127016$ in the finer case. It is a witness, without an assumption of global optimality. A separate check integrates the original spinor density by spherical shells.

## Reconstruct the normal force and electric flux

Center the ball at $(1,0)$. Write $z_1=\cos r+i\mu\sin r$, $|z_2|=\sqrt{1-\mu^2}\sin r$. Here $\mu$ is the direction cosine, uniform on $[-1,1]$. The outward unit normal in the [optical stress frame](circulation_stress.md) has components

$$
 n_y=-\cos r\sqrt{1-\mu^2}/\sqrt y,\quad n_1=\mu/\sqrt y,\quad n_2=0.
$$

The average of the first phase contribution to the electric flux vanishes by oddness in $\mu$. The longitudinal field $E_y=-2\sqrt{y(1-y)}V'(y)$ gives

$$
 Q=\frac{2\sin^2 r}{\pi\lambda}\left\langle
  2\cos r\sin r\,(1-\mu^2)V'(y)\right\rangle_\mu.
$$

This agrees with the integrated spherical charge within $3\times10^{-15}$ at the tested radii. Likewise the mixed radial-phase stress cancels by oddness. The shell mean normal momentum flux is $\langle n_y^2\Pi_{yy}+n_1^2\Pi_{11}\rangle_\mu$. Use the real parts of the Hermitian products in the spinor spatial stress and the instantaneous canonical electric and magnetic fields. In particular, keep the transverse electric field when forming quadratic stresses even though its signed net flux vanishes. The reconstructed stress recovers all four [raw pressure vertices](directional_flow_equations.md) and the integrated trace within $10^{-9}$.

| Finer endpoint, radius | Enclosed charge | Maxwell normal stress | Pair normal stress |
|---|---:|---:|---:|
| $\pi/12$ | 0.01555 | 0.001819 | 1.28409 |
| $\pi/6$ | 0.10199 | 0.002549 | 6.34186 |
| $\pi/4$ | 0.19887 | 0.003396 | 4.25654 |
| $\pi/3$ | 0.26754 | 0.002971 | 3.55758 |
| $\pi/2$ | 0 | 0.001939 | 4.03028 |

These are raw bulk stresses on the undeformed reference chart. A smooth cut reads the same stress when approached from either side. Moving the observation radius samples other parts of the same state. Its slope cannot supply the feedback of a displaced material boundary.

## What a uniform dilation can tell us

Take just the bare Hamiltonian of the charged pair and Maxwell field, with the canonical state fixed. Vary the whole reference radius by a factor $a$ at fixed physical mass. In the old energy units the mass mixing term $M$ is constant. All other terms in this Hamiltonian scale as $1/a$, including the Coulomb energy counted once. Thus

$$
 H(a)=M+(H(1)-M)/a,\quad
 -H'(1)=\int\operatorname{tr}\Pi\,dy,\quad
 \bar p(a)=\frac{H(1)-M}{3a^4}.
$$

The pressure uses the original normalized volume convention. The finer state gives $H(1)=7.83548097$, $M=6.01\times10^{-8}$, $\bar p(1)=2.61182697$ and $-d\bar p/d\log a=10.44731$ at $a=1$. A direct centered variation of the matter matrix and field energy checks the trace. This is one contribution to a **global frozen dilation**. It leaves out the responding parent, evolving canonical data and the independent size of a local region. A [restoring surface law](equilibrium_surface.md) needs the change in the net normal load when the same physical envelope expands and compresses.

The immediate spatial test is to permit phase-dependent charge densities, retain the total neutral inventory and locate a local envelope using the fields. Its spherical flux and stress must then be measured on the same region as the pressure response. The scalar measurement above gives a control for that extension.
