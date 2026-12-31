# How much pressure can the returning field carry?

[Closure](BHSM_CLOSURE.md) · [Field return](redistribution_current.md) · [Material variation](material_reaction.md) · [Calculation](../src/bhsm/systems/closure_pressure.py) · [Independent checks](../tests/test_systems_closure_pressure.py)

**On the weighted round caps the electric dipole contributes positive radial support, but its material reaction creates a further imbalance near the poles.** Matching its energy to the saved photon also constrains the cost of making a magnetic field. At fixed geometry, the same projected current cannot then reproduce a nonzero returning transverse waveform. These conclusions concern one projection and one choice of launch field.

## One field and two work tests

Use the [reflected round caps](retarded_caps.md) with parent conformal clock $\eta$, depth $y$ from median to $b=\pi/2$, $c=\cos y$, $s=\sin y$, $F=2(y+sc)/\pi$ and $\Lambda=1-F^2$. Sum both caps. Use angular harmonics of unit root mean square. Denote the folded Maxwell coefficient before $\Lambda$ by $K>0$ in parent conformal units. In the convention of the cap action it includes $4\pi^2R_p$ times the common five-dimensional kinetic coefficient. Neither this coefficient nor the four-dimensional normalization follows from matching the angular harmonics.

Write $T_r,T_a$ for radial and tangential electric energies per depth, $N,B$ for mixed radial-angular and purely angular magnetic energies. With $\ell=T_r+T_a-N-B$, metric variation at fixed displacement and fixed kinetic weight gives
$$
 E=T_r+T_a+N+B,\qquad p=-T_r+T_a+N-B,\qquad
 \Theta=3T_r+T_a-N+B .
$$
For example the two electric Hamiltonian terms scale as radial length divided by angular radius cubed and the reciprocal of the product of the lengths. The magnetic terms scale as angular radius over radial length and its reciprocal. Thus $p+\Theta=2(T_r+T_a)$. A further change of kinetic coefficient contributes $-\ell\,\delta\log(K\Lambda)$ to the energy variation, with any metric dependence of $K$ counted only once.

These are the [Ward pressures](redistribution_geometry.md) multiplied by $R_p$. At fixed parent radius the contribution to the required cycle balance is the time integral of
$$
 V=\int_0^b(p-y\tan y\,\Theta)\,dy .
$$
With changing radius restore proper pressures and the clock in that equation. The [normalized label adjoint](material_reaction.md) adds a radial pressure with zero depth integral. Its local value matters even when the integrated pressure is known.

## Launch the first electric harmonic

Take the saved charge $4d\,t$ with $t=-w_3$. Use $2t$ as unit harmonic, so the modal charge is $\sigma=2d>0$. Distribute it by $P=Cc^2\Lambda^2$, $C=15/(2\pi)$, and take the minimum electric energy at this charge, with no free radiation. The conformal scalar potential coefficient $\phi$ solves
$$
 -(K\Lambda c^3\phi')'+3K\Lambda c\phi=\sigma P,\qquad
 \phi'(0)=0,\qquad T_r=K\Lambda c^3(\phi')^2/2,\quad T_a=3K\Lambda c\phi^2/2.
$$
Primes differentiate in depth. The factor three is the first scalar Laplacian eigenvalue. The positive quadratic form selects the finite-energy solution. The source is bounded in its dual by Cauchy with the angular term. Testing with the negative part gives nonnegativity, and the positive interior source gives strict positivity.

At pole distance $\rho=b-y$ the homogeneous exponents satisfy $\alpha(\alpha+5)=3$. The negative root has infinite energy. The particular solution begins with a **negative** multiple of $\rho^4$ since $3-4(4+5)<0$. Positivity therefore requires a positive coefficient of $\rho^\alpha$, $\alpha=(\sqrt{37}-5)/2$. The coefficients after removal of the leading powers have regular Taylor expansions and no relative linear term. Thus
$$
 \phi\sim D\rho^\alpha,\qquad E\sim A\rho^{2\alpha+4},\qquad
 A=\tfrac12 K[8/(3\pi)]D^2(\alpha^2+3)>0 .
