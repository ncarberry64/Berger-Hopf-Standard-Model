# What if the normal state can adjust independently?

[Redistribution](BHSM_REDISTRIBUTION.md) · [Carrier domain](normal_domain.md) · [Calculation](../src/bhsm/systems/redistribution_normal.py) · [Independent checks](../tests/test_systems_redistribution_normal.py)

**The angular ruler and the saved squared normal cost alone admit no nonzero stationary contact in the carrier range.** The angular term grows like inverse distance from the pole. An independently varying normal state with the retained carrier needs a stronger term. For the saved smooth width profiles the exact missing energy derivative grows as inverse distance squared, with a separate inverse-distance correction. The required radial pressure remains finite. These are requirements on a possible response.

## Let the state vary before moving the material

Use the [oriented even cap](normal_domain.md), median $y=0$, tip $b=\pi/2$, pole distance $\rho=b-y$. On the fixed identity material,
$$
 F=(2y+\sin 2y)/\pi,\qquad \Lambda=1-F^2,\qquad
 G=\Lambda u/\|\Lambda u\|_2,\qquad P=|G|^2 .
$$
Here $u$ is a bare half-density. The carrier is applied once. Allow arbitrary smooth compactly supported variations of $u$ on the open cap. In the [tied variation](cycle_material.md) the probability per label stays fixed when the material moves. The two derivatives answer different questions.

Hold all other canonical data fixed and test $H(\log\zeta,N)$, where
$$
 \zeta=\int P\sec y\,dy,\qquad N=\int |G'|^2dy-\tfrac14,\qquad
 \Pi=H_{\log\zeta}>0,\qquad \chi=H_N .
$$
Primes denote $y$ derivatives. Require finite form energy. Both derivatives may be state dependent, and $\chi$ may have either sign. Varying $u$ in direction $v$ and differentiating the norm gives
$$
 \delta H=\frac{2}{\|\Lambda u\|_2}\Re\int
 \overline{\Lambda v}\left[-\chi G''+\frac{\Pi}{\zeta}\sec y\,G-\ell G\right]dy,
 \qquad \ell=\Pi+\chi(N+\tfrac14).
$$
The second derivative can be read weakly. Since $\Lambda>0$ in the interior, stationarity forces the bracket to vanish there. For $\chi=0$ the strictly increasing angular coefficient cannot equal a constant on a set of positive measure. For $\chi\ne0$ this equation has $G''=QG$ with $Q=O(1/\rho)$ near the tip.

## A quantitative endpoint test

The cubic carrier $\Lambda\sim8\rho^3/(3\pi)$ implies $z=G/\rho^m\in L^2$ for $m=3$ if $u\in L^2$. For an oriented form input $u\in H^1$ with zero tip trace, Hardy's inequality gives $u/\rho\in L^2$, hence $m=4$.

Suppose $G''=QG$ with $Q$ locally integrable in the open cap. If $|\rho^2Q|\le c$ almost everywhere on a tip interval, then $G''$ is integrable up to the tip because $|G''|\le c\rho^{m-2}|z|$. Both $G$ and $G_\rho$ have finite limits there. A nonzero constant or linear leading term contradicts $z\in L^2$, so both limits vanish. Integrating twice from the tip yields
$$
 |z(\rho)|\le c\int_0^1(1-t)t^{m-2}|z(t\rho)|\,dt .
$$
On $(0,R)$ inside that interval the $L^2$ norm of the right side is at most
$$
 c\|z\|_2\int_0^1(1-t)t^{m-5/2}\,dt
 =\frac{c\|z\|_2}{(m-3/2)(m-1/2)} .
$$
For $c>0$ and nonzero $z$ the estimate is strict. The dilation actually uses $t^{-1/2}\|z\|_{L^2(0,tR)}$, which loses a nonzero tail for all sufficiently small $t$. If $G$ vanishes on a tip interval, interior uniqueness for the linear equation extends the zero to the entire cap.

Consequently a nonzero solution must have essential supremum of $|\rho^2 Q|$ **above $15/4$ for bare square-integrability, or above $35/4$ for the oriented form input**, on every tip interval. The thresholds are sharp locally for pure powers. The borderline $G=\rho^{m-1/2}$ fails by a logarithm, while slightly larger exponents give admissible local behavior. The stationary equation misses even the first threshold.

For $\chi\ne0$ the same obstruction holds at an instant if the entire additional force in that equation, including any temporal terms, is a multiple of $G$ with coefficient $o(\rho^{-2})$ near the tip and locally integrable throughout. In particular it covers bounded ratios of time derivatives to $G$ with regular coefficients, as for smooth finite pushes with bounded speed and acceleration. It does not apply merely because the absolute force is bounded. A different principal derivative, independent source, changes of the carrier or mixing with other normal fields require a new equation.

