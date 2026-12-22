# What must hold the distributed source in place?

A tangential pressure on a shrinking angular orbit pushes in the normal direction. **Spreading the saved particle and scalar pressure over a nonzero width leaves an unbalanced normal force at formation.** Reflection gives opposite force directions on the two sides, but each side still needs a local momentum balance. The compensating radial pressure can be calculated. It also does work as the parent expands.

[Calculation](../src/bhsm/systems/normal_balance.py) · [Independent variations](../tests/test_systems_normal_balance.py) · [Saved formation data](../artifacts/systems/coupled.json) · [Retarded cap geometry](retarded_caps.md)

## One clock and two directions of balance

Use the conditional five-dimensional metric with proper time $t$, radial length $R\,dx$, zero shift, and transverse and axial lengths $a,c$,

$$
a=R\cos x\,e^{-s f/3},\qquad c=R\cos x\,e^{2s f/3},
\qquad f=\cos^2 x,\qquad s=\log(C/A).
$$

Depth $x$ increases from the median toward either pole. All quantities below include the angular integral and both equal caps **per unit angular depth**. In particular the spatial volume measure is $\mu\,dx=4\pi^2 R a^2c\,dx$. Write $\epsilon$ for integrated energy density, $P_x,P_t,P_l$ for the integrated radial, single transverse and axial pressures, and $M=\mu T^t{}_x$ for the normal momentum density. Its energy flux is $M/R^2$. Dots differentiate in proper time, primes in depth, and $H_i=\partial_t\log i$.

For an angularly homogeneous sector the two Ward expressions are

