# How much charge separation does a recurring current require?

[Recurrence study](BHSM_RECURRENCE.md) · [Angular source](opposing_origin.md) · [Saved record](../artifacts/systems/cycle_test.json) · [Static checks](../src/bhsm/systems/recurrence_charge.py) · [Tests](../tests/test_systems_recurrence_charge.py)

**The angular source constrains the center of charge. Its constancy alone cannot keep the charge on one side.** At the saved release's resolution there are normalized columns with identical angular sources and opposite half-region charges. There is also a measurable obstruction to keeping the observed charge motion in a lossless cycle.

## Separate three contributions to the leading moment

For a reflected column with supplied winding $n$, put $x=2y-1$, $z=1-y$, $f=|U|^2+|D|^2$, $s_2=2\Re(U^\dagger D)$ and
$$
 N=\int f,\qquad \mu=\int xf,\qquad Q=\int\operatorname{sgn}(x)f,\qquad s=\int\sqrt{yz}\,s_2 .
$$
Integrals use $dy$ on $[0,1]$. The conserved norm is $N=1$ for the release. The electric density is $f(y)-f(1-y)$, so $Q$ is its integral on the upper half and $\mu$ its first moment in $y$. The first normalized Gauss coefficient is $\rho_1=2\sqrt3\,\mu$. The total charge of the reflected pair remains zero.

In the [angular vertex](directional_flow_equations.md#differential-rotation-from-local-angular-momentum) the leading profiles are $F=\sqrt2(3y-2)$ and $G=\sqrt2(3y-1)$. Equal derivatives cancel the diagonal spin correction. The remaining terms give
$$
 \boxed{J_1/\sqrt2=-nN+3(n+1)\mu+3s+J_{\rm EM}/\sqrt2},\qquad
 J_{\rm EM}=-\frac{3\sqrt2}{\lambda}\int4yz\,V'[ya(y)+za(z)] .
$$
Here $s$ is a stress correction. $J_1$ is an angular momentum moment. The vector potential polynomial is $a$, and $V$ is the Gauss potential. Since $|s_2|\le f$, integrating the unit disk constraint on $(x,\sqrt{1-x^2}\,s_2/f)$ gives $\mu^2+4s^2\le N^2$. Cauchy–Schwarz, $4yz\le1$ and the [lowest magnetic eigenvalue](opposing_sign.md#a-condition-on-charge-separation) give $|J_{\rm EM}|\le 3\sqrt{2U_E U_B}$ using the longitudinal electric and magnetic energies.

At the saved endpoint of flight 36, $\mu=0.094688$, $Q=0.240200$ and $s=-0.450027$. The field contributes $0.00001927$ to $J_1=-6.570001$. A negative angular source coexists with positive half-region charge.

## When is the sign protected?

Write $b=n+1$, $R=\sqrt{b^2+1/4}$ and $m=((J_1-J_{\rm EM})/\sqrt2+nN)/3=b\mu+s$. On the upper half the possible integrand per unit density lies between $-1/2$ and $R$, since $bx+\sqrt{1-x^2}/2\le R$. The lower half gives the reflected interval. Using the masses $(N\pm Q)/2$ yields
$$
 |2m-(R-1/2)Q|\le(R+1/2)N .
$$
Thus $2m>(R+1/2)N$ throughout a motion protects positive $Q$. The opposite strict inequality for $-2m$ protects negative $Q$. At $n=5$ and unit norm the sufficient positive threshold for $J_1-J_{\rm EM}$ is about 6.762. The saved endpoint leaves the entire interval $[-1,1]$ open under this bound.

**An exact ambiguity at angular degree seven.** Normalize two upper rows
$$
 A\propto y^{5/2}(1-y),\qquad B\propto y^{5/2}(1-y)^2 P_8^{(3,5)}(2y-1).
$$
Take the other rows and transverse Maxwell data zero and solve Gauss for each column. Both polynomials fit radial order ten. The product $AB$ annihilates every polynomial of degree at most seven by Jacobi orthogonality. Each upper-row angular vertex through degree seven has at most that degree, including the derivative correction. Consequently $\sqrt w A+e^{i\theta}\sqrt{1-w}B$ has constant norm, centroid and all seven angular source moments for any phase. The half-region step still detects the cross term.

Exact integrals give $Q_A=91/128$, $Q_B=-23244375/39845888$. Taking $w=3320625/7367473$ cancels the phase-independent charge. The contrast ranges from $-0.107141$ to $+0.107141$ while $J_1=-9.293996$. These are possible instantaneous states. Their phase family has no assigned evolution. Higher angular moments can distinguish them.

## How far does the charge move in the saved flights?

Use $\widehat f_2=T^{-1}\int_0^T f(t)e^{-2it}dt$ and $T=2\pi$. For a real signal bounded in magnitude by $M$, projecting onto its coefficient's phase gives $|\widehat f_2|\le\kappa M$ with $\kappa=2/\pi$. With $E=\langle|J_{\rm EM}|\rangle$, conservation of $N$ removes the constant term, giving
$$
 \left|\,|\widehat\mu_2|-\frac{|\widehat J_{1,2}|}{3\sqrt2 b}\right|
 \le \frac{\kappa N/2+E/(3\sqrt2)}{b}.
$$
On a [lossless recurrent orbit](cycle_source.md) the current harmonic vanishes, so the right side caps the centroid harmonic. The same inference uses any sliding flight window. Other frequencies and the mean remain unconstrained by this test.

**Archived sample version.** The saved harmonics use composite Simpson weights over $M=192$ or $384$ cells. Combining endpoint weights when bounding absolute cosines gives a mixture of uniform even and odd grids. Each has $L=M/8$ equally spaced phases modulo $\pi$. Choosing signs to align contributions in a half circle makes a geometric sum of magnitude $1/\sin(\pi/(2L))$. Thus $\kappa=1/[L\sin(\pi/(2L))]$ is an upper bound on the sampled gain. The reader includes the saved norm drift in both terms containing $N$ and allows for decimal rounding of the two recorded magnitudes. Subtracting the midpoint of the sampled centroid range gives $\max\mu-\min\mu\ge 2|\widehat\mu_2|/\kappa$.

* In flight 36 the saved source requires $|\widehat\mu_2|\ge0.16024$. At the same field bound a vanishing source harmonic would require $|\widehat\mu_2|\le0.05319$ on that grid.
* The sampled centroid moves through at least 0.5013 in **each** of the 36 flights, and at least 0.5690 in each of the four refined flights.

Keeping that much second-harmonic motion during recovery would require a larger compensating contribution. The sampled estimates use the existing record and have no continuum error certificate. They leave open later redistribution into other frequencies, changes in the field and the sign of the half-region charge.