## Reconstruct the missing derivative at every depth

Take the positive [pushed profiles](cycle_width.md) $G_a(y)=\sqrt{dx/dy}\,G_0(x)$, $\tan y=d\tan x$, $d=e^a$, $G_0(x)=\sqrt{15/(2\pi)}\cos x\,\Lambda(x)$. At a fixed profile the required extra derivative against $\delta P$ is unique up to a constant. Choose zero probability mean. Integration by parts and the even median condition give
$$
 U(y)=\ell+\chi G_a''/G_a-\Pi\sec y/\zeta,\qquad
 \int P U\,dy=0 .
$$
Thus $\delta H=-\int U\,\delta P\,dy$ for the current two readings. This gives a force test at each state. It does not establish that $U$ arises from one additional energy over a family of states.

One consequence concerns the label response. At fixed $u$ the change through $\Lambda$ alone has $\delta H=4\int FPU\,\delta F/\Lambda\,dy$. If the full independent Euler derivative vanishes, the total first variation through this same normalized profile also vanishes. Explicit dependence on the material or metric can still contribute. There is no reason to impose the [tied tip ratio](recovery_pressure.md) on the independently varied state.

For every finite $d>0$ the original pole distance is $\arctan(d\tan\rho)=d\rho+O(\rho^3)$. The Jacobian and the even expansion of the original sine give
$$
 G_a=\sqrt{P_8}\rho^4[1+O(\rho^2)],\qquad
 P_8=\frac{160d^9}{3\pi^3},\qquad
 U=\frac{12\chi}{\rho^2}-\frac{\Pi}{\zeta\rho}+O(1).
$$
The expansions are differentiable. In particular there is no relative linear correction to $G_a$ to cancel the angular term. The product $UG_a$ is only of order $\rho^2$ or smaller and the probability-weighted terms are integrable. A singular coefficient per unit amplitude does not require a divergent physical pressure.

## Which pressure has to be transmitted?

Use the [round radial Ward equation](cycle_transfer.md) at zero momentum rate with $\Theta=\Pi P\sec y/\zeta$ and zero tip traction. For the real pushed state set
$$
 p_{\rm req}(y)=\frac{\Pi}{\zeta}\int_y^b P(z)\sec z\tan z\,dz,\qquad
 p_{\rm kin}=\chi[(G_a')^2-G_aG_a''] .
$$
Direct differentiation gives $p_{\rm kin}'=-\chi P(G_a''/G_a)'$. Therefore the exact pressure difference is
$$
 p_{\rm req}=p_{\rm kin}+p_{\rm res},\qquad
 p_{\rm res}'=P U',\qquad p_{\rm res}(y)=-\int_y^b P(z)U'(z)\,dz .
$$
Its sign follows from the force on the supporting sector. Including a radial momentum rate adds $\partial_u\int_y^b M\,dz$ to the pressure requirement in proper time $u$. This term cancels over a cycle only for returning momentum. Near a tip,
$$
 p_{\rm kin}=4\chi P_8\rho^6+O(\rho^8),\qquad
 p_{\rm req}=\frac{\Pi P_8}{7\zeta}\rho^7+O(\rho^9).
$$
The pressure mismatch persists even if an integrated balance is arranged.

The kinetic stress here is the translation stress of the squared gradient. Its integral is $2\chi(N+1/4)$. If instead the **entire** cost including its offset were to scale with inverse radial length squared, its integrated metric pressure would be $2\chi N$. The offset then changes the integrated result by $-\chi/2$. A local distribution of that metric correction does not follow from uniform scaling. Inertia, explicit carrier or metric dependence and any change in angular loading must be varied consistently. Counting both integrals as separate stresses would duplicate the gradient.

At release the required integral is $\Pi W$ from the saved angular thrust. The [ball calculation](../src/bhsm/systems/redistribution_normal.py) gives the following mutually exclusive comparisons.

| Sole term tested against the integral | Required $\chi/\Pi$ |
|---|---|
| Kinetic stress | $(0.02845743,0.02845744)$ |
| Uniform inverse-square scaling of the whole cost | $(0.03179712,0.03179713)$ |

For the first ratio $p_{\rm res}$ is negative at $\rho=0.01$ and positive at $\rho=1.56$. The [independent tests](../tests/test_systems_redistribution_normal.py) vary the normalized bare state, differentiate the pressure difference and check both singular coefficients and the two pressure powers. The parent action still has to supply the actual normal evolution and its metric work.
