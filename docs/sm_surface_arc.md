# Can charge concentrate while the winding stays fixed?

[Study](BHSM_SM_SURFACE.md) · [Spatial flux](sm_surface_flux.md) · [Angular calculation](../src/bhsm/systems/sm_surface_arc.py) · [Meridian calculation](../src/bhsm/systems/sm_surface_face.py) · [Tests](../tests/test_systems_sm_surface.py)

**Yes in a comparison on one slice.** The saved motion averages over precisely the angle that distinguishes different points on the loop. Releasing that restriction admits much larger charge in a round region without changing the two total canonical rotation numbers. The pressure of the actual parent meridian has a component in this angular sector. We have yet to derive how it reaches the charged flow.

## A lower bound on angular resolution

Use the same smooth frame on the unit reference three-sphere as the [stationary comparison](circulation_moving.md). A Hopf orbit is $z\mapsto e^{i\theta}z$. A ball centered on $z_0$ of angular radius $x\le\pi/2$ cuts each orbit in an interval satisfying $\operatorname{Re}(e^{i\theta}z_0^\dagger z)\ge\cos x$. Its length is at most $2x$. A scalar component supported on $N$ consecutive Fourier frequencies along that orbit has fraction at most $\lambda_{\max}(C)$ in the interval, where

$$
 C_{jk}=\frac1{2\pi}\int_{-x}^{x}e^{i(j-k)\theta}d\theta
 =\begin{cases}x/\pi&j=k,\\
 \sin((j-k)x)/(\pi(j-k))&j\ne k.\end{cases}
$$

Translation only conjugates the matrix by phases. Shortening the interval reduces its quadratic form. Sum over components and then over orbits. The bound holds for each unit occupation, hence also for the absolute difference of two occupations. Frequencies are counted in this fixed frame per component, allowing a different starting frequency on each. A change of frame requires transporting the basis too. For any finite $N$ and $x<\pi$, equality to one would require a nonzero trigonometric polynomial to vanish on an open arc, which is impossible.

Take the measured torus contrast 0.892912 as a demanding **comparison**, without identifying it with the physical charge. The minimum consecutive bandwidth that could reach that amount in a ball is as follows.

| Angular radius | Necessary bandwidth | Best fraction one step below | Best fraction at this width |
|---:|---:|---:|---:|
| 30° | 8 | 0.85135 | 0.89880 |
| 45° | 6 | 0.88073 | 0.93529 |
| 60° | 4 | 0.79814 | 0.90703 |
| 90° | 3 | 0.81831 | 0.95016 |

This bound alone does not ensure a compatible spinor, a favorable radial distribution or separation from the other occupation. At a hemisphere even two adjacent powers are insufficient. The earlier [fourfold shifts](selection_escape.md) preserve antipodal symmetry because every change of angular power is even. Some opposite-parity interference is required to escape the half-charge bound.

## Redistribute both occupations together

Use $y=|z_1|^2$ and $\phi=\arg z_1$. Start from the **actual** two columns at the saved endpoint, in the gauge of the [radial model](selection_radial.md). Rotate the test axis to $\phi=0$. Multiply both columns by

$$
 F=\frac{(1+\epsilon(2y-1)\operatorname{Re} z_1)^k}
 {\sqrt{\langle(1+\epsilon(2y-1)\operatorname{Re} z_1)^{2k}\rangle_\phi}},
 \qquad |\epsilon|<1 .
$$

This test uses the lowest odd angular coordinate times the existing sign-changing latitude. It is smooth and positive. Winding is preserved wherever originally defined. At each latitude the azimuthal mean of $F^2$ is one. Each occupation keeps its norm and radial marginal. The columns remain orthogonal because their second-angle eigenvalues differ. The first canonical rotation acquires a possible term proportional to $\int F\partial_\phi F\,d\phi=0$. Its symmetric Fourier shifts cancel in the mean. The other rotation is unchanged. The longitudinal field must be solved again. Its contribution to the total canonical rotation follows the Gauss cancellation in the [earlier angular comparison](selection_escape.md). Keep the existing invariant transverse data fixed for this test.

The net density is now $F^2\rho(y)$. At each of the four endpoints the polynomial $\rho/(2y-1)$ is positive. We checked the Legendre quotient on 4097 points and deducted the maximum half-cell change using $\sup|P'_j|\le j(j+1)/2$ on $[0,1]$. The smallest lower estimate exceeded 1.44. Thus the old torus contrast is also the integral of the positive part. No modification of this common positive form can put a larger net amount in any region. As $k$ increases for fixed positive $\epsilon$, the angular weight concentrates near $\phi=0$ on the positive side and near $\pi$ on the negative side. Dominated convergence gives the torus contrast as the limiting hemisphere flux. Extremely narrow peaks can carry large gradients. This limit has no automatic physical realization.

For each $y$ integrate over $\sqrt y\cos\phi\ge\cos x$ to get the charge in the ball around $(1,0)$. Use $\epsilon=1/2$ and the displayed powers as controls. Reversing $\epsilon$ moves the pattern by half a turn, preserving its energy. This rotates a charge distribution. It does not convert an electron into a positron.

