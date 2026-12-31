# What the moving parent can prepare on the second plane

[Study](BHSM_FLOW_PREPARATION.md) · [Earlier angular inventories](opposing_motion.md) · [Flight measure](recirc_mean.md) · [Calculation](../src/bhsm/systems/preparation_orbits.py) · [Checks](../tests/test_systems_preparation_orbits.py)

**The rigid and inherited skies contain different amounts of angular momentum in each sense of the second direction.** A moving geometry that preserves that momentum on every path cannot turn the first entire population into the second. There is also a cost for the weaker goal of preparing just the orbit moments that enter the earlier stationary calculation.

## What the endpoint test assumes

Use the same unit optical reference at both endpoints and allow motion in between. Use $u=p_\phi/E$, $v=p_\psi/E$ and the normalized angular and position measure $d\mu$. After averaging over phases this is $du\,dv/2$ on $|u|+|v|\le1$. The starting intensity is the finite positive realization of the [rigid comparison](opposing_motion.md),
$$
 I_0=C+30(v-u),\qquad C=1.5/\gamma=144\pi^2 .
$$
These two angular perturbations give total moments $-5,+5$. This realization keeps the other parts isotropic. Different even components of the initial sky could change the bounds. Neither the preparation nor a physical energy scale follows from this test.

Allow collisionless Hamiltonian transport, homogeneous of degree one in canonical momentum. Smooth time dependence of the clock, shape and angular shift is permitted. Assume the second azimuth $\psi$ remains cyclic. At the moving face the normal has no $\psi$ component, transmission and rest-frame reflection preserve tangential momentum, and the split mixes incoming occupations with reciprocal probabilities on equal crossing flux. The probabilities can vary with the event and direction, but agree for the two paired streams and are independent of the overall momentum scale. Assume regular complete paths without escape, creation or absorption. The two angle symmetries of the smooth geometry need not survive the first meridian. What matters here is the second one.

At first order about an isotropic population the forcing from a smooth angular energy symbol is a derivative along the reference orbit. It has zero orbit mean. For angle-independent geometry the part odd in $v$ and even in $u$ passes through the first cut unchanged. This explains the retained means in the [linear response](opposing_motion.md). At finite amplitude the angular ratios can change. The following constraints survive even then.

## Exact obstruction for the full inherited population

Hamilton's equation gives $\dot p_\psi=-\partial_\psi H=0$ on every smooth leg. There is no impulse along $\psi$ at the cut. Thus the two positive inventories $\int_{v>0} v I\,d\mu$ and $\int_{v<0}(-v)I\,d\mu$ are separately conserved. The signs refer to canonical momentum. In particular,
$$
 \int vI\,d\mu=5,\qquad \int |v|I\,d\mu=C/3=473.74101125 .
$$
The earlier [inherited population](recirc_mean.md) also has the first value, but its second value is $467.74141996$. The difference is $5.99959129$. No amount of work through a $\psi$-invariant face can correct that mismatch under these assumptions. This argument concerns the full inherited intensity. It does not require the same even intensity when testing only its odd orbit moments.

## Work bound for just the inherited orbit pattern

Let $E'/E=\alpha$ along a regular branch. The canonical volume $E^2dE\,d\mu$ is invariant and $\alpha$ is independent of $E$. Hence the reduced volume transforms by $\alpha^{-3}$. The integrated energy intensity transforms by $\alpha^4$ from the $E^3dE$ moment of occupation. The product $I^{3/4}d\mu$ is invariant. At a split use the common energy in the instantaneous face frame. The two crossing flux measures agree as in the [rotating comparison](recirc_mean.md#what-the-face-preserves). The same linear mixing acts on both energy integrals in those coordinates. Concavity of the three-quarter power makes their summed powers nondecreasing. Equivalently one can propagate between successive cuts, using the common crossing measure there instead of a time slice. Thus even with intervening work and repeated encounters
$$
 \int(I/C)^{3/4}d\mu\ \ge\ S_0=\int(1+30(v-u)/C)^{3/4}d\mu .
$$
This functional measures the spread of the optical intensity. Its monotonicity does not imply conservation of optical energy.

Let $K_j$ be the [orbit average](opposing_motion.md#solve-the-stationary-problem-without-fixing-the-opposing-current) of the second-plane angular symbol. Write $Q_j=\int K_j I\,d\mu$ for $j=1,2,3$. The initial rigid $Q_j$ vanish. The inherited targets are $(7.85268917,2.33077067,1.51252984)$, read from the opposite of the earlier first-plane sky using reflection symmetry. These are requirements on orbit means only. Instantaneous angular currents need not equal them.

For any test coefficients $a$ and $r$ such that $g=rv+\sum_j a_j K_j$ has magnitude below one, minimize $(1-g)x-(4/3)x^{3/4}$ over $x\ge0$. The minimum is $-(1-g)^{-3}/3$. Substituting $x=I/C$ gives a lower bound on the **net endpoint work on all rays**
$$
 \int I\,d\mu-C\ \ge\
 5r+a^T Q-\frac C3\left[4(1-S_0)+\int(1-g)^{-3}d\mu-1\right].
$$
This is a test of any final intensity. No assumption of equilibrium or free-flight phase uniformity of that intensity is needed.

### Bounds without optimizing the trajectory

With $\beta_j=(j+1)/[(2j+1)(2j+3)]$ the orbit functions are orthogonal to $v$ and have Gram diagonal $\beta$. Thus the mean of $g^2$ is $r^2/6+\sum_j\beta_j a_j^2$. The Legendre product representation gives $|g|\le b=|r|+\sum_j\sqrt{2(j+1)}|a_j|$. Use $b<0.1$. Symmetry cancels odd powers in the reference average. In the binomial series of $S_0$ the even coefficients beyond the constant have magnitudes at most $3/32$, and $|30(v-u)/C|<0.022$. In the inverse-cube series the second and fourth coefficients are 6 and 15. Subsequent even coefficients grow by factors less than two. Consequently
$$
 1-S_0\le \frac{3}{32}\frac{300}{1421^2(1-0.022^2)},\qquad
 \int(1-g)^{-3}d\mu-1\le
 \left(6+\frac{15 b^2}{1-2b^2}\right)
 \left(\frac{r^2}6+\sum_j\beta_j a_j^2\right).
$$
Use $1421<C<1422$. The following tests use fixed witnesses with $r=0.005$. They are bounds, not selected physical profiles.

* Set $a_j=(0.010,0.006,0.006)_j/\sqrt{(j+1)/2}$. Matching the inherited three moments requires more than **0.035** optical units of net ray work.
* At fixed charged state the second-plane orbit inventory contributes $D_{\rm inv}=W^T Q/(4C)$ to the earlier stationary reading, where $W_j=d_j/[(j+1)^2/3-\beta_j]$ and $d$ is the earlier readout. The inherited value is $-0.000558219259$. Taking $a=-0.020 W$ shows that matching even this scalar alone requires more than **0.018** optical units. Taking $a=\pm0.013 W$ gives $|D_{\rm inv}|<0.000359$ if net ray work is zero.

The [calculation](../src/bhsm/systems/preparation_orbits.py) checks these estimates against the unexpanded integrals at two quadrature orders. The inequalities are analytic, with numerical evaluations using saved rounded targets. These are separate necessary conditions. They cannot be added to one another or to the earlier quadratic mixing cost. They leave open other orbital preparations, geometry that exchanges second-plane momentum, and charged responses that change the required target.
