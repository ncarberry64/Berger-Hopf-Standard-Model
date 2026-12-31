# Can the outer parent hide the energy of a restored pattern?

[Renewal study](BHSM_RENEWAL.md) · [Saved preparation](support_formation.md) · [Parent waves](return_contact.md) · [Calculation](../src/bhsm/systems/renewal_transfer.py) · [Checks](../tests/test_systems_renewal_transfer.py)

**In the fixed cap, spare wave energy outside the contact must make itself felt again.** Suppose the field and its source have returned to the same reference motion at the cut, and the source difference has vanished throughout the exterior. If the spatial derivative also matches for more than three quarters of a parent round trip, the remaining exterior wave difference must be zero. A moving parent, a continuing source change, or transfer to another sector can change that conclusion.

## Compare two histories

Use the old cut $x=\pi/8$ and depth $y=\pi/2-x$ measured from the pole. The outer interval is $0<y<L=3\pi/8$. Time $t=\tau/\zeta_*$ is in parent units, so a middle-to-pole round trip takes $\pi$. Compare with one fixed phase and orientation of the recovered orbit. Put

$$
 f=1-(2y-\sin 2y)/\pi,\quad \Lambda=1-f^2,\quad p=\Lambda\sin y,\qquad
 \psi=\sqrt p\,\delta U/\zeta_* .
$$

The canonical wave difference $\delta U$ can include both connections and all three angular components. Subtracting the continuum wave equations at the same fixed metric gives

$$
 \psi_{tt}-\psi_{yy}+W\psi=F,\qquad
 W=\frac4{\sin^2y}+\frac{(\sqrt p)''}{\sqrt p},\qquad
 F=\zeta_*\sqrt p\,\delta S ,
$$

where $\delta S$ is the difference of the right sides in the intrinsic clock. Include any other changes of the operator as forcing if using this test. No finite modal truncation has been assumed in the inequality. The projected source calibration below is a separate numerical comparison.

Use the regular pole branch and $\psi(t,L)=0$ throughout the observed interval. The positive difference energy and boundary pressure of the difference field are

$$
 E=\tfrac12\int_0^L(|\psi_t|^2+|\psi_y|^2+W|\psi|^2)\,dy,\qquad
 \Pi=\tfrac12|\psi_y(t,L)|^2 .
$$

The boundary term in the energy transformation vanishes. These measure the residual in $rH$ units. The signed changes of the total field energy and stress can also contain interference with the reference. A zero cut value does not impose a zero derivative. The latter follows if the interior field has returned smoothly through the cut without a new surface force.

## What has to return

Write $M=\int_0^L y\psi_t\cdot\psi_y\,dy$. Integration by parts gives

$$
 E'=\int\psi_t\cdot F\,dy,\qquad
 M'=L\Pi-E+\tfrac12\int(2W+yW')|\psi|^2\,dy+\int y\psi_y\cdot F\,dy .
$$

Here $W>0$ and $2W+yW'<0$ as checked below. The regular pole has $\psi=O(y^3)$ for the smooth wave modes. Flux and multiplier endpoint terms vanish there. For $F=0$, $|M|\le LE$ and

$$
 \frac1T\int_0^T\Pi\,dt\ \ge\ (1/L-2/T)E(0)\quad(T>2L).
$$

The ratio $2L/\pi=0.75$ bounds how long the residual can be hidden from the cut. This is an observation estimate. It does not assert that the energy crosses back at a particular instant.

For nonzero forcing set $A=\int_0^T\|F\|_{L^2_y}dt$, $R=\sqrt{(T-L)^2+L^2}$. Apply the two identities to $M+(t-T+L)E$. Its value at the end is nonnegative and its initial value is at most $-(T-2L)E(0)$. The forcing term is bounded above by $R\sqrt{2E(t)}\|F(t)\|$. Since $\sqrt{2E(t)}\le\sqrt{2E(0)}+\int_0^t\|F\|$, this gives

$$
 L\int_0^T\Pi\,dt\ \ge\
 (T-2L)E(0)-R\left(\sqrt{2E(0)}A+A^2/2\right).
$$

With $\Pi=0$, the required mean drive is at least
$\sqrt{2E(0)}(\sqrt{1+(T-2L)/R}-1)/T$.
For a nonzero cut trace $q=\psi(t,L)$, apply this result to $\psi-(y/L)^3q$. The derivative at the cut changes by $-3q/L$. The forcing changes by $-(y/L)^3[q''+(W-6/y^2)q]$. Thus a changing incident field can be tested explicitly.

## Scale of the required response

For illustration place a residual norm $E(0)=0.00040389329$ in the exterior, equal to the larger saved impulse. No previous history was assumed to deposit exactly that amount. For a common current alone, $\delta S=(\sum e_k g_k)\delta J$ in the saved 32-mode source projection. The exterior factor $\|\zeta_*\sqrt p\sum e_k g_k\|$ is 0.050713. The reference current magnitude is 0.114216.

| Observation interval | Minimum mean $\Pi$ if $F=0$ | Minimum mean $\lVert\delta J\rVert$ if both cut data match |
|---|---:|---:|
| One parent trip | 0.00008571 | 0.02834 |
| Two parent trips | 0.00021427 | 0.02878 |

The first current requirement is about 24.8% of the reference. Both are necessary conditions under different restrictions. They cannot be charged together. Pressure scales with the residual energy and the current threshold with its square root. A neutral, geometric or material response changes the conversion to current.

## Check of the continuum potential and frequency range

Set $u=\sin y/y$, $v=\cos y$, $a=(2y-\sin 2y)/y^3$ and $b=a(1+f)$. Then

$$
 H=y^2W=\frac{15}{4u^2}-\frac{y^2}4+\frac{12fuv}{b}-\frac{16u^4}{b^2}.
$$

The code encloses $H'/y$ on 128 closed subintervals covering $[0,1.18]$ with rational outward rounding. It uses $333/106<\pi<355/113$ and the alternating series in $y^2$ for $u,v,a$ and the required derivatives, through degree 11 with the degree 12 term bounding the remainder. This gives $-5<H'/y<0$. As $H(0)=6$, one has $W\ge6/y^2-5/2>0$.

A second check addresses sustained driving. For both ends fixed, the lowest squared frequency of $-\partial_y^2+6/y^2$ is at least $32/L^2$. Use the positive test $\chi=y^3\sum_{j=0}^7 c_j(y/L)^{2j}$, $c_0=1$, $c_j=-32c_{j-1}/[j(10+4j)]$. The rational Bernstein coefficients of the polynomial on $[0,1]$ all exceed 0.008. Substitution cancels every term in $(-\partial_y^2+6/y^2-32/L^2)\chi$ except the positive last term. Writing a compactly supported test function as $\chi$ times a quotient and integrating proves the quadratic form bound, which extends by closure.

Hence the exterior squared frequencies exceed 20.55. The saved rotation and its second harmonic, $2\zeta_*\Omega=4.46412$, both lie below the first exterior pole. For periodic data at either frequency, subtract a boundary lift and invert a real positive operator. This gives bounded reversible storage. The boundary and distributed drive may exchange work, but together supply zero net work per period of that periodic solution. Free transients, other channels and the full parent spectrum are separate. This proof neither establishes a damping law nor precludes a change of the surrounding pattern.