$$
\begin{aligned}
\mathcal E &=\dot\epsilon+(M/R^2)' +H_R P_x+2H_a P_t+H_c P_l,\\
\mathcal N &=\dot M+P_x'-2(a'/a)P_t-(c'/c)P_l .
\end{aligned}
$$

These follow from $\mu\nabla_m T^m{}_n=\partial_m(\mu T^m{}_n)-\tfrac12\mu T^{ij}\partial_n g_{ij}$ after angular integration, with a minus sign for the time component. The depth metric has no depth derivative and the lapse is spatially constant. A varying lapse adds $(\log N)'\epsilon$ to the normal expression in lapse-adapted variables. The tests below use the common proper clock.

## Check the field exchange before assigning the source

For one neutral field write $v=u_\eta$, $g=u_x$, $dt=R\,d\eta$, $\lambda=K_{F5}W$, $Z\propto\lambda a^2/c$ and $L=4R^2c^2/a^4$. Take a **distributed** matter derivative $d(x)=\delta E_m/\delta u(x)$ with respect to $dx$. The conditional equation has the sign

$$
 \partial_\eta(Zv)-\partial_x(Zg)+ZLu=-R\,d.
$$

There is no second load at the median in this comparison. Use $T=Zv^2/(2R)$, $N=Zg^2/(2R)$, $B=ZLu^2/(2R)$ and $\ell=T-N-B$. At fixed coefficient $\lambda$, variation with respect to the local metric at fixed canonical momentum gives

$$
\epsilon=T+N+B,\quad M=-Zvg,\quad
P_x=T+N-B,\quad P_t=T-N+B,\quad P_l=-P_t.
$$

Substitution of the wave equation and $\dot g=v'/R$ yields

$$
\mathcal E_{\rm gauge}=-d\,\dot u-\ell\,\partial_t\log\lambda,
\qquad
\mathcal N_{\rm gauge}=d\,g+\ell\,\partial_x\log\lambda .
$$

Sum over the two neutral directions. The matter gains $d\,\dot u$ and feels $-d\,g$. The remaining two terms require the profile and fiber response. In the frozen [AE3 weight](../theory/ae3_c2_photon_symbol_audit.md) $W=1-4\sigma^2$ the spatial derivative acts even if the weight is constant in time. For $K_{F5}\propto R^\nu$, varying the common radius includes the additional generalized pressure $\nu\ell$ on top of $P_x+2P_t+P_l=2T$. This recovers the earlier radius projection $(\nu+2)T-\nu(N+B)$. Counting both this projected term and the same explicit coefficient work again would double the exchange. The identities hold on the open cap. Any variation of the weight through the material equations must also be included in the total stress.

## The launch obstruction

At the empty round launch $a=c=R\cos x$, $s=\dot s=0$, $\dot u=g=u=0$ in the bulk. Both gauge exchange terms vanish. The [intrinsic preparation](coupled.md) has equal angular pressures

$$
 p_D=\frac S R,\qquad K=\frac{S^2}{2Vv_0^2},\qquad
 P_t^m=P_l^m=p_D+K,\qquad V=2\pi^2R^3 .
$$

Here $p_D$ comes from the Dirac angular momentum and $K$ from the kinetic energy of the rotating neutral scalar. The potential and spatial scalar gradient vanish initially. The three Pauli polarizations sum to $S>0$. These are the saved integrated pressures before lifting.

First multiply each angular pressure by a common nonnegative normalized weight $q(x)$ on $0\le x\le\pi/2$. Assume zero normal momentum rate, no radial pressure, and no additional material or profile force. Then

$$
 \mathcal N_{\rm matter}=3(p_D+K)q(x)\tan x .
$$

This is strictly positive wherever $0<x<\pi/2$ and $q>0$. The result applies to smooth positive-width densities, including regular ones at the poles. A field with $M=0$ initially could still acquire $\dot M=-3(p_D+K)q\tan x$ and move. Alternatively, a static radial stress would need to satisfy $P_x'=-3(p_D+K)q\tan x$. With zero integrated pole traction it is unique, and

$$
\int_0^{\pi/2}P_x\,dx=3(p_D+K)\int_0^{\pi/2} x q(x)\tan x\,dx>0.
$$

This follows by reversing the integration order. A divergent moment would also fail the finite work test. The extra work rate is $-H_R\int P_x\,dx$. Redistribution of a normalized density at fixed total energy cannot supply this work by itself. For instance, $q=(3/2)\cos^3x$ gives $P_x=(p_D+K)q$. The pressure is then isotropic in four spatial directions and the expansion work counts four directions. At a later anisotropic state, a common lift of angular stress at fixed profile multiplies the shape response $P_l-P_t$ by $\int f q\,dx<1$ for positive width.

## Two explicit weight tests

Use the two-cap comparison weights

$$
 b=\frac{2}{\pi-2},\quad P=b(1-\sin x),\quad Q=\frac{P}{\cos x}.
$$

$P$ has unit integral. In the second test the local inverse angular length contributes the factor $1/\cos x$ to the Dirac pressure and the spatial current derivative. For example, the paired Dirac derivatives at formation become $Q(S,3S)/(2R)$. Keeping the isotropic scalar pressure at $KP$ is an explicit assumption. It tests how much a lift of the **saved** matter would need in addition. No independent parent scalar equation is inferred.

For $j=P$ or $Q$ let $I_j(x)=\int_x^{\pi/2}j(y)\tan y\,dy$. The two cases require $P_x=3(KI_P+p_D I_j)$, with

$$
 I_P=b\left[1-\sin x-\log\frac2{1+\sin x}\right],
\quad I_Q=b\left[\frac\pi2-x-\frac{\cos x}{1+\sin x}\right].
$$

Writing $G$ for Catalan's constant, the exact moments are

| Weight $j$ | $\int j$ | $\int f j$ | $\int I_j$ |
| --- | --- | --- | --- |
| $P$ | $1$ | $b(\pi/4-1/3)$ | $1-b(\pi\log2-2G)$ |
| $Q$ | $b\log 2$ | $b/2$ | $b(\pi^2/8-\log2)$ |

For the $I_P$ integral, $\log[2/(1+\sin x)]=-2\log\cos[(\pi/2-x)/2]$. Integration gives $\pi\log2-2G$ by the series for $\log(2\cos y)$ on $0\le y\le\pi/4$. The other entries use elementary antiderivatives. In particular $\int Q>1$ already changes the angular work before radial support is included. In the table $\int f j$ tests an angular shape variation with the supplied stresses. An additional probe of the connection can carry its own taper.

These two test functions are **integrated weights**. At pole distance $\rho=\pi/2-x$ they vanish as $\rho^2$ and $\rho$, while $\mu$ vanishes as $\rho^3$. They would yield unbounded local stress if used alone. Reflection also produces a cusp in their first derivatives at the median. Neither establishes a smooth five-dimensional field. The pointwise obstruction above is independent of these endpoint issues.

## Apply the saved numbers

From the initial row in the [coupled record](../artifacts/systems/coupled.json), $S=-J_Q/2$, $p_D\simeq2.71912924$, $K\simeq4.22796918\times10^{-6}$ and $H_R\simeq0.634607824$. The calculation subtracts $p_D$ from the stored transverse pressure. The independent test checks $K$ directly from the scalar momentum and saved Yukawa scale.

| Integrated quantity in comparison units | All angular pressures weighted by $P$ | Dirac weighted by $Q$, scalar by $P$ |
| --- | ---: | ---: |
| Angular trace | 8.15740040 | 9.90594590 |
| Required radial pressure | 3.21755530 | 7.72518333 |
| Additional work rate from radial pressure | −2.04188577 | −4.90246179 |
| Total work rate change from the intrinsic value | −2.04188577 | −6.01210245 |

These are required corrections under the stated restrictions. They leave open radial motion, the variation of the profile and fiber, independent stresses and the full parent gravitational equations. They do not change the [smooth transmission law](../theory/ae3_reciprocal_join_localization_enclosure.md) or select a particle profile.
