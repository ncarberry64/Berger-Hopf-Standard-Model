# Can the charged state itself move through depth?

[Depth response](BHSM_DEPTH_RESPONSE.md) · [Carrier](normal_domain.md) · [Previous obstruction](redistribution_normal.md) · [Calculation](../src/bhsm/systems/depth_domain.py) · [Tests](../tests/test_systems_depth_domain.py)

**Yes in a conditional first-order comparison.** The angular derivative supplies a term missing from the earlier squared normal test. It also changes the allowed states. The old angular doublet fails the cubic carrier test as a regular separated mode. Higher modes can move charge across the median and retain a circulating current. Matching three readings of the previous contact still leaves the wrong depth profile and a large energy deficit for the explicit replacement below.

## Keep both poles and both signs

Test the round *differential* at one frozen radius $R=\zeta r$, with $\rho$ measured from the north pole, $s=\sin\rho$, $c=\cos\rho$, $0<\rho<\pi$. This assumes a spatial metric $R^2(d\rho^2+s^2 d\Omega_3^2)$ for transport. It specifies neither the pure-energy geometry nor the material equation. Use time $t_{\rm proper}/R$ and energy $RH$. Keep the [saved sign of the common connection](mixed_induction.md), charge $-1$, angular potential $A_i\omega^i$, radial gauge and dimensionless scalar potential $\Phi$. Assume a vectorlike charged Dirac field with constant $\mu=mR$. The radius ratio and mass are comparison inputs from the saved contact. This tests a conditional charged extension on the two-cap $S^5|_4$ geometry. It supplies neither the map from the intrinsic $S^4$ effective theory nor an extension of its chiral electroweak fields. The angular $n$ below labels spatial harmonics only.

Write $X,Y,Z$ for Pauli matrices on the two legs and $\sigma$ for angular spin. In the coframe $d\rho,s\omega^i$ the mixed spin connections have coefficient $\cot\rho$ in each angular direction. Their contraction gives $3\cot\rho/2$, also half the log derivative of the measure. The radial matrix $Y$ anticommutes with the mass $X$ and the three angular matrices $Z\sigma_i$. With the [angular convention](hopf_zero.md),
$$
 H_{\rm loc}=\mu X-iY(\partial_\rho+3\cot\rho/2)
       +Z(D_3+\sigma\cdot A)/s-\Phi,\qquad D_3=3/2+2\sigma\cdot J .
$$
Here and below operators in the equations are in parent units. Pass to half-densities by multiplying by $s^{3/2}$ and rotate the legs by $(X+Z)/\sqrt2$. The result is
$$
 H=iY\partial_\rho+\mu Z+X(D_3+\sigma\cdot A)/s-\Phi,\qquad
 H_{0,\lambda}=
 \begin{pmatrix}\mu&\partial_\rho+\lambda/s\\-\partial_\rho+\lambda/s&-\mu\end{pmatrix}.
$$
The second matrix is the free block on a $D_3$ eigenstate. Hence
$$
 H_{0,\lambda}^2=\mu^2-\partial_\rho^2+
                  (\lambda^2-\lambda cZ)/s^2.
$$
The $\lambda c$ term comes from differentiating $1/s$. The free radial operator already includes the angular derivative. Adding the old scalar normal cost here would change the problem.

At spin $j=n/2$, the generator $F=J+\sigma/2$ gives aligned $F=j+1/2$, $\lambda=n+3/2$, and companion $F=j-1/2$, $\lambda=-n-1/2$ for $n>0$. The vector connection can mix the two at fixed $n$. Put $\ell=|\lambda|$, $\epsilon=\operatorname{sign}\lambda$. Near the north pole the coupled first-order equations have leading derivative matrix $\lambda Z/\rho$. The singular solution has a component of order $\rho^{-\ell}$ outside $L^2$. For positive $\lambda$ the regular components start at $\rho^\ell,\rho^{\ell+1}$, interchanged for negative $\lambda$ or at the south pole. This follows by integrating the equation for the suppressed component with the regular leading one as its source. A vanished source can suppress it further. With bounded $\Phi,A/s$ the singular matrix is unchanged. The thresholds below apply to regular separated modes with nonzero leading coefficient and to the explicit free basis. A coupled state requires checking the components actually excited.

