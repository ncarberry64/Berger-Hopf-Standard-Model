# Can the electromagnetic field supply the missing pole pressure?

**An electric phase can offset the leading material pressure at one instant. The field in the saved trajectory does about seven ten-billionths of that job at the endpoint.** A magnetic phase makes the imbalance larger. On the fixed round geometry, a source-free periodic field has the wrong average sign for sustained cancellation of a positive material moment. A driven field and a changing geometry have additional terms to test.

[Calculation](../src/bhsm/systems/electromagnetic_pressure.py) · [Independent tests](../tests/test_systems_electromagnetic_pressure.py) · [Material variation](material_reaction.md) · [Saved distribution](../artifacts/systems/distribution.json)

## Direct stress and the response of the material

Use the identity profile on the reflected caps. Depth is $0\le x\le b=\pi/2$, pole distance is $\rho=b-x$, and

$$
F=(2x+\sin 2x)/\pi,\qquad \tau=F',\qquad
\sigma=-F/2,\qquad \Lambda=1-F^2 .
$$

Keep the [cap energy convention](retarded_caps.md). All quantities per depth include both sides. For one neutral direction set $C_0=4\pi^2 z K_{F5}$, $p=\Lambda\cos x$, $V=4/\cos^2 x$ and $v=u_\eta$ in conformal time. The frozen round energies are

$$
(T,N,B)=\frac{C_0p}{2}(v^2,u_x^2,Vu^2).
$$

Here $z$ is the generator trace. In the common electromagnetic direction the two connections agree, and their traces add. These positive weights let the same test apply to the two neutral components separately. No canonical photon normalization is assumed.

For the first smooth radial trial $u=q(\eta)\cos^2 x$ of the lowest angular coexact sector, the [direct normal pressure](normal_balance.md) is

$$
T+N-B=\frac{C_0}2\Lambda\cos^5 x\,\big[(q_\eta)^2-4q^2\big].
$$

Since $\Lambda=O(\rho^3)$, this is $O(\rho^8)$, too small near the pole to cancel a term of order $\rho^2$. A regular finite combination of the same trial powers has this suppression as well.

There is a second effect. At fixed canonical momentum the field variation in $\sigma$ gives $h=8\sigma(T-N-B)/\Lambda$. The [normalization adjoint](material_reaction.md) contributes $-\tau(\int_0^x h-\int_0^b(1-F)h)/2$ to pressure. Its pole coefficient combines with the material moment $M_m$ as

$$
M_g=\frac12\int_0^b F h\,dx
    =2\int_0^b \frac{F^2}{\Lambda}(N+B-T)\,dx,\qquad
\lim_{\rho\to0}\frac{P_x^{\rm increment}}{\rho^2}
=-\frac4\pi(M_m+M_g).
$$

A bounded incremental stress per physical volume requires $M_g=-M_m$ if these are the only contributions. Other parent fields can change the condition. Where $T=N+B$ the field supplies no such material reaction even with nonzero energy flux.

## What one standing phase can do

Write $E_e=\int T$ and $E_b=\int(N+B)$. In the first trial space there is an exact scalar comparison,

$$
M_g=m E_b-e E_e,\quad
e=\frac{2\int F^2\cos^5 x\,dx}{\int\Lambda\cos^5 x\,dx},
\qquad
m=\frac{2\int F^2\cos^3 x(1+\sin^2 x)\,dx}
        {\int\Lambda\cos^3 x(1+\sin^2 x)\,dx}.
$$

Both $F^2/\Lambda$ and the relative weight $(1+\sin^2 x)/\cos^2 x$ increase strictly with depth. Their positive covariance under the electric measure proves $m>e$. Numerically $e\simeq0.51507925$, $m\simeq0.95172495$. At the saved formation value $M_m\simeq1.52199036$, a pure electric state would require $E_e=M_m/e\simeq2.95486639$ in comparison units. With $E_b>0$ the required electric energy rises by $m E_b/e$ at the same matter load. An added field would change the initial energy and gravitational constraint. These values are a diagnostic at fixed load, without a change to the saved empty preparation.

For the free oscillator defined by this single trial function, $E_b=E\cos^2\theta$ and $E_e=E\sin^2\theta$. Its mean moment per energy is $(m-e)/2\simeq0.21832285>0$. A constant opposite moment cannot be maintained through a cycle. The trial shape need not be an exact eigenfunction of the radial differential equation.

## A time-dependent test using the full radial equation

The sign of the free cycle average extends beyond this trial space. Freeze the round metric, coefficient and profile and use the bulk equation

