# What holds the opposite charges apart?

[Localization](BHSM_LOCALIZATION.md) · [Earlier charge test](differential_charge.md) · [Gauss convention](depth_local.md) · [Calculation](../src/bhsm/systems/localization_field.py) · [Tests](../tests/test_systems_localization_field.py)

Take the [two compact envelopes](localization_spin.md) on the angular surface and extend them through the same folded depth probability $P(x)\,dx$. The trial assignment places a negative unit inside $\theta=\pi/3$ and a positive unit outside $\pi/2$. The interval in between is a family of enclosures measuring the same charge. This is an ideal preparation. A finite harmonic approximation has small tails. Angles refer to the normalized quaternion chart, without assuming a spherical seed or a uniform physical length per radian.

## Work backwards from an enclosing flux

Use $s=\cos x$, principal shape ratios $h_i$ with $h_1=h_2$, carrier $\Lambda$, radius ratio $\zeta=R/r$, $N=(64\pi^2/3)R$ and $D=\zeta N$. Energies are $rH$. With normalized angular Haar measure $d\mu$, the positive scalar Gauss form is

$$
 \mathcal L[F]=\int\Lambda s\left(s^2|\partial_x F|^2+
 \sum_i h_i^{-2}|E_i F|^2\right)dx\,d\mu .
$$

$E_i$ are the three invariant unit derivatives in the chart. The electrostatic energy for a neutral density $\rho$ relative to $dx\,d\mu$ is $\langle\rho,L^{-1}\rho\rangle/(2D)$. Constants are removed. Cauchy gives $U\ge|\langle\rho,F\rangle|^2/(2D\mathcal L[F])$ for any test potential.

Suppose the signed enclosed charge never rises above $-q$ on $a\le\theta\le b$ over the entire depth. Take $F=1$ inside, zero outside and $-F'=\csc^2\theta/(\cot a-\cot b)$ in between. Then $|\langle\rho,F\rangle|\ge q$ by integration over the nested cuts. The three derivatives share the angular integral equally. Haar weight after averaging directions is $2\sin^2\theta/\pi$. Thus

$$
 U\ \ge\ \frac{\pi q^2(\cot a-\cot b)}{4D C_\theta},
 \qquad C_\theta=\int\Lambda s\,\frac{\sum_i h_i^{-2}}3\,dx .
$$

This lower bound allows arbitrary dependence of the source on angle and depth, with the saved Gauss coefficients. For the selected cuts the unit floor is **0.00278645**, 6.899 times the saved impulse 0.000403893. Even spending the entire impulse on this field gives at most 0.381 units maintained across these cuts. A pre-existing field, a different gap, work by the parent or a change of binding energy changes the budget question. The estimate makes no assumption that the parent has only this impulse available.

## Solve for the field of the actual trial profiles

For this calculation $\rho=P(g^2-f^2)$, with $f$ the added envelope and $g$ the removed one. The angular average vanishes at each depth. At degree $n\ge1$ and doubled right weight $k=-n,-n+2,\ldots,n$, let

$$
 L_{nk}=-\partial_x\Lambda s^3\partial_x+\Lambda s
 \left(\frac{n(n+2)-k^2}{h_1^2}+\frac{k^2}{h_3^2}\right),
 \qquad c_{nk}=\frac{\langle P,L_{nk}^{-1}P\rangle}{D}.
$$

Use the finite energy, reflection-even depth form. The numerical inverse uses $1,\cos(2x),\ldots$ in this form. The normalized character $\chi_n=\sin((n+1)\theta)/\sin\theta$ has equal squared weights $1/(n+1)$ on the diagonal matrix elements. Write $a_n,b_n$ for the Haar coefficients of $f^2,g^2$ against $\chi_n$. Then

$$
 U=\frac12\sum_{n\ge1}\bar c_n(b_n-a_n)^2,\qquad
 \bar c_n=\frac{\sum_k c_{nk}}{n+1}.
$$

Degree one accounts for 0.0116204 of the 0.0144444 total. Through degree 32 the 16, 32 and 48 depth functions agree within $10^{-9}$ in energy. Dropping the depth gradient bounds every coefficient by $C/[n(n+2)]$ with

$$
 C=\frac{1}{D}\int\frac{P^2\max_i h_i^2}{\Lambda s}\,dx\simeq0.00682533.
$$

By Parseval the omitted squared charge is about $2.65\,10^{-8}$. Its energy is below $8\,10^{-14}$ at these numerical inputs. These are quadrature evaluations of analytic bounds. Angular tail control does not certify the depth discretization.

## Let the compensating cloud slip

Translate only the positive cloud by invariant angular distance $\delta$ along a principal axis, using the left translation that preserves the metric. Both self energies stay constant. In the cross term replace $\bar c_n$ by $\sum_k c_{nk}\cos(k\delta)/(n+1)$ for an axial translation. The second derivative of energy at zero is $\sum_n a_n b_n\sum_k k^2 c_{nk}/(n+1)$. For a transverse translation substitute the diagonal element $[n(n+2)-k^2]/2$ for $k^2$. The omitted absolute curvature is bounded by $C$ times the product of the two omitted density norms.

| Starting assignment | Transverse curvature | Axial curvature |
|---|---:|---:|
| Both use $f$ at the same center | +0.038490 | +0.038848 |
| $f,g$ at opposite centers | −0.002070 | −0.002044 |

The electric energy increases when the coincident pair begins to separate. At opposite centers the electric energy drops for a small slip along either axis. **Restoring support would have to come from another part of the same system.** These curvatures concern one field term along rigid translations. There is no assumption about a positive inertial mass for the vacancy or an exponential growth rate. See the [evolving pair](localization_motion.md) and [pressure at the tips](localization_tip.md).