Apply the [identity carrier](normal_domain.md) once on the amplitude,
$$
 \Lambda=1-[1-2(\rho-sc)/\pi]^2\sim 8\rho^3/(3\pi).
$$
The bare half-density then starts at $\rho^{\ell-3}$. Its square is integrable for $\ell>5/2$. Its derivative is square integrable with zero tip trace for $\ell>7/2$. The equalities diverge logarithmically. Equivalently, the lower coefficient $\ell(\ell-1)$ in the square passes the [strict endpoint tests](redistribution_normal.md) $15/4,35/4$ respectively.

| Bare requirement | Least aligned $n$ | Least $n$ admitting both signs |
|---|---:|---:|
| $L^2$ | 2 | 3 |
| $H^1_0$ | 3 | 4 |

Thus $n=4$ is the first complete block passing both tests. This does not rule out special cancellations at lower $n$, compactly supported data at an instant, or other carrier or interface laws.

## An exact radial basis

Let $a=\ell-1/2$, $b=\ell+1/2$. For each integer $h\ge0$ take the two normalized functions
$$
 f_h=s^\ell\sqrt{1+c}\,P_h^{(a,b)}(c)/\sqrt{N_h},\qquad
 g_h=s^\ell\sqrt{1-c}\,P_h^{(b,a)}(c)/\sqrt{N_h},
$$
where $P_h^{(a,b)}$ is Jacobi and $N_h$ is its squared norm for weight $(1-c)^a(1+c)^b\,dc$. Reflection gives the same norm for $g_h$. The change of measure $d\rho=-dc/s$ reduces each component to the corresponding complete polynomial basis. Use $U_h=\operatorname{diag}(f_h,g_h)$ for positive $\lambda$, $\operatorname{diag}(g_h,-f_h)$ for negative. Differentiating the Jacobi polynomials gives
$$
 (-\partial_\rho+\ell/s)f_h=k_h g_h,\quad
 (\partial_\rho+\ell/s)g_h=k_h f_h,\quad
 H_{0,\lambda}U_h=U_h(k_hX+\mu Z),\quad k_h=\ell+1/2+h .
$$
In the first identity the polynomial relation is $(1+c)P'_h+bP_h=(h+b)P_h^{(b,a)}$ with $P_h=P_h^{(a,b)}$. Reflection yields the second. This fixes relative signs and gives free energies $\pm\sqrt{k_h^2+\mu^2}$. Each function continues through the median. Imposing an even cap by itself would remove some charge transfer. The [coupled calculation](../src/bhsm/systems/depth_local.py) uses $|dc|/2$ for quadrature, so its basis functions are $\sqrt{2/s}$ times these half-density entries. The [independent checks](../tests/test_systems_depth_domain.py) compare both angular signs at complex occupations, including charge, radial flux, angular current and electric energy.

## Charge, work and radial pressure

Take $h=0$, $k=\ell+1/2$, $E=\sqrt{k^2+\mu^2}$, $I_m=\int_0^\pi s^m d\rho$, $P=s^{2\ell}/I_{2\ell}$. Compare the two opposite occupations of the radial pair with difference $d_xX+d_yY+d_zZ$, $|d|=1$. Use a common angular mixture with spin average $v$. Uniformly average over the $n+1$ spectator states. Unitarity of the spin-$j$ matrix on each $S^3$ contracts the spectator sum to the identity on the orbital index. The resulting invariant currents are homogeneous on that orbit. There is no angular localization claim.

Since $U_0^\dagger U_0=P(1+\epsilon cZ)$ and $U_0^\dagger X U_0=\epsilon sP X$ with the same factor for $Y$, the signed readings per $d\rho$ are
$$
 q=-2\epsilon cP d_z,\quad j_\rho=2\epsilon sP d_y,\quad
 j_{\rm ang}=-2\epsilon sP d_x v,\quad
 Q(\rho)=\int_0^\rho q\,du=-\epsilon sP d_z/k.
