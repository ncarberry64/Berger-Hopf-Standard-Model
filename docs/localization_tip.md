# Can angular separation restore the material at the poles?

[Main study](BHSM_LOCALIZATION.md) · [Saved material equation](differential_material.md) · [Calculation](../src/bhsm/systems/localization_tip.py) · [Checks](../tests/test_systems_localization_tip.py)

**The separated charges produce a field, but the field supplies too little pressure near the tips of the saved parent.** The dipole field can even diverge there. Its material reaction still decays too quickly. The conclusion holds after granting complete cancellation of the integrated load by some other mechanism.

## What the force would have to do

Keep the previous folded depth $x$, distance $\rho=\pi/2-x$, $s=\cos x$, material label $F$, $\tau=F_x$, $\Lambda=1-F^2$, $G=15\Lambda^2/8$, $P=G\tau$. The saved branch has $u=(\sqrt{33}-1)/8$, $a=2u+1$, $\tau\sim t_0\rho^{2u}$, $\Lambda\sim l\rho^a$ and $P\asymp\rho^{3a-1}$. The [saved comparison](differential_material.md) gives the angle derivative from an extra material load $H_F=\delta(rH)/\delta F$ as

$$
 4\cot(2f)\tau\left[D+\int_x^{\pi/2}H_F\,dx'\right],
 \qquad D=-\int_0^{\pi/2}F H_F\,dx.
$$

The prefactor scales as $\rho^u$. Once the total $D$ vanishes, the quartic residual with coefficient $-0.7745798222$ scales as $\rho^{9u-4}$. Cancellation therefore requires an extra primitive with nonzero coefficient at $\rho^\gamma$, $\gamma=8u-4=0.74456265$. This is a necessary condition in the angular average. A full solution would also have to satisfy the angularly varying material equation.

## Gauss field and both material variations

Use probability Haar measure on the unit three-sphere, with real pairing $\langle\cdot,\cdot\rangle$. The hole and the knot have the same depth law. Their signed contrast $Y$ is the difference of separately normalized densities $(-t)_+^4$ and $(t-1/2)_+^4$, $t=\cos\theta$. The depth source $Q=P Y$ has zero angular average at every depth. Here $Q$ denotes the source per depth, distinct from the integrated radial flux in the earlier comparison.

Use $R=\zeta r$, $N=(64\pi^2/3)R$, $p=\Lambda s^3$ and $\mathcal A_h=-\sum_i h_i^{-2}X_i^2$ with invariant unit round derivatives $X_i$ and principal factors $h=(e^{-q},e^{-q},e^{2q})$. The angular operator at degree $n$ and twice Hopf weight $k$ has eigenvalue $[n(n+2)-k^2]/h_1^2+k^2/h_3^2$. For the mean-zero potential with even middle condition and finite energy at the tip,

$$
 -(p\Phi_x)_x+\frac{p}{s^2}\mathcal A_h\Phi=Q/N,\qquad
 E^2=\|\Phi_x\|_2^2+\langle\Phi,\mathcal A_h\Phi\rangle/s^2,\qquad
 rH=\frac{N}{2\zeta}\int p E^2\,dx .
$$

At fixed metric, differentiating the inverse Gauss operator gives $-\tfrac{N}{2\zeta}\int \delta p E^2\,dx$. There is also $\zeta^{-1}\int\langle\delta Q,\Phi\rangle dx$ when the source changes. With $Y$ fixed in depth coordinates and $\delta P=(G\delta F)_x$, integration by parts gives

$$
 H_F^{\rm fixed}=NFs^3 E^2/\zeta,\qquad
 H_F^{\rm extra}=-G\partial_x\langle Y,\Phi\rangle/\zeta .
$$

The tied source contributes the sum. The first term gives a negative moment and a positive primitive. The second can have either sign. This variation tests the electrostatic part alone. It does not supply the reaction of newly excited currents, spinor gradients or the metric.

## One harmonic and the full tower

Near the tip $h_i\to1$ with positive-power corrections. Inserting $\Phi\propto\rho^\beta$ gives

$$
 \beta(\beta+a+2)=n(n+2).
$$

For $n\ge1$ the negative root has infinite energy. The positive root increases from $0.62371884$ at $n=1$. The particular power for fixed contrast is $3a-1-(a+1)=4u$, allowing a logarithm at coincidence. The regular dipole thus gives primitive powers $2\beta+2=3.24744$ and $2a+\beta=4.99600$ for the fixed and extra terms. Higher modes give at least as much decay. The fixed term would need $\beta=(\gamma-2)/2=4u-3=-0.62771868$, or a field scaling as $\rho^{-1.62771868}$. Even changing $u$ within $(1/2,1)$ would require $n(n+2)=6u(4u-3)$ for a matching regular homogeneous potential. The only candidate is $n=1$, $u=(3+\sqrt{17})/8$. It violates the [saved wave balance](renewal_profile.md) $2u(2u+a)=4$.

A sum over arbitrarily high degrees requires its own argument. Write $\|\cdot\|_{-1}$ for the dual of the round angular gradient norm on mean-zero functions. Set $m=a+\gamma$. A sufficient condition for the exclusion is

$$
 \int_0^{\rho_0}\rho^{-m}\frac{s^2}{p}\|Q\|_{-1}^2\,d\rho<\infty,
 \quad\text{equivalently for }Q=P Y,\quad
 \int_0^{\rho_0}\rho^5\|Y\|_{-1}^2\,d\rho<\infty.
$$

Test the weak equation by $\eta\Phi$, with $\eta=\min(\rho^{-m},\epsilon^{-m})$ cut off smoothly away from the tip. Integrating the mixed term by parts yields $-\tfrac12(p\eta_\rho)_\rho\|\Phi\|_2^2$. This is nonnegative near zero since $p\rho^{-m-1}\sim l\rho^{2-\gamma}$ has positive derivative there under the saved differentiated powers. The jump at $\epsilon$ also contributes positively. The cutoff costs only finite energy on a fixed annulus. Angular coercivity and Cauchy–Schwarz absorb the source uniformly in $\epsilon$. Passing to the limit gives $\int\rho^{-m}p E^2\,d\rho<\infty$. Hence the fixed primitive is $o(\rho^\gamma)$.

For the tied term, test on an annulus $[\delta,2\delta]$ against a smooth compactly supported $\psi(\rho/\delta)$. After integration by parts $|(G\psi)_x|\le C\rho^{-a}P$. The same two weighted integrals bound the pairing by $o(\delta^\gamma)$ since $\rho^{-a}=\rho^\gamma\rho^{-m}$. A compensating primitive $c\rho^\gamma$ with $c\ne0$ would give a nonzero coefficient for a positive test. This rules out the required reaction even for depth-dependent angular shapes held fixed during variation.

The criterion allows substantial angular concentration. For a packet $W$ normalized at each depth, Sobolev embedding on the three-sphere and Hölder give $\||W|^2\|_{-1}\le C\|W\|_2\|W\|_{H^{1/2}}$ on mean-zero tests. Finite absolute first-order angular energy $\int (P/s)\|W\|_{H^{1/2}}^2\,dx$ suffices for each leg since $P/s\asymp\rho^{6u+1}$ and $6u+1<5$. A bounded signed expectation alone does not imply this norm bound. For an independent fixed-source half-density $B=\Lambda v$ in the [normal domain](normal_domain.md), $v\in H^1_0$ in depth with values in angular $L^2$ gives $\|B\|_2^2=o(\rho^{2a+1})$. For mean-zero bilinear charge the weighted source integral is then bounded near zero by a constant times $\int \rho^{1-\gamma}\|B\|_{H^{1/2}}^2\,dx/s$. Finite absolute angular energy suffices here too.

## A separate check on the integrated load

The following numerical bound is conditional on continuum envelopes. At 288 nodes of the 40-mode solution $\tau/s^{2u}$ ranges from $1.04805806$ to $1.09077665$, and $3/\max_i h_i^2\ge2.92356250$. Assume throughout the cap $c_-=1.04\le\tau/s^{2u}\le c_+=1.105$ and $3/\max_i h_i^2\ge g=2.90$. The samples check these assumptions only on the grid. The local result above needs neither numerical envelope.

Set $A^2=\int s^3 E^2\,dx$. Testing with $\Phi/\Lambda$ is justified by the stronger weighted estimate above. The mixed term has magnitude at most $b A^2/(2\sqrt g)$ for $b=a c_+/c_-$, since $s|\Lambda_x|/\Lambda\le s\tau/(1-F)\le b$ by integrating the lower density bound. With $Z=\sqrt3\|Y\|_{-1}$ the source pairing is at most $ZA\sqrt{\int P^2/(\Lambda^2s)\,dx}/(N\sqrt g)$. Changing variables to $F$ bounds the integral by $15c_+/8$. Also $F\le c_+\sin x$, $1-F\le c_+(1-\sin x)$, so $\Lambda\le c_+^2s^2$. Therefore

$$
 NA\le W=\frac{Z\sqrt{15c_+/8}}{\sqrt g-b/2},\qquad
 \sqrt{\int F^2G^2/s^3\,dx}\le U=(15/8)c_+^5\sqrt{8/105}.
$$

Normalized packet integrals give $\|Y\|_2<5.10$ and $Z<3.76$ using degrees one and two explicitly and bounding the Parseval remainder with eigenvalue at least 15. With $N\ge225$ and $\zeta\ge1.09$,

$$
 |D_{\rm fixed}|+|D_{\rm extra}|
 \le \frac{W^2+W\|Y\|_2 U}{N\zeta}\le 0.584437 .
$$

This is smaller than the saved $+1.4445392$ if the other loads stay unchanged. A new localized solution will generally change those loads. The pressure test points to the need to compute their reaction or change the material branch, even if a separate response cancels the integrated moment.
