# What a reversal costs the geometry

[Main study](BHSM_AXIAL_RESPONSE.md) · [Saved rotation](return_contact.md) · [Calculation](../src/bhsm/systems/axial_tensor.py) · [Tests](../tests/test_systems_axial_tensor.py)

**An off-diagonal strain that changes sign across the middle can turn a transverse field toward the axis.** It has positive energy. A mirror-symmetric pressure history cannot excite its odd part from rest. There is also a separate local constraint on the distribution of angular momentum. Applying the previous probability profile to that constraint produces a finite energy correction and a singular angular shift at the tips.

## Geometric coefficient and scope

Use the [weighted Einstein coefficient](BHSM_AETHER_EINSTEIN_CARTAN_JOINT_PUSHFORWARD_V15_75.md) with the [fixed cap convention](retarded_caps.md). The coordinate $\rho$ runs from north to south. Set $s=\sin\rho$, $t=\cos\rho$, $R=\zeta r$, $\eta=t_{\rm proper}/R$, and $\langle u\rangle=\int_0^\pi u\,s\,d\rho/2=\int_{-1}^1u\,dt/2$. All energies below are in $RH$ unless indicated. Hold fixed the lapse, normal length, fiber scale $R_F=2R$ and
$$
 W=\Lambda=1-F^2,\qquad F=1-2(\rho-st)/\pi .
$$
This retains the identity carrier of the [field comparison](return_radial.md) and freezes any other factor in $W$. In particular the calculation does not vary the additional strain-dependent factor of the original parent proposal. The fixed common kinetic coefficient $K_{F5}=1$ and ratio $K_{F5}/K_{G5}=R_F^2/2$ give
$$
 I=4\pi^2 R^3 K_{G5}=2\pi^2 R=3N/32,\qquad N=(64\pi^2/3)R.
$$
The measure of the unit angular orbit gives $2\pi^2$. The factor two comes from using $d\rho/2$ on the doubled interval. Only one metric kinetic term enters. The two gauge traces are already in $N$. At the saved radius $I=20.84177$. This normalization tests compatibility **if** the same coefficient law is used in these two sectors. It is independent of the four-dimensional homogeneous [shape calculation](return_shear.md).

Use the Levi-Civita geometric term. If instead the weighted first-order connection is varied without spin, the interior frame rescaling $\tilde e=W^{1/3}e$ absorbs $W$ into the five-dimensional Einstein term. Eliminating that connection gives $W\mathcal R+(4/3)W|\nabla\log W|^2$ up to a divergence, by the conformal transformation of scalar curvature. The extra term has no variation on the volume-preserving angular family here with fixed radial $W$. The tip flux is proportional to $s^3 W'$ and vanishes. This argument adds no spin source. The [retained spin and torsion calculation](../theory/ae32_c2_einstein_cartan_lr_action.md) has its own endpoint obstruction. This comparison makes no global Einstein–Cartan promotion.

## Which strain turns the field?

In an invariant unit coframe on $S^3$, take
$$
 R^{-2}g=-d\eta^2+d\rho^2+s^2(e^{2h})_{ij}\omega^i\omega^j,\qquad h=h^T,\quad {\rm tr}\,h=0.
$$
For every invariant symmetric trace-free matrix, contraction with the angular connection vanishes by antisymmetry. The radial divergence component is proportional to the angular trace. Hence the perturbation is transverse and traceless, including for a depth-dependent matrix. No linear momentum constraint comes from the time derivative of this strain alone.

The scalar curvature on an angular orbit with principal lengths $a_i=\exp h_i$ before the factor $s$ is
$$
 2\left[(\textstyle\sum a_i^2)^2-2\textstyle\sum a_i^4\right]/\prod a_i^2
 =6-8\,{\rm tr}(h^2)+O(|h|^3).
