# What flows around an obstacle, and what passes through?

[Calculation](../src/bhsm/systems/obstacle_flow.py) · [Tests](../tests/test_systems_obstacle_flow.py) · [Enclosure accounting](enclosure_balance.md) · [Current on a closed slice](slice_current.md)

Norman's interpretation connects spin to the way the surface responds around and through a local structure. A useful first check asks which measurements would reveal that spin. **A sphere can divert most of an incident current and still have no circulation around its axis.** A current with either sense of circulation can have exactly the same throughput.

These are reversible controls for a conserved current. They assume no microscopic fluid or transport coefficient for spacetime. They also leave a separate question about forces between obstacles. A Casimir calculation would need the allowed field fluctuations and the change of stress with separation.

## A partially transmitting ball

In a local Euclidean comparison, let $a$ be the obstacle radius and $U$ the signed current density far away along $z$. Test the scalar law $\mathbf j=K\nabla\psi$, with $K=k$ inside and $1$ outside, $0\le k\le1$. Demand no accumulation, continuous potential and continuous normal current. For the applied first angular harmonic, Laplace's equation gives radial powers $1,-2$. Regularity at the center and the incident condition give

$$
 \psi_{\rm in}=U c r\cos\theta,\qquad
 \psi_{\rm out}=U(r+d a^3/r^2)\cos\theta .
$$

At $r=a$ the two conditions give $c=1+d$ and $kc=1-2d$, hence $d=(1-k)/(k+2)$ and $c=3/(k+2)$. At $k=0$ take the continuous limit for the internal potential. Only the zero internal current is required there. For positive $k$, subtract any two solutions with the same decaying disturbance condition and integrate by parts. The interface terms cancel and the integral of $K|\nabla\delta\psi|^2$ vanishes, giving uniqueness up to a constant.

The outgoing northern cap carries $\pi a^2 U\,kc$. The southern cap carries its negative. The net full-sphere flux vanishes even for complete transmission. To measure diversion, subtract the unobstructed flow on the equatorial annulus. There $j_z=U(1+d a^3/r^3)$, so

$$
 \int_a^\infty 2\pi r(j_z-U)\,dr=2\pi a^2 U d .
$$

| Interior coefficient | Through fraction $kc$ | Excess around $2d$ |
|---:|---:|---:|
| 0 | 0 | 1 |
| 1/4 | 1/3 | 2/3 |
| 1/2 | 3/5 | 2/5 |
| 1 | 1 | 0 |

Reversing $U$ reverses the signed fluxes. The largest diversion occurs for a blocking obstacle. Every row has $j_\phi=0$. The current can jump tangentially at the wall when $K$ changes. That jump does not create azimuthal motion.

## The same balance on a closed geometry

On a stationary slice with radial length $D\,dr$, orbit radius $s$ and lapse $N$, write $j_{\hat r},j_{\hat\theta}$ for orthonormal components. For axisymmetry, a stream function $\Psi$ satisfies stationary continuity identically when

$$
 Ns^2\sin\theta\,j_{\hat r}=\partial_\theta\Psi,\qquad
 NDs\sin\theta\,j_{\hat\theta}=-\partial_r\Psi.
$$

The mixed derivatives cancel. The additional azimuthal divergence is zero for any axisymmetric $j^\phi$. The flux per coordinate time through the northern cap is $2\pi[\Psi(r,\pi/2)-\Psi(r,0)]$. On a moving cut include the [wall sweep](enclosure_balance.md#local-transfer-through-a-moving-enclosure) as well.

For the flat ball, $\Psi=Ur^2\sin^2\theta/2$ times $kc$ inside and $1-2d a^3/r^3$ outside. In a regular polar chart take the same stream function, multiply by a smooth radial cutoff equal to one through a neighborhood of the ball, and bring it to zero before the far pole. The derivative of the cutoff supplies the returning current. The cap balance remains exact. This extends the continuity equation, without imposing the local scalar constitutive law on the return region.

## What the normal data miss

Add a smooth tangent current in the local chart,

$$
 \delta\mathbf j=h\,\frac{\hat z\times\mathbf r}{(1+r^2/b^2)^4}.
$$

Its divergence and normal component vanish because the numerator generates rotations preserving $r$. It changes neither cap nor annular throughput. It **does** change the circulation at the equator $r=b$ by $\pi h b^2/8$. Only if this is an electric current, the localized difference contributes the ordinary magnetic moment

$$
 \Delta\mu_z=\frac12\int(\mathbf r\times\delta\mathbf j)_z\,d^3x
 =\frac{4\pi h}3\int_0^\infty \frac{r^4\,dr}{(1+r^2/b^2)^4}
 =\frac{\pi^2 h b^5}{24}.
$$

For the integral substitute $r=b\tan u$ and integrate $\sin^4u\cos^2u$ over the first quadrant. This addition is outside the scalar gradient law. Taking $h$ positive, zero or negative tests the additional information needed to distinguish these states.

The same ambiguity has a smooth closed example. On a round three-sphere of radius $R$, let $\chi$ run from pole to pole and use the azimuthal profile $h\cos\chi$ in two **separate** experiments.

* As a momentum density coefficient $M$, take $S_\phi=R^2\sin^2\chi\sin^2\theta\,M$. Integrating the rotation generator gives $J(\chi)=8\pi R^5 h\sin^5\chi/15$. The second hemisphere returns the first hemisphere's angular momentum. This is one contribution to the angular balance. In the [coupled comparison](../src/bhsm/systems/compact_twist.py) the field momentum and the distinction between mechanical and canonical sources must also be included.
* As an electric current component $j^\phi$, on the prescribed round metric with no shift, Maxwell's equation for $A_\phi=a(\chi)\sin^2\theta$ gives $Z(-a''+2a/\sin^2\chi)=R^4\sin^2\chi\,j^\phi$. Differentiating $\sin^2\chi\cos\chi$ gives eigenvalue 9 for this operator before the factor $Z$. Thus $a=R^4h\sin^2\chi\cos\chi/(9Z)$. This is the direct current response.

A conserved charge flow, a momentum density and the electromagnetic field carry different physical information. The profile amplitude has different units in the two readings. One cannot infer the other from continuity. A handed obstacle, a circulating incoming state or a symmetry-breaking solution could select circulation. The spherical transmission test supplies none of them. Explaining electron spin further requires its rotation law and normalization.