$$
\partial_\eta(p v)-(p u_x)_x+pVu=-d/C_0,
$$

where $d$ is the distributed matter derivative of energy per depth with respect to $u$. Write $w=F^2/\Lambda$, $H=pw'=8F\cos^3 x/(\pi\Lambda)$ and $I=\int wp\,u v\,dx$. Multiplying the equation by $w u$ and integrating gives

$$
 M_g=-C_0\partial_\eta I
      +\frac{C_0}{2}\int H' u^2\,dx-\int w u\,d\,dx.
$$

For this integration take regular fields with $u,v=O(\rho^\alpha)$, $u_x=O(\rho^{\alpha-1})$ for $\alpha>0$, with sufficient time regularity and integrable source pairing. One may integrate on a truncated cap and pass to the limit. At the median $w=H=0$. At the pole $wp=O(\rho)$ and $H\to3$, so both boundary terms vanish. This includes the regular lowest [frozen radial branch](../theory/ae3_c2_photon_symbol_audit.md) with exponent one. The multiplier argument uses the radial equation directly. A finite projected equation with omitted residuals would require the weighted residual term too.

The derivative $H'$ has the sign of
$\tau(1+F^2)-3F\tan x(1-F^2)$. Since $\sin y>\sin x$ for $x<y<b$, integration of $\cos^2 y$ gives $3\tan x(1-F)<\tau$. Also $F(1+F)<1+F^2$ in the interior. Thus $H'>0$. For a periodic nonzero field with $d=0$, the derivative integrates to zero and the mean $M_g$ is strictly positive. This includes standing waves and their periodic superpositions. For a driven periodic balance, the sum of the mean source overlaps $\int w u\,d\,dx$ would have to equal the mean $M_m$ plus the positive gradient-of-weight contributions. On a finite interval the change in $I$ matters too. Varying the geometry or material profile changes the identity.

## A bound for the driven reciprocal source

The [projected source](volume_source.md) supplies a stronger test when the geometry and profile stay fixed. Let $c=\cos x$, $P=(15/8)\tau\Lambda^2$, $\zeta=\int P/c$ and $\beta=P/(\zeta c)$. Both $P$ and $\beta$ are probability densities in $dx$. For direction $i$ take the spatial derivative $d_i(x,t)=\beta(x)D_i(t)$, field scale $C_i>0$ and projected field $\bar u_i=\langle u_i\rangle_\beta$. Write $\Pi=2P_t^m+P_l^m$ for the intrinsic matter stress trace. Time dependence of $\Pi,D_i$ is allowed.

The direct material pressure at fixed state is
$P_x^m=P\Pi-\beta[\Pi+\sum_i D_i(u_i-\bar u_i)]$.
Its carrier derivative $16\sigma P_x^m/\Lambda$ gives $M_m=-4\int wP_x^m$. Since $\langle w\rangle_P=1/4$,

$$
 M_m=A\Pi+4\sum_i D_i\,\operatorname{Cov}_\beta(w,u_i),
 \qquad A=4\langle w\rangle_\beta-1.
$$

The field virial removes one of the four copies of $\langle wu_i\rangle_\beta$. Define $J=\beta(3w-1-A)$, $B_*=\int J^2/H'$ and $\gamma=\sum_i D_i^2/C_i$. Average over a common period using the same regularity conditions as above. Completing the square gives