| Power $k$ | 30° | 45° | 60° | 90° | Added longitudinal energy |
|---:|---:|---:|---:|---:|---:|
| Unmodified | 0.1020 | 0.1989 | 0.2675 | 0 | 0 |
| 1 | 0.1812 | 0.3310 | 0.4359 | 0.2477 | 0.000236 |
| 2 | 0.2519 | 0.4430 | 0.5676 | 0.4231 | 0.000668 |
| 4 | 0.3518 | 0.5881 | 0.7164 | 0.6166 | 0.001398 |
| 8 | 0.4694 | 0.7262 | 0.8239 | 0.7765 | 0.002286 |
| 16 | 0.5900 | 0.8208 | 0.8715 | 0.8629 | 0.003149 |

## Account for the new electric field

The old Gauss source occupies only angular order zero. The change has orders $m=\pm1,\ldots,\pm2k$. On the unit reference slice expand $\rho(F^2)_m$ on the orthonormal radial functions $\sqrt{2j+m+1}\,y^{m/2}P_j^{(0,m)}(2y-1)$ for $m>0$. With coefficients $a_{jm}$, the [earlier scalar inverse](selection_escape.md) gives

$$
 \Delta E_{\rm G}=\lambda \sum_{m=1}^{2k}\sum_{j\ge0}
 \frac{|a_{jm}|^2}{(2j+m)(2j+m+2)} .
$$

The conjugate modes remove the factor of one half. There is no cross term with the old field. This positive cost is in the existing optical units. The added source cannot pay it through its own longitudinal energy. The comparison of 48 and 68 radial terms, with 180 and 260 quadrature points respectively, changed the reported cost by less than $2\times10^{-15}$. The residual norm divided in squared form by the first omitted eigenvalue bounds the omitted tail assuming exact quadrature. These are numerical convergence checks. The total gravitational constraints, magnetic response and work supplying this change still need to be solved.

## What the meridian can supply

The single meridian in the [saved pressure dynamics](preparation_skin.md) picks a location even though the angular feedback equations use its azimuthal mean. At the final instant extract the incident angular mismatch $g$ from the saved departure, memory and relative velocity. Use the face basis, velocity embedding $U$, Gram matrix $Q$ and shape column $e(y)$ of the saved model. At $r=\sqrt y$, the angular load density against a test velocity is

$$
 t(r)=\frac{r^2}{2} e(y)^T(6U^TQg).
$$

This density has the required projections since $\int_0^1 r^2 e e^T\,dr/2=I/6$. The original conditional Gram calculation gives the same squared norm as the projection for this rigid preparation. Thus the projection exhausts the resolved conditional load. The extra inherited sky polynomial is absent. Place that load on the recorded meridian $\Phi=e^Tx/\sqrt Z$. The linear angular work rate tested against the first harmonic and latitude difference is the complex pair

$$
 M=\frac{2\varepsilon}{T}\int_0^1 t(r)\,r e^{i\Phi(y)}(1,2y-1)\,dr .
$$

Here $\varepsilon=1/4$ is the reflection fraction, independent of the imposed comparison. At 1152 the two magnitudes are 0.000113793 and 0.000204614. The comparison at 64 and 128 quadrature points agrees within $10^{-12}$. Two equal opposite meridians would cancel these moments exactly. This is virtual work evaluated on the stored incident profile and position. It is neither a new energy source nor a solution for the omitted angular velocity. Deflection of incident paths by the deformed layer is outside this order.

Let $\theta=\phi-\Phi_0$ use the rigid component of the meridian angle and $b=\sqrt y(2y-1)$. Test the instantaneous **relative** velocity $v^\phi=b(A\cos\theta-B\sin\theta)$. The two coefficients of virtual work are the real and negative imaginary parts of $e^{-i\Phi_0}M_2$. On the fine branch these are $-0.000204614$ and $-2.18\times10^{-8}$. The inward sine projection is only 0.0107% of the magnitude. In contrast, a common advection of the two occupations with this relative velocity would start from

$$
 \partial_t\rho=-\partial_\phi(\rho v^\phi),\qquad
 \dot Q_{|\theta|<\pi/2}=\frac B\pi\int_0^1\rho(y)b(y)\,dy=0.2625074\,B.
$$

At an offset angle $\delta$ the factor $B$ becomes $B\cos\delta+A\sin\delta$. The cosine component can therefore favor an offset region. A flat, aligned meridian does no direct work on the centered sine direction. The impulse projection alone does not determine the velocity. Transfer with a phase delay, an offset center or a distinct transport response could matter. A uniform change of coordinates moves the test boundary too and cannot supply relative flux.

The next calculation must propagate the unaveraged force through the actual angular constraint and the two currents. Preserve the full energy and angular inventories, including the new field. Merely inserting $F$, equating torque with velocity or adding this diagnostic again as independent work would prescribe part of the answer.