$$
The weighted energy is finite. An unweighted orthonormal electric field behaves as $\rho^{\alpha-1}$ and is unbounded. Requiring smooth bounded field strength already excludes this launch under these assumptions.

### What the material sees

At the minimizing displacement the charge derivative is $\sigma\phi$ against $\delta P$. This follows by varying the constrained energy, or its dual $\sigma\int P\phi-\int E$ at the stationary potential. The weight derivative is $-E\,\delta\log\Lambda$. In the tied-label variation $\tau=F'$, $\delta P=[(P/\tau)\delta F]'$. The full energy variation through $F$ is $-\int q\,\delta F$ with
$$
 q=\sigma(P/\tau)\phi'-2FE/\Lambda,\qquad
 M=\int Fq,\qquad p_{\rm lab}=\tau\left(\int_y^b q\,dz-M\right).
$$
The sign of the second term is fixed by varying electric displacement. Holding electric field strength fixed instead gives the wrong sign.

The Gauss equation gives $p'+\Theta\tan y=\sigma P\phi'+E(\log\Lambda)'=\tau q$. Also $\phi'<0$ inside. Indeed on any positive interval of $K\Lambda c^3\phi'$ its derivative has the sign of $\phi-\sigma Cc\Lambda/(3K)$, strictly increasing there. Such a flux cannot start and end at zero. An interior zero of a nonpositive flux would have positive second derivative by the same comparison. The flux vanishes at both endpoints. Consequently
$$
 0<V=-\int y\tau q\,dy<-M,\qquad V<\int E\,dy .
$$
The first upper bound uses $F/\tau>y$. The second uses the positive angular thrust and $p\le E$. The electric dipole reduces a positive normalization moment from another sector, but it cannot be credited as a second copy of the intrinsic photon.

Grant cancellation of the **total** normalization moment with other sectors. Put $m=2\alpha+4$. Since $\tau/\Lambda\sim3/(2\rho)$, the leading term of $\tau q$ is $-3A\rho^{m-1}$. The charge-reading contribution has order $7+\alpha$ and is higher. Against the angular pressure requirement $p_{\rm req}=\int_y^b\Theta\tan z\,dz$ at zero momentum rate, the terms at this order are
$$
 p-p_{\rm req}\sim\frac{3A}{m}\rho^m,\qquad
 \tau\int_y^b q\,dz\sim-\frac{3A}{m-2}\rho^m .
$$
The combined coefficient is negative. The corresponding [material gradient](redistribution_tip.md) from $-4\tan y$ times the label pressure tail starts with $12A\rho^{m-1}/(m-2)$, of order **4.0827 to 4.0828**. The smooth join terms in that test cannot absorb this fractional order. The old smooth sixth-order mismatch cannot be cancelled just by matching the total moment. On the separate [independent-input branch](redistribution_normal.md) the weight is fixed under bare-state variations and $\sigma\phi$ is bounded. It cannot provide the required inverse-square derivative.

## How the launch energy fixes a transverse test

Write $e=K\int E/\sigma^2$, $\zeta=\int P/c$. The enclosures below yield
$$
 0.2989436<e<0.2989441,\qquad 0.735<V/\int E<0.762 .
$$
The saved intrinsic launch energy is $2\lambda d^2/3$ in its own conformal units, $\lambda=1/(32\pi^2)$. In parent units it is multiplied by $\zeta$ since $R_{\rm angular}=R_p/\zeta$. Equality of the two energies requires
$$
 \lambda K=6e/\zeta\ \in(1.690138,1.690142).
$$
This is an inverse normalization requirement. The old photon must be removed from any comparison using the new energy.