$$
The extrinsic curvature of a radial section has fixed trace $3\cot\rho$ and first-order trace-free part $h'$. The time section has first-order trace-free part $\dot h$. A prime means $\partial_\rho$ and a dot means $\partial_\eta$. Radial total derivatives involving the trace have no shape variation. In the angular sector the weighted Einstein action therefore contributes
$$
 L_2=\tfrac12 I\left\langle \Lambda s^2\,{\rm tr}
     (\dot h^2-h'^2-8h^2/s^2)\right\rangle .
$$
The pressure coupling is $+\langle h:\Pi\rangle$, varying the matter and field action with respect to the fractional metric. The [local stress](depth_local.md#the-pressure-the-parent-must-carry) has wave part
$$
 \Pi_{\rm wave}=\Lambda(a'a'^T-4aa^T/s^2-VV^T)
$$
up to its trace, in canonical field units with $V=\dot a$ at the background. Each gauge direction contributes once. An independent variation of the spatial source supplies its own stress.

Take $D=(e_y e_z^T+e_z e_y^T)/\sqrt2$ or the analogous $xz$ matrix, so $D:D=1$. The forcing of a shape coordinate $h=q fD$ is $\langle f D:\Pi\rangle$. The angular electric kinetic matrix is $e^{-2h}$, so at fixed canonical momentum the angular velocity changes by $2hV$ and the orthonormal electric coefficient changes by $hV$ to first order. An odd $f$ acting on an even transverse field produces an odd axial component. This statement concerns the physical metric variation at fixed canonical data. A rotation of the frame alone cannot establish the same effect. For even $\Pi$ the odd projection vanishes. An odd strain or its momentum requires an initial source or a demonstrated instability with a seed. A spatially even scalar change cannot provide this odd load on its own.

## Free frequencies and a bound independent of truncation

For the unsourced problem the shape operator is
$$
 \mathcal D f=-\frac{(s^3\Lambda f')'}{s^3\Lambda}+\frac8{s^2}f .
$$
Normalize the modes by $\langle\Lambda s^2 f_i f_j\rangle=\delta_{ij}$. The free coefficient energy is $I(\dot q^2+d q^2)/2$ at eigenvalue $d$. The finite-energy pole solution has power $a=(\sqrt{57}-5)/2$ from $a(a+5)=8$. The other power $-5-a$ is outside the norm domain. This gives a weighted energy test, without establishing a smooth metric at the collapse. For the unweighted control $\Lambda=1$ the exponent is 2 and the eigenvalues are $(n+2)(n+5)$. Using that control in the frozen weighted action would change the frequencies.

On the northern half $F(t)=(2/\pi)(\arcsin t+ts)$ is concave, $F(0)=0$, $F(1)=1$. For $k=8/(3\pi)$,
$$
 k s^3\le\Lambda\le s^3.
$$
Indeed the $t$ derivative of $\Lambda-b s^3$ is $s(3bt-8F/\pi)$. For $b=k$ this is nonpositive and the endpoint value is zero. For $b=1$ it changes sign once from negative to positive since $F(t)/t$ decreases from $4/\pi$ to 1. Both endpoint values then vanish. Reflection supplies the other cap.

Replacing $\Lambda$ by $s^3$ gives eigenfunctions $s^a P_n^{(a+5/2,a+5/2)}(t)$ with eigenvalues $(n+a)(n+a+6)$. Substitution gives the Jacobi equation, with polynomial completeness in the corresponding weighted space. The form and norm comparisons and the min-max principle bound every eigenvalue from below by $k(n+a)(n+a+6)$. Odd parity corresponds to odd $n$. A smooth trial $s^2t$ gives the other bound for the first odd mode,
$$
 15.97894<k(1+a)(7+a)\le d_1
 \le \frac{\langle\Lambda s^4(9t^4+2t^2+1)\rangle}
 {\langle\Lambda s^6t^2\rangle}=\frac{17752797}{928079}.
$$
The exact evaluation uses two integrations by parts,
$$
 \pi^2\langle\Lambda t^{2p}\rangle
 =\frac{32}{2p+1}\sum_{j=0}^{p}
 \frac{(-1)^j{p\choose j}}{2j+3}\int_0^{\pi/2}\sin^{2j+5}\rho\,d\rho .
$$
The next odd eigenvalue is above 37.28. The first odd frequency is approximately 4.35222, from the weighted form diagonalized in the comparison Jacobi basis. An independent test shoots the pole-regular ODE to zero at the middle. The saved angular frequency is 2.23213 on this clock. The inequalities exclude exact free odd shear resonance at that frequency and at twice it. They do not exclude sidebands or an instability of the interacting system.

## The independent angular momentum constraint

A vanishing tensor divergence leaves the angular **vector** constraint to solve. At the round background take $\omega^i\mapsto\omega^i+\beta^i d\eta$, $b=2\beta$, and $d\omega^i=2{*}\omega^i$ in the chosen handedness. The factor two makes $b$ act on the rotating three-vector by the usual cross product. A depth-independent change in $b$ changes the angular frame. The mixed curvature is $K_{\rho i}=-R s^2\beta_i'/2$ in one extrinsic-curvature sign convention. Its two symmetric entries give
$$
 L_{\rm geom,shift}=\frac{I}{16}\int_0^\pi m|b'|^2\,\frac{d\rho}2,\qquad m=\Lambda s^5 .
$$
For a wave, contracting $F$ with the normal gives $\dot a+b\times a$ at zero scalar potential. After the Legendre transform the shift multiplies the canonical angular generator. Write $\mathcal J$ per $d\rho/2$ for the full generator density in this restriction. At fixed canonical data the shift-dependent Hamiltonian is
$$
 -\int_0^\pi\left(b\cdot\mathcal J+\frac I{16}m |b'|^2\right)\frac{d\rho}2 .
$$
Thus with regular zero tip flux,
$$
 B(\rho)=\int_0^\rho\mathcal J\,d\rho,\qquad
 \frac I8 m b'=B,\qquad B(\pi)=0,\qquad
 H_{\rm red,shift}=\frac4I\int_0^\pi\frac{|B|^2}{m}\frac{d\rho}2 .
$$
There is no factor of one half in $B$. The reduced sign follows by integration by parts. Zero total generator enforces the endpoint condition, whereas a vanishing angular shift gradient needs $\mathcal J=0$ at every depth. The reduced energy is a constraint correction, with no independent propagating shift oscillator. When the earlier clock $\tau=\zeta\eta$ is used, replace $I$ in the shift expressions by $\zeta I$ for $b_\tau=b/\zeta$ and energy $rH$. The canonical angular generator is unchanged.

### Compare directly to the saved projected rotation

Keep the transverse wave and matter momenta of the [saved contact](return_contact.md) before including this constraint. As a compatibility test spread the opposite spin generator with the same [probability density](normal_domain.md#apply-the-carrier-once) $P=15\Lambda^2s^2/(2\pi)$ used to project the particle. This assumes the projected phase and charged partners cancel local gauge-charge terms in the angular shift variation. The integrated Gauss equation alone does not imply that assumption.

For the axial generator only, let $Y,Z$ be the transverse profiles of the two canonical oscillators in the original $\tau$ normalization. At rotation frequency $\Omega_\tau$ the field and opposite matter sources give
$$
 J=\Omega_\tau\langle\Lambda(Y^2+Z^2)\rangle,\qquad
 \mathcal J_z=\Omega_\tau s\Lambda(Y^2+Z^2)-JP .
$$
Both $Y$ and $Z$ are reconstructed from the **stored** projected amplitudes and frequency. Their common shape in the 32 stationary modes is proportional to the overlap vector divided componentwise by $d_i-\Omega_\tau^2$, where $d_i$ is the wave eigenvalue on the original clock. No previous disturbance histories enter. This reconstruction checks the axial component. Additional directions can contribute separately.

A single test $u=t^2$ yields
$$
 M=\int u\mathcal J_z\,d\rho/2=-\int u'B_z\,d\rho/2,
 \qquad H_{\rm red,shift}\ge\frac{4M^2}{I\int m |u'|^2d\rho/2}.
$$
The signed moment is .02677429 and the denominator integral before multiplying by $I$ is .12534435. The lower bound is .00109763 in $RH$, already 2.56 times the larger saved excess .000428632. Direct integration of the axial constraint gives .00116696, about 2.72 times that excess. This is a **background** correction at unchanged canonical data. It cannot be charged again every turn or identified with energy absorbed from the new disturbance. Allowing the fields and matter to readjust changes this comparison.

Near the north pole $(Y,Z)=\rho\,u_1+O(\rho^3)$ and $\Lambda\sim k\rho^3$. The matter contribution is $O(\rho^8)$, but the wave term begins at order $\rho^6$. Therefore
$$
 b_z'=\frac{8\Omega_\tau |u_1|^2}{7I\rho}+O(\rho),\qquad
 b_z=0.11834\log\rho+O(1)
$$
for the saved transverse data. The coefficient is .11151 on the earlier clock. The opposite endpoint follows by reflection. The energy density $|B_z|^2/m$ is $O(\rho^6)$, integrable even though the angular shift is singular. A constant change of angular frame cannot regularize it.

## Could a new probability profile remove the need for a shift?

Consider an exact stationary rotor in the same continuum projected wave equations, with a shared adjustable $P$ and no other angular support. Let $U$ collect the transverse profiles, and suppose $J\ne0$. Vanishing local imbalance requires $P\propto s\Lambda|U|^2$. Each wave reads the projection proportional to $\int P U_i/s\,d\rho/2$. The wave equation at a common frequency $\Omega$ in $\eta$ units has right side $C P/(s^2\Lambda)$ for a constant vector $C$. Substitute the required $P$, write $U=s v$, and set $p=\Lambda/s^3$. Absorb the common constant into $C_1$. Then
$$
 -\frac{(s^3\Lambda v')'}{s^3\Lambda}
 +\left(5-\cot\rho\,p'/p-\Omega^2\right)v=C_1|v|^2 .
$$
The coefficient in parentheses is bounded since $p=k+O(\rho^2)$ and $p'=O(\rho)$. The bare amplitude before the cubic carrier would have magnitude $\sqrt P/\Lambda\propto |v|/\sqrt p$. The stronger zero-trace domain of the [normal test](normal_domain.md) forces $v(0)=0$. A bounded solution has zero integration constant for $s^3\Lambda v'$ at the pole, since that weight vanishes as $\rho^6$. Integrating the equation once now bounds $|v'(\rho)|$ by $C_2\rho\sup_{u\le\rho}|v(u)|$ near zero. Integrating again forces this supremum to vanish on a small interval. Ordinary interior uniqueness gives $v=0$ throughout, contradicting the nonzero generator.

Thus a change of the projected probability alone cannot produce **exact** local angular cancellation on that domain. This does not give a uniform positive energy gap over all profiles. A different normal law, another angular source, a changed geometry or a solved nonzero shift would require its own test.