$$
Here $j_{\rm ang}$ uses orthonormal components. Its coupling to the angular covector has a further $1/s$. The free equation $\dot d=2(k,0,\mu)\times d$ gives $\dot Q=-j_\rho$ at every cut with zero endpoint flux. The real radial derivative stress is $\Re\operatorname{tr}[(d\cdot\sigma_{\rm leg}) U_0^\dagger iY U'_0]$. The angular trace follows from $X D_3/s$. Consequently
$$
 p_\rho=P d_x,\qquad \Theta=2\ell P d_x,\qquad
 \partial_\rho p_\rho-\cot\rho\,\Theta=0 .
$$
The free radial energy flux vanishes. The real symmetrized spatial derivative has zero momentum for the real diagonal basis, and $\{-Y,kX+\mu Z\}=0$ after the common factor from $U_0^\dagger YU_0$. The local energy $2P(kd_x+\mu d_z)$ is constant. These are integrated angular densities, with the area factor already included. They are not a pressure law for the enclosing material.

A reversible control takes $d$ at angle $\theta$ to the energy axis,
$$
 d=(k,0,\mu)\cos\theta/E+
 [(\mu,0,-k)\cos(2Et)/E+(0,1,0)\sin(2Et)]\sin\theta .
$$
For the saved mass, $\lambda=11/2$ and illustrative $\theta=\pi/4$, northern charge runs from $-0.159526$ to $+0.159501$ in a cycle of period $0.523599$ while $d_x>0.707$. The pressure depends on $d_x$, so the charge can move substantially with little change in this stress. For $v\ne0$ the angular current retains its sign and handedness in the interior. In the chosen coframe an invariant one-form $u$ has $u\wedge d_3u=2|u|^2\,{\rm vol}_3$ on the unit orbit. A handed current does not by itself imply a nonzero electric field or a protected knot.

The [common Maxwell coefficient](return_radial.md) $C_Q=64\pi^2/3$ includes the reflected pair. On the full interval each half has electric weight $W=RC_Q\Lambda s^3/2$. Gauss would require $E_\rho=Q/W$, with
$$
 H_{\rm Gauss}=\int Q^2/(2W)\,d\rho=Gd_z^2,\quad
 G=\int_0^\pi \frac{P^2\,d\rho}{RC_Q k^2\Lambda s},\quad
 \dot H_{\rm Gauss}=-\int j_\rho E_\rho\,d\rho.
$$
Here $G\simeq0.000134217$. The energy runs from zero to $0.000067119$ in parent units. It returns over a complete free beat but needs instantaneous work absent from free evolution. The control tests signs, boundary flux and stresses. It cannot demonstrate self-consistent recovery.

## Work backward from the previous contact

For magnetic weight $M$ of $F_z$, the aligned angular coefficients on $(|M-1/2,\uparrow\rangle,|M+1/2,\downarrow\rangle)$ are $(C,D)$ with $C^2=1/2+M/(n+1)$ and $D^2=1-C^2$. The companion has $(-D,C)$. In a fixed branch the projected spin vector is $2\epsilon F/(n+1)$. Vary the [axial metric](round_stress.md) at fixed volume. Besides the spin connection the angular operator contains $2(\sigma_xJ_x+\sigma_yJ_y)/A+2\sigma_zJ_z/C_{\rm axis}$. At the unit round point the axial stress per $2P d_x$ is $\epsilon(1/2+2\langle\sigma_zJ_z\rangle)=4M^2/(n+1)-\epsilon/2$. Subtracting the transverse average gives
$$
 g_M=\frac{3[4M^2/(n+1)-\epsilon/2]-\ell}{2}.
$$
For $n=4$ this is $1.2M^2-3.5$ on the aligned branch and $1.2M^2-1.5$ on its companion. This stress can have either sign without changing the coframe hand.

Read the [old launch](return_contact.md) once. Its rotating extreme projectors give transverse current $J_*=-0.115390326$ and axial matter generator $L_*=-0.998334247$. Its total axial gap was $D_*=2.014798182$ in intrinsic units $rH$. Test the *opposite* matter gap as an inverse target. The old angular doublet had no free trace-free load. This test asks what an alternative state would need to supply if the old other loads were held fixed.

Use the stationary $n=4$ aligned pair $d=(k,0,\mu)/E$. Prepare angular mixtures $\tau+\delta,\tau-\delta$ on the positive and negative legs. On $M=(-3/2,-1/2,1/2,3/2)$ take
$$
 \operatorname{diag}\tau=(1-p,p,p,1-p)/2,\quad
 \tau_{-1/2,1/2}=\tau_{1/2,-1/2}=b,\quad
 \delta=\operatorname{diag}(-1,0,0,1)L_*/6 .
$$
Set all other entries to zero. Both have unit trace and are positive if $|b|\le p/2$, $|L_*|\le3(1-p)$. The joint difference is $(d\cdot\sigma_{\rm leg})\otimes\tau+1\otimes\delta$. The latter term carries the generator $2\operatorname{tr}(F_z\delta)=L_*$ but drops out of charge, common angular current and free angular stress. The first has $v_x=6b/5$. Its sole coherence couples weights with zero sum, cancelling the mixed axial stresses. No coherence spans two units of $M$, so the transverse stresses agree.

Solve two remaining conditions in intrinsic units, the second against $h=s^2$,
$$
 \frac{2d_x}{\zeta}(-0.8-2.4p)=-D_*,\qquad
 -\frac{2d_x}{\zeta}\frac{6b}{5}\int P h\,d\rho
 = J_*\int\frac{15\Lambda^2s}{4\pi\zeta}h\,d\rho .
$$
They give $p=0.11212645$, $b=0.04939265$, strictly inside the positivity limits. The angular populations are chosen for this test. The $s^2$ force agrees at $-0.10310822$, while $s^4$ gives $-0.09623434$ against $-0.09407164$. The new current density vanishes as $s^{11}$ in this connection variation, compared with the old $s^7$. One force and two integrated constraints cannot identify a local solution.

### Can the saved energy pay for this replacement?

The old launch including its larger pulse had $rH=5.10371144$. The new stationary pair alone has $2E/\zeta=11.30740796$. Even allowing **both** old angular connections to vary cannot recover the gap for this fixed pair under the following assumptions.

Keep even invariant fields, the [old neutral insertion](return_contact.md) $Q_i/8+S_i/4$, positive scalar modulus and nonnegative other terms. This is only an energy comparison of spatial couplings. Write $C_d=5\pi^2$. In $rH$ units the angular magnetic pieces are $rC_i\int\Lambda |A_i|^2/s\,d\rho$ for the common and difference fields. Their sources are
$$
 J=-2P d_x v/\zeta,\qquad J_d=-J/8+P L_* \hat z/(10\zeta s).
$$
Indeed the spin insertion from $\tau$ is odd in $c$ and drops out against even fields, while $\operatorname{tr}(\sigma\delta)=L_*\hat z/5$. Drop positive gradients and kinetic field terms and complete the two squares pointwise. The mass contribution to this fixed pair is nonnegative. Use $|v|,|L_*|,d_x\le1$ and the [carrier inequality](electron_stability.md) $\Lambda\ge8s^3/(3\pi)$ to find
$$
 rH\ \ge\ \frac{2kd_x}{\zeta}
 -\int\frac{s}{4r\Lambda}\left(\frac{|J|^2}{C_Q}+\frac{|J_d|^2}{C_d}\right)d\rho
 \ \ge\ \frac{2kd_x}{\zeta}
 -\frac{3\pi}{8r\zeta^2 I_{11}^2}
 \left[\left(\frac1{C_Q}+\frac1{64C_d}\right)I_{20}+\frac{I_{18}}{400C_d}\right]
 >11.30 .
$$
Changing the occupied states, material energy, field weights or allowed spatial couplings changes this bound. It excludes interpreting this explicitly prepared stationary pair as a redistribution of just the saved launch energy. The coupled transport test must account for its own preparation and work.
