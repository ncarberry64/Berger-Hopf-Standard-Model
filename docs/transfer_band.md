# Can redirection leave a lasting local difference?

[Study](BHSM_PATTERN_TRANSFER.md) · [First angular response](transfer_rays.md) · [Calculation](../src/bhsm/systems/transfer_band.py) · [Independent time integration](../tests/test_systems_pattern_transfer.py)

The [previous obstruction](seed_beats.md#can-the-earlier-paired-current-compensate-it) singled out a difference between currents on the two angular planes. A reflection-even response cannot change it. Here we work backward from the need for an imbalance without turning the parent as a whole. Then we follow the flow forward through a finite preparation, including its reaction during contact. We use no particle masses, mixing angles or required correction amplitudes to choose the paths.

## A controlled redirection

Use the [stationary passing intensity](circulation_streams.md) $I(u,v)$ in the same unit optical chart. The direction labels are $u=L_1$, $v=L_2$ with measure $du\,dv/2$ on $|u|+|v|\le1$. Put $p=u+v$, $m=u-v$ and $\sigma=\sqrt{(1-p^2)(1-m^2)}$. On an unperturbed path
$$
 2y-1=pm+\sigma\cos(2\theta),\qquad \dot\theta=1.
$$

Test the following incidence condition. At an outward crossing of $y=|u|$ redirect a small fraction of the passing population if $l<|u|<h$. At that point the magnitude of the first angular rate is one. Reverse the two angular velocity components together, keeping radial velocity and energy. This is a trial rule for a geometry that can turn paths back. Its angular acceptance and crossing surface are assumptions. No existing action selects this surface.

The paired paths have identical radial progress. Indeed
$$
 \sigma^2-(2|u|-1-pm)^2=4|u|[(1-|u|)^2-v^2]\ge0.
$$
Except on a set of measure zero there is exactly one such outward crossing per radial return $\pi$. A fractional exchange of opposite angular directions preserves positivity for the directly redirected population. It changes the intensity to first order by the fraction times
$$
 \Delta I=I(-u,-v)-I(u,v)=2[u\,o(u^2)-v\,o(v^2)]
$$
on the band. The function $o$ comes from the earlier stationary reconstruction. A completed passage gives the same change at every orbital phase. This change alone contributes no energy density or pressure tensor after the passage, by velocity reversal. During passage the radial and angular stresses can mix. A local reaction at the deflection is required.

## Select a band by momentum balance

Require $\int_{\rm band}(u,v)\Delta I=0$. The other four rotations vanish by angular averaging. At every time during a uniform sweep the same fraction of phases has crossed for every admitted label. The two rigid changes therefore vanish throughout. This concerns the **integrated** reaction. The new local currents need not cancel.

Folding to positive $u$ and substituting $v=(1-u)x$ gives ordinary polynomial integrals on a rectangle. A numerical root is
$$
 l=0.176369817873,\qquad h=0.712731941473 .
$$
The two residuals are below $10^{-11}$ before rounding. The endpoint derivative matrix is approximately
$$
 \begin{pmatrix}4.91571&14.40264\\13.68949&1.29271\end{pmatrix}.
$$
The endpoints are locally independent. This is one feasible angular selection, with no global uniqueness claim. The interval includes 59.58% of the reference label measure. This is neither a support ratio nor a fraction of the actual energy.

Use the complementary vector basis
$$
 K_j=\sqrt{j+1}\,[P_j^{(0,1)}(2y-1)\partial_\phi+
 P_j^{(0,1)}(1-2y)\partial_\psi],\quad j\ge1.
$$
Let $k_j$ denote its ray symbol, obtained by replacing the two derivatives by $u,v$. The direct source after one completed passage is $b_j=\int_{\rm band}\Delta I\,\overline{k_j}$, where the bar denotes orbital average. For example $\overline{k_1}=p(3m^2-1)/\sqrt2$. The first three values are $(-0.069519,0.004836,0.396592)$. If the geometry selects the second plane instead, the transformation $(u,v)\mapsto(-v,-u)$ preserves $I$, exchanges the bands and reverses every complementary source. This supplies both signs with the same underlying preparation cost.

For $w=R\cdot\sum\omega_j K_j$, the saved diagnostic is
$$
 D=16\int_0^1 w y(1-y)(1-2y)\,dy
 =\frac85\left[\frac{\sqrt3\omega_2+2\omega_3}{7}-\frac{\sqrt2\omega_1}{3}\right]=c^T\omega.
$$
To see this, $R\cdot K_j$ is $\sqrt{j+1}$ times the shifted Legendre polynomial of degree $j$ for odd $j$ and $j+1$ for even $j$. The diagnostic weight is $8(P_3-P_1)/5$. Higher shifts affect $D$ indirectly through the shared passing population. In the particle projection $D$ measures the neutral lepton drift difference $d_{N,2}-d_{N,1}/3$. Its sign is a diagnostic of the surrounding flow. It has no established identification with charge or spin.

## Include the motion while the paths change

All linear responses below are per unit of the **small total redirected fraction** $\epsilon$. Work coefficients multiply $\epsilon^2$. The calculation retains the odd response sector. The reflection-even sector decouples at linear order by symmetry of the stationary population. Other than the imposed path changes the particle source, lapse and scale are held fixed. Keep complementary shifts $1,\ldots,J$ and both [transverse strains](directional_flow_equations.md) of each odd degree up to $J$. This is a finite linear comparison.

Let $B(t)$ denote the directly redirected current, with $B(0)=0$. A ray redirected at the crossing has after elapsed time $s$
$$
 2y(s)-1=pm+(2|u|-1-pm)\cos2s+
 2\sqrt{|u|[(1-|u|)^2-v^2]}\,\sin2s .
$$
The uniform stream of encounters gives $B(t)=\int_0^t B'(s)ds$ during one passage, where
$$
 B'_j(s)=\frac1\pi\int_{\rm band}\Delta I\,k_j(y(s),u,v),\qquad 0<s<\pi .
$$
This formula sums the histories of rays that have already passed. In particular $B(\pi)=b$. Each derivative is a finite Fourier polynomial. The numerical integral sets $v=(1-u)\sin(\pi x/2)$ on the folded half. The direct tensor source vanishes in the retained strains since their symbols are even under joint angular reversal.

Use the [joint response](transfer_rays.md) at all positive frequencies through $2J$. If the stacked ray factors have angular rows $C_V$ and strain rows $C_T$, take $A_{jj}=\gamma/[2j(j+2)]$, $O=A[C_V,0]$, and
$$
 H=\begin{pmatrix}
 N^2+C_V^T A C_V & \sqrt\gamma C_T^T \\
 \sqrt\gamma C_T & \Omega^2
 \end{pmatrix}.
$$
Here $N$ contains the ray frequencies and $\Omega_j^2=4(j+1)(j+2)+0.8$. With $x$ the passing coordinates and normalized strains, start at rest and solve
$$
 x''+Hx=-O^TB,\qquad \omega=AB+Ox,\qquad
 E=\tfrac12(\|x'\|^2+x^THx)+B^TOx+\tfrac12B^TAB .
$$
Then $\dot E=\omega^T B'$. Redirecting equal-energy rays still requires work against the changing shift. The reported work is the cost in this odd projection. A physical parent must pay it and account for other sectors separately.

## A criterion independent of exact reinforcement timing

Put $H=V\,\mathrm{diag}(\nu_i^2)V^T$ and define
$$
 z_i=\nu_i^{-1}\int_0^\pi e^{i\nu_i s}(V^TO^TB'(s))_i\,ds,\quad
 d_i=(c^TOV)_i z_i/\nu_i .
$$
Take successive visits of relative strengths $w_j\ge0$, $\sum w_j=1$, starting at $j\pi$. These are the returns of the unperturbed paths. $w_j$ describes how much is transferred, without any adjustment to the oscillation phases. The first-order model uses the unperturbed population for each incremental transfer. An order-one redirection or repeated strong scattering would require new transport equations.

Integration by parts in the forced oscillator solution gives, after the last visit,
$$
 F_i=\sum_j w_j e^{i\pi\nu_i j},\quad
 D(t)=D_*+\operatorname{Re}\sum_i d_i F_i e^{-i\nu_i t},\qquad
 D_*=c^T(A-OH^{-1}O^T)b .
$$
The required work is $b^T(A-OH^{-1}O^T)b/2+\sum_i|z_iF_i|^2/2$. The first part prepares the mean. The second remains in the oscillations.

Extend the weights by zero at both ends and put $v_w=\sum_j|w_j-w_{j-1}|/2$. Multiplying the finite sum by $1-e^{i\pi\nu_i}$ gives
$$
 |F_i|\le\min(1,v_w/|\sin(\pi\nu_i/2)|).
$$
Use one at an exact resonance. Thus $D_*-\sum_i|d_i|\min(1,v_w/|\sin(\pi\nu_i/2)|)$ bounds $D(t)$ below for **all** later times. Equal weights over seven visits and a gradual rise and fall $(1,2,\ldots,7,6,\ldots,1)/49$ both have $v_w=1/7$. The encounter strengths may vary. The undisturbed return gives the reference spacing.

The same test tolerates timing variation. Let each copy of the one-passage response start at $j\pi+t_0+\delta_j$ with arbitrary common delay $t_0$. The common shift changes only phases. The additional reduction of the lower bound is at most
$
 \sum_i |d_i|\nu_i\sum_j w_j|\delta_j| .
$
This follows from $|e^{ix}-1|\le|x|$. As a fraction of a radial period, a weighted mean absolute delay of 0.4% is sufficient to retain the sign margin at $v_w\le1/7$. Seven equal transfers allow 1.2%. At $v_w\le1/12$ the sufficient allowance grows to 2.8%. Larger delays may still work. They concern translations of the same incident profile. A change of the propagation law or shape during passage needs its own test.

## Results and limits

Values below are rounded to the displayed figures in millionths per unit small redirection. The last column uses only $v_w\le1/7$.

| Highest degree | Mean | One passage at $7\pi/4$ from launch | Seven equal visits, lower bound | Uneven visits, lower bound |
|---:|---:|---:|---:|---:|
| 3 | 13.8610 | −7.4931 | 2.0341 | 0.678 |
| 5 | 13.8634 | −7.4967 | 2.0273 | 0.671 |
| 7 | 13.8632 | −7.4972 | 2.0272 | 0.671 |
| 9 | 13.8632 | −7.4972 | 2.0272 | 0.671 |

The single passage at degree nine has $D(3\pi/2)=18.1074$ in the same units and then crosses zero. For the gradual transfer, even the weaker bound gives $\langle w^2\rangle\ge105D^2/128$ by Cauchy–Schwarz. At degree nine this implies a mean square above $3.69\times10^{-13}\epsilon^2$. An additional free perturbation with quadratic energy below $1.25\times10^{-8}\epsilon^2$ cannot reverse the sign there, since its effect is bounded by $\sqrt{2E_{\rm extra}\,c^TOH^{-1}O^Tc}$. It need not decay.

The [record](../artifacts/systems/pattern_transfer.json) compares two quadrature orders and four truncations. The [tests](../tests/test_systems_pattern_transfer.py) integrate the driven equations and the work independently. All-time statements apply to the computed finite linear models. The numerical estimates are not interval enclosures or a continuum stability proof. A local moving surface that generates this angular selection, its energy and reaction, and a self-consistent timing of exposure remain open.