Keep the round geometry and coefficients fixed for the following test. Normalize the [transverse harmonic](redistribution_current.md) with curl eigenvalue $-3$. Its cap potential $a(y,\eta)$ is read as $A(\tau_*)=\int\beta a$, $\beta=P/(c\zeta)$, $\tau_*=\zeta\eta$. Test the same total modal current $j$ in the intrinsic and cap equations, with only its projected adjoint as cap source. Dots below denote parent conformal derivatives and subscripts $*$ intrinsic conformal derivatives. Then
$$
 A_{**}+9A=\lambda j,\qquad
 \partial_\eta(K\Lambda c\dot a)-(K\Lambda c a')'+9K\Lambda a/c=\zeta\beta j .
$$
Let $T=\frac K2\int\Lambda c\dot a^2$, $D_m=\frac K2\int\Lambda(ca'^2+9a^2/c)$, $T_*=A_*^2/(2\lambda)$ and $B_*=9A^2/(2\lambda)$. For $g=\Lambda^2cs(0.44+0.68s^2)$ integration by parts and Cauchy give
$$
 A^2\le\frac{2D_m}{9K}\,Q,\qquad
 Q=\int\left[\frac{c(\beta-g')^2}{\Lambda}+\frac{9g^2}{\Lambda c}\right]<1.572 .
$$
This uses $A=\int[(\beta-g')a-ga']$ and vanishing endpoint terms. The test function gives a bound for every finite-energy mode, with the identity extended from smooth functions by the form norm. Hence $D_m\ge\lambda K\,\zeta B_*/(\zeta Q)$, strictly above **$1.013\,\zeta B_*$** when $A\ne0$ at the matched normalization.

With zero initial transverse energy and no boundary power, both energy derivatives in parent units equal $\zeta j\dot A$. Therefore $T+D_m=\zeta(T_*+B_*)$ at every time. At a return with $A=A_*=0$ the cap transverse energy must also vanish. But
$$
 \frac{d}{d\eta}\left(\int K\Lambda c a\dot a-\frac{AA_*}{\lambda}\right)
 =2[T-D_m-\zeta(T_*-B_*)].
$$
The sources cancel by projection. Integrating would require $\int D_m\,d\eta=\int\zeta B_*\,d\eta$, contradicting the bound for any nonzero returning transverse waveform. This includes the saved nonzero transverse examples at fixed geometry. It does not test purely longitudinal reversal.

For varying $K,\Lambda,\beta$ in a round conformal chart the transverse energy derivative instead contains
$$
 \zeta j\left(\dot A-\int\dot\beta\,a\right)
 -\int \ell\,\partial_\eta\log(K\Lambda)
$$
plus any additional source or boundary power. Here $\ell$ is the transverse electric minus magnetic energy per depth. A changed clock also changes the derivative of $\zeta(T_*+B_*)$. These work terms, additional carriers and possible hidden modes must be tracked when testing a moving solution.

## Bounding the full Gauss solution

For unit $K,\sigma$ let $a(f,f)=\int\Lambda(c^3 f'^2+3cf^2)$. Use the [calculation's](../src/bhsm/systems/closure_pressure.py) trial polynomial $f$ in $c$ of degrees one through seven. Its coefficients are rounded approximate solutions of the seven variational equations in that basis. The estimates apply to any such trial. With $r=P+(\Lambda c^3 f')'-3\Lambda c f$ and $L=\int Pf-a(f,f)/2$,
$$
 0\le e-L=\tfrac12 a(\phi-f,\phi-f)\le\tfrac\pi8\int(r/c^2)^2 .
$$
Here $\Lambda\ge4c^3/(3\pi)$ by integrating $\sin^2\rho$ from zero. To bound the thrust, test the error equation with $w(\phi-f)$, $w=\min(\sec y,M)$, then take $M$ to infinity. The derivative of $w$ costs at most $1/(2\sqrt3)$ of the weighted form by $c|w'|\le w$. Cauchy on the source then gives
$$
 \|\phi-f\|_w^2=\int\Lambda[c^2(\phi'-f')^2+3(\phi-f)^2]
 \le\frac{\pi}{4(0.71)^2}\int c(r/c^3)^2 .
$$
The two absolute thrust weights in this norm are bounded by $c+3ys$ and $c+ys$, each below 4.72. With $J=\int\Lambda[(c+3ys)c^2 f'^2+3(c+ys)f^2]$, direct expansion bounds the error in $V(f)$ by $\sqrt{4.72J}\|\phi-f\|_w+2.36\|\phi-f\|_w^2$. Ball integration uses $\Lambda/c=2(1+F)[1/\operatorname{sinc}(b-y)-s]/\pi$ to remove the endpoint division. The [tests](../tests/test_systems_closure_pressure.py) instead solve the dipole boundary problem in log pole distance and check the transverse energy in a separate trigonometric basis.
