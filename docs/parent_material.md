# Can the localized parent material supply the missing radial stress?

[Parent response](BHSM_PARENT_RESPONSE.md) · [Mean pressure to reproduce](finite_balance.md) · [Calculation](../src/bhsm/systems/parent_material.py) · [Checks](../tests/test_systems_parent_material.py)

**The two localized terms fail a local pressure test even if their strengths are freed.** The combined pole force and the integrated expansion work constrain two numbers. Satisfying those numbers leaves an error at intermediate depths. A second obstruction follows from the powers of distance at a regular pole.

## Which parent terms enter

Use the [join functional](BHSM_COMPLETE_CHILD_MATHEMATICAL_SYSTEM_V15_39.md), the [promoted material constraint](../theory/ae3_reciprocal_join_localization_enclosure.md) and the [localized Hopf normalization](BHSM_AETHER_COMPLETE_CHILD_LOCALIZED_FIBER_V15_34.md). On the identity branch the spatial join metric has radial length $R_J\,d\chi$ and two three-sphere radii $R_J\cos\chi,R_J\sin\chi$. The quotient radial length is the same, and the quotient three-sphere radius is $R_J\sin\chi\cos\chi$. With $x=|2\chi-\pi/2|$, $c=\cos x$ and $b=\pi/2$, the round quotient radius parameter is $R_J/2$. Fold the two sides. A fractional radial variation $\delta u$ changes both descriptions' radial lengths by the same fraction at fixed angular radii. This is the particular transfer tested here. The seven-dimensional energy measure remains that of the join.

Take unit lapse, zero shift, static identity material $f=\chi$ and the unit target Hopf generator. Use the previous common-clock assumption. On the folded interval
$$
 \tau=4c^2/\pi,\quad F=\int_0^x\tau=(2x+\sin 2x)/\pi,
 \qquad \Lambda=1-F^2,\qquad
 C=\int_0^b c^3\Lambda\,dx=\frac{22528}{4725\pi^2},
 \qquad B=\int_0^b c^3 F^2\,dx=\frac23-C .
$$
The last identity follows by expanding $F^2$ and integrating the three terms against $\cos^3 x$. The join volume factor before $\Lambda$ is $(\pi^4/2)R_J^7 c^3$ per depth, from the two unit three-spheres, both caps and $d\chi=|dx|/2$.

Write $X=7/R_J^2$, $V=(\pi^4/2)R_J^7 C$, $U(X)=\kappa_1 X/2+X^4/8$, $L(X)=\kappa_1+X^3$. The two retained localized contributions are
$$
 H_\eta=V U(X),\qquad I_H=V L(X),\qquad H_{\rm FR}=1/(8 I_H)
$$
on the odd rotation sector with $\langle J^2\rangle=1/4$. There is no new rotation term. The existing angular variance does not supply a mean angular momentum. For every $\kappa_1>0$,
$$
 \frac{H_\eta}{H_{\rm FR}}=8V^2 U L >
 (\pi^4 C/2)^2\,7^7>455\,000\,000.
$$
The two terms have opposite signs under a change of the weight. In the **absolute** energy the positive material term determines the sign. In an **increment** relative to precisely the same frozen parent both effects cancel in the subtraction. These energies are not free sources to add to the earlier particle calculation.

## Vary the radial length and the normalized label together

Fix material coordinates and the angular metric when differentiating. Then $\delta X=-2X\,\delta u/7$, and
$$
 \delta F(x)=\int_0^b\tau(y)[{\bf1}_{y\le x}-F(x)]\,\delta u(y)\,dy .
$$
For pressure per depth take the coefficient of $-\delta u$. The measure and $X$ variations give the first term below. Substituting $\delta\Lambda=-2F\delta F$ gives the second.
$$
 p_J(x)=a c^3\Lambda+
       d\tau(x)\left[\int_x^b F c^3\,dy-B\right],
$$
$$
 a=\frac{H_\eta}{C}\left(\frac{XL}{7U}-1\right)
   +\frac{H_{\rm FR}}{C}\left(1-\frac{6X^3}{7L}\right),
 \qquad d=\frac{2(H_\eta-H_{\rm FR})}{C}.
$$
Here and below functions inside depth integrals are evaluated at the integration variable. The normalized term has zero integral. The numerical tests differentiate the unreduced energy, including recomputation of its normalizing integral and both components of $X$. They check the small rotational derivative separately.

## Compare pressure profiles before selecting any amplitude

The comparison intentionally allows **all** $a,d$, which also admits differences between two round identity states. The [required response](finite_balance.md) for positive angular pressure trace $\Pi$ is
$$
 p_{\rm req}/\Pi=I-\tau\int_x^b q\,dy+A\tau,\qquad
 I=\int_x^b\beta\tan y\,dy,\quad q=\beta\tan x/\tau,\quad
 A=\int_0^b Fq\,dx ,
$$
where $g=15\Lambda^2/8$, $\zeta=\int_0^b\tau g/c\,dx$ and $\beta=\tau g/(\zeta c)$. This holds the other angular stress and normal momentum rate fixed. Matching the integrated work and the leading pole term requires
$$
 a/\Pi=\frac{\int_0^b I\,dx}{C}\simeq0.28043125,
 \qquad d/\Pi=-A/B\simeq-1.01630557 .
$$
Using $\rho=b-x$, the coefficient of $\rho^6$ in $(p_J-p_{\rm req})/\Pi$ would then be $(8a/3+d)/(\pi\Pi)\simeq-0.08546$. The integrated work is taken from the archived comparison, with an independent integral check.

A result independent of those numerical values follows by removing the **entire** leading multiple of $\tau$. The two available profiles start as $8\rho^6/(3\pi)$ and $\rho^6/\pi$, respectively, with errors $O(\rho^8)$. Neither has a seventh power. In contrast, the required residual is
$$
 I-\tau\int_x^b q\,dy
 =-\frac{64}{21\pi^3\zeta}\rho^7+O(\rho^9).
$$
Thus no strengths in the proposed span reproduce the reaction. The mismatch at order seven concerns the exact mean force equation. A residual at order six or seven alone would still be bounded after division by the orbit volume.

## What if the material changes smoothly?

Keep the round metric and continue to transport the probability on the normalized label. A regular static material with $f$ odd in pole distance about its endpoint and nonzero slope gives $\tau=t\rho^2+O(\rho^4)$ with $t>0$ and an even expansion. Then $1-F=t\rho^3/3+O(\rho^5)$ and $\beta=5t^3\rho^7/(6\zeta)+O(\rho^9)$. Integration gives
$$
 I-\tau\int_x^b q\,dy
 =\frac{5t^3}{6\zeta}\left(\frac17-\frac15\right)\rho^7
   +O(\rho^9)
 =-\frac{t^3}{21\zeta}\rho^7+O(\rho^9).
$$
The local join coefficients from $X$ and the radial gradient of $f$ squared are even. The localized direct pressure is therefore $\rho^3\Lambda$ times a regular even factor. After removal of the normalized constant, the label pressure is $\tau$ times an integral of $\rho^3 F$ times an even factor. Both still lack a seventh power. This is a test at a given common profile. A comparison of increments from *different* transport laws must also account for the changed profile and background.

This exclusion concerns the two localized material terms and the stated variation. It leaves open a response of the metric and its curvature, normal spinor dynamics, extra angular stresses, shifts, radial momentum transport or a change in how the state reads the material. It does not exclude a full parent solution.
