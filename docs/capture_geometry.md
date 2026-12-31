# What the parent threads and what the contact costs

[Overview](BHSM_CAPTURE.md) · [Original moving solution](circulation_moving.md) · [Static calculation](../src/bhsm/systems/capture_contact.py) · [Rays](../src/bhsm/systems/capture_envelope.py)

## Compare two motions at the same alignment

Use the earlier unit optical chart, $y=|z_1|^2$, $z=1-y$, $n=5$, $d=6.5$, $E_0=\sqrt{d^2+\mu^2}$ and $\nu=d/E_0$. Use the normalized eigenvectors $\xi_\pm$ of $dT+\mu M$ with eigenvalues $\pm E_0$ in the [original convention](circulation_moving.md). The added free wave is $\sqrt6\,z_1^5\,\xi_+\otimes\uparrow$. Its passage follows $K_3$ at speed $\nu$.

Set $c=\sqrt x$, $s=\sqrt{1-x}$. At $x=0$ the missing column is $\sqrt6\, z_2^5\,\xi_-\otimes\uparrow$ up to phase. Vary the missing column in two ways.

* For passage together at coincidence take the [charge conjugate](loop_charge_orientation.md) of $\sqrt6(c z_1+s\bar z_2)^5\,\xi_+\otimes(c,-is)$. Acting with $-i\sigma_i K_i$ gives five times this spatial wave. The constant spin direction is $(0,-2cs,2x-1)$. Conjugation preserves the unsigned passage.
* For opposing passage use $\sqrt6(c z_1+s z_2)^5\,\xi_-\otimes\uparrow$. The unsigned passage is $-\nu K_3$.

The comparison changes two directions of the available free states. It does not change the internal seed by hand. The two densities have equal azimuthal averages. In each case the added contribution minus the compensation in $y>1/2$ is

$$
 Q(x)=31/32-15x/32-45x^2/32+5x^3/8+15x^4/32-3x^5/16 .
$$

This follows by integrating $6\sum_{k=0}^5 {5\choose k}^2(xy)^k[(1-x)z]^{5-k}$ in the half. The signed number current along $K_3$ is $2\nu(1-x)$ and $2\nu$, respectively. At $x=1$ both densities cancel pointwise. Only the first current vanishes. The two canonical phase totals of the pair are $(5+6x,-5+6x)$ and $(5-5x,-5+5x)$, obtained from the orbital powers and the spin lift. A real path between these states needs torque from the parent or other fields. The static comparison includes neither that work nor its dynamics.

## What counts as envelopment?

Choose the axes of maximum density as candidate closed contact curves. This is a test of the optical geometry. Their identification with the edges of the seed has not been established. Orient them by unsigned passage and subtract the vacancy's winding. A generic complete [reference ray](selection_rays.md) $Z(t)=Z\cos t+V\sin t$ projects in each complex coordinate to an ellipse of signed area $\pi L_i$, $L_i=\Im(\bar z_i V_i)$. Its linking with the first oriented axis $z_2=0$ is $\operatorname{sgn} L_2$. At the other axis the opposite orientation gives $-\operatorname{sgn} L_1$. Zero determinants have measure zero.

Even an isotropic parent already has linking of magnitude one with each axis almost everywhere. A link with just one axis cannot by itself define capture. At the linked start the two oriented readings differ for $L_1 L_2>0$. The [saved positive parent](circulation_streams.md) puts **49.7341% of its intensity** there, by integration of the old distribution. This is a weighted fraction of rays, not a probability of forming an electron.

For the whole static families consider the uniform reference measure. The oriented ray planes are described by the unit self-dual and anti-self-dual parts of $Z\wedge V$, normalized separately. Each is uniform on its two-sphere, independently, since the two rotation factors act separately. The original axial projections are $p=L_1+L_2$ and $q=L_1-L_2$. The first winding is $\operatorname{sgn}(p-q)$. The coordinate normal to the second orbit is $c z_2-s\bar z_1$ in the first family and $c z_2-s z_1$ in the second. Expanding the two determinants rotates one of the spherical projection axes by an angle with cosine $2x-1$. Thus the second reading is $\operatorname{sgn}(p'-q)$ or $-\operatorname{sgn}(p-q')$, respectively.