$$
\left\langle M_m+M_g\right\rangle_t
 = A\langle\Pi\rangle_t-\frac{B_*}2\langle\gamma\rangle_t
 +\sum_i\frac{C_i}2
 \left\langle\int H'
 \left(u_i+\frac{D_i J}{C_i H'}\right)^2 dx\right\rangle_t .
$$

This includes the field dependence of the matter variation. A positive lower bound excludes cancellation at all times, even when the fields are driven. Quadrature at 44 and 60 nodes gives $A\simeq0.1865778657$, $B_*\simeq0.5937732326$ and $B_* /(2A)\simeq1.591220991$. These are numerical witnesses.

### An analytic bound independent of quadrature

Integration of $\tau$ gives $\sin x\le F\le4\sin x/\pi$. For the lower inequality, $F-\sin x$ vanishes at both ends and its derivative changes from positive to negative once. Thus $\Lambda\le c^2$ and $1\le\zeta\le(15/8)\int_0^1(1-F^2)^{3/2}dF=45\pi/128$. Integrating the covariance expression for $A$ by parts, or using the material label derivative of $\sec x$, gives

$$
 A=\frac{15\pi}{32\zeta}\int_0^1 \Lambda^2 F\frac{\sin x}{c^4}\,dF,
 \qquad \frac{\pi^2}{112\zeta}\le A\le\frac{5\pi}{32\zeta}<1 .
$$

The lower estimate uses $\sin x\ge\pi F/4$, $c\le1$ and $\int_0^1 F^2(1-F^2)^2dF=8/105$. For the upper estimate use $\Lambda\le c^2$ and $\sin x\le F$.

The earlier inequality $3\tan x(1-F)<\tau$ implies $(1-F)/c^3$ decreases from one. It also gives

$$
 H'\ge\frac{32c^5}{\pi^2\Lambda(1+F)},\qquad
 \frac{\beta^2}{H'}\le\frac{225}{128\zeta^2}
                  \frac{\Lambda^5(1+F)}{c^3}.
$$

Now $\Lambda/c^3\le2$ and $\Lambda^2|3w-1-A|\le1+A$ because $3F^2\Lambda\le3/4$. Integrating gives $B_*\le225\pi(1+A)^2/(64\zeta^2)$. Since $(1+A)^2/A$ decreases for $0<A<1$, substitution of the lower bound for $A$ and $\zeta\ge1$ yields

$$
 \frac{B_*}{2A}
 \le\frac{225\cdot112}{128\pi}\left(1+\frac{\pi^2}{112}\right)^2
 <75 .
$$

The last check uses $3.14<\pi<22/7$. In particular, if $\langle\Pi\rangle_t\ge2.97$ and $\langle\gamma\rangle_t\le0.025$, the total mean moment exceeds $1.095 A$. These are conditions on **cycle averages**. Formation values alone cannot establish them.

A synthetic test takes $C_1=1$, $D_1=\cos\eta$, $\Pi=2$ and solves the radial equation for $u_1=a(x)\cos\eta$ at two pole cutoffs. It compares the separate field and matter averages with the completed square, retaining both edge terms. This checks a prescribed drive without selecting a physical matter trajectory.

## How much does the radial trial space matter?

At one instant the strongest electric cancellation per energy in $u_\eta=\sum_{j=1}^n v_j\cos^{2j}x$ is the largest generalized eigenvalue of $2(B-A)v=\gamma A v$. Here $A$ is the saved mass matrix with weight $\Lambda\cos x$, and $B$ uses only $\cos x$. The Rayleigh quotient is exactly $-M_g/E_e$ for pure electric data. Thus the minimum energy at fixed positive formation moment is $M_m/\gamma$.

| Radial trial powers | Maximum cancellation per energy | Minimum formation energy |
| ---: | ---: | ---: |
| 1 | 0.515079 | 2.954866 |
| 3 | 8.632682 | 0.176306 |
| 6 | 45.176449 | 0.033690 |
| 9 | 126.880283 | 0.011995 |

These finite-space extrema are numerical checks. There is no positive universal lower bound by this instantaneous energy argument alone. A smooth electric pulse supported at $\epsilon<\rho<2\epsilon$ sees $F^2/\Lambda$ growing as $\epsilon^{-3}$. It can have a large moment relative to energy. Such concentration imposes additional spatial scales and still has to pass the local equations, constraints and persistence test.

## What the saved field actually supplies

The calculation reads the nine-mode canonical state at the end of the saved reciprocal run. It reuses its shape, coefficient and [material variation](volume_source.md), with no time stepping. Removing $7E_e-5E_b$ from the projected pressure trace recovers the intrinsic matter trace. The saved first modal forces give the two projected current derivatives after division by the negative first overlap. The angular stress difference follows from the paired Dirac term and scalar gradient. These determine the direct radial matter pressure $p_x^m$ and its carrier derivative $16\sigma p_x^m/\Lambda$. Both reconstructed derivatives agree with the saved interior samples. Quadrature at 48 and 56 nodes gives the same displayed moments.

| Endpoint quantity | Comparison units |
| --- | ---: |
| Field energy | $2.77769185\times10^{-9}$ |
| Matter moment | $1.5218477464$ |
| Field moment | $-1.03358448\times10^{-9}$ |
| Fraction cancelled | $6.79164182\times10^{-10}$ |
| Remaining pressure divided by $\rho^2$ at the pole | $-1.93767673$ |

The nonzero coefficient still gives a pressure per volume growing as $1/\rho$ in this incremental calculation. A complete answer would need the other parent variations or a different consistent evolving state. No physical electromagnetic amplitude, bound state or full gravitational solution is selected here.