For the first family, conditioning on $p,p'$ gives disagreement probability $|p-p'|/2$ by uniformity of $q$. The average absolute projection of a fixed vector of length $D$ is $D/2$. The distance between the two axes is $2\sqrt{1-x}$. The second family interchanges the two factors and reverses the sign. The fractions with different readings are therefore

$$
 P_{\rm together}=\sqrt{1-x}/2,\qquad P_{\rm opposed}=1-\sqrt{1-x}/2 .
$$

These describe separate configurations. Linkage cannot change by continuously moving two disjoint closed curves without intersection. A transition would require passage through a rim, opening a path or a change of the description of the paths. The [collision analysis](capture_collision.md) asks when a regular interface can cease to be regular.

### The previous pressure data do not determine the links

Consider the comparison $I_\epsilon=I+\epsilon P_{14}(p)$ with $\epsilon=\pm20$ in the saved intensity units. This is an identifiability test only. The saved intensity stays untouched. Both alternatives are positive by the old uniform bound. At every point $p$ is a sky direction cosine. Orthogonality removes the perturbation from every energy, momentum and stress moment through degree two.

In the [earlier directional calculation](directional_flow_equations.md), each nonzero orbital Fourier coefficient of the clock, shifts and shapes has degree at most 2, 4 and 6 respectively in $p,\sqrt{1-p^2}$ at fixed $q$. Two coefficients at equal frequency have matching square-root parity and their product $W$ is polynomial of degree at most 12. It vanishes at both endpoints. The response change is proportional to

$$
 \int_{-1}^1(4P_{14}+pP_{14}')W\,dp
 =\int_{-1}^1 P_{14}(3W-pW')\,dp=0.
$$

Thus even the retained joint response matrices are identical. However $\int_0^1 pP_{14}(p)\,dp=33/32768$, so the intensity on paths with differing readings changes by $33\epsilon/32768$. Local crossings and other higher moments were not fixed. The [checks](../tests/test_systems_capture.py) verify the sky moments, response and the two winding fractions independently. Geometry and directional pressure without more information about the paths cannot select the trapped population.

## Electromagnetic work along the two families

Keep the normalized Maxwell coefficient $\lambda=2\alpha_{\rm opt}/\pi$ from the [phase calculation](capture_work.md). Invert the scalar and transverse operators for $f=6y^5$, subtracting the scalar mean. For unit coefficient, the voltage and two components of the potential of $f K_3$ are

$$
 V=\sum_{j=1}^5 y^j/(4j)-5/24,\quad
 a=\sum_{j=0}^5 y^j/[4(j+1)],\quad b=\sum_{j=0}^5 y^j/24 .
$$

Direct differentiation gives $-(4yz V')'=f-1$, $-4[z(ya)']'=f$, $-4[y(zb)']'=f$. Put $H=ya+zb$ and let $F$ denote the missing state's density. Angle brackets include both phases and normalized volume. The scalar cross energy is $C=\langle FV\rangle$ for both trials. For passage together use $\varphi=\phi_1+\phi_2$. The magnetic cross terms per unit speed squared are

$$
 B_t=\langle F[(2x-1)H-2cs\sqrt{yz}(b-a)\cos\varphi]\rangle,\qquad
 B_o=-\langle FH\rangle .
$$

The velocity contraction follows from $K_2$ in the invariant frame. Rotation invariance fixes each self term to its aligned value. Eliminating the static vector field includes the matter interaction once, giving

$$
 U_E=\lambda[C(1)-C(x)],\quad U_B=\lambda\nu^2[B_t(1)-B_{t,o}(x)],\qquad
 E_{\rm trial}=2E_0+U_E-U_B .
$$

$U_B$ itself is positive. The source term is $-2U_B$. The [exact coefficients](../artifacts/systems/capture.json) use rational azimuthal averages and polynomial integration. Every nonconstant coefficient of $E_{\rm trial}$ is positive along the first route and negative along the second at the saved mass. In particular $B_o=-C-1/4$. The trial at $x=0$ lies only $7.42\times10^{-8}$ above the solved stationary energy. This does not bound errors far from that state.

At fixed optical mass and normalization, stationarity also gives $dE_*/d\log\alpha_{\rm opt}=U_E-U_B$ without a derivative of the occupied wave. The wave derivative pairs with the stationary gradient, a norm multiplier. The result is $-0.000527291681$ at the saved point. A separate symmetric perturbation of the stiffness verifies this. The two routes compare intact states. A seed breakup does not have to follow either.
