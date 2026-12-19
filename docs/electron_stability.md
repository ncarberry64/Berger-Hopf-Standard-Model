# Does the saved electron recover after a small disturbance?

[Previous equilibrium](electron_equilibrium.md) · [Field evolution](distributed_fields.md) · [Calculation](../src/bhsm/systems/electron_stability.py) · [Independent checks](../tests/test_systems_electron_stability.py)

**The retained internal perturbations oscillate and stay bounded to linear order.** One oscillator carries negative quadratic energy. It is separated in frequency from the positive oscillators, even when the two gauge fields have unrestricted radial dependence in the weighted energy domain. Allowing those fields to propagate reverses the sign of the small frequency change found by adjusting them instantaneously.

The shape, size, metric and material profile remain fixed. This is a test of one occupation with its compensating deficit, the shared neutral scalar and the two reflected radial gauge fields. It does not test collapse of the bubble, variation of its boundary or nonlinear stability. The [pressure and smoothness failures](electron_equilibrium.md) persist. Oscillation gives no decay back to the original state.

## Remove the common rotation

Use the [constrained matter equations](../src/bhsm/systems/coupled.py) with scalar radius $a$, polar angle $\theta$, radial momentum $P_a$, and a unit Bloch vector $(X\cos(\theta+\phi), X\sin(\theta+\phi),z)$ with $X=\sqrt{1-z^2}$. The neutral constraint fixes the scalar angular momentum to $-z$. The angular canonical one-form is then $-z\,d\theta+z\,d(\theta+\phi)=z\,d\phi$. Thus $\dot z=-H_\phi$ and $\dot\phi=H_z$. This quotient removes the common rotation while retaining a relative phase.

Use $r$ for the intrinsic radius, $R=\zeta r$ for the parent radius, $W=2\pi^2r^3v_0^2$, $k=v_0^2/8$, and $m$ for the supplied electron mass parameter. On the fixed caps the matter Hamiltonian is

$$
 H_m=2maX\cos\phi + z[3+(w+3b)/2]/r
 +\frac{P_a^2+z^2/a^2}{2W}
 +\frac{Wk}{4}(a^2-1)^2+\frac{Wa^2}{8r^2}(w-b)^2.
$$

Here $(w,b)$ are the averages of the two radial fields against the saved $\beta$. At the relative equilibrium $\phi=P_a=0$. Both $H_{\phi\phi}$ and $H_{zz}$ are negative. A negative phase curvature by itself therefore gives the wrong intuition about the dynamics.

Use depth $x\in[0,\pi/2]$, $c=\cos x$, $F=(2x+\sin2x)/\pi$, $\Lambda=1-F^2$, $p=\Lambda c$ and $\beta=15\Lambda p/(2\pi\zeta)$. Direct integration of the normalization gives $\zeta=512(43264-3675\pi^2)/(11025\pi^5)$, between 1.061 and 1.062. The positive form of the free radial operator $T$ in $L^2(p\,dx)$ is

$$
 \langle u,Tu\rangle_p=\int p[(u')^2+4u^2/c^2]\,dx .
$$

Use the even natural condition at the median and the weighted finite-energy completion at the pole. The two field energies in proper time are $C_i(\langle u_i,Tu_i\rangle_p+R^2\|\dot u_i\|_p^2)/2$ with $C_i=8\pi^2,40\pi^2/3$. This uses both reflected caps together, as in the [earlier radial dynamics](../src/bhsm/systems/distributed_fields.py). Let $f=\beta/p$ so that $\langle f,u\rangle_p$ is the observed projection.

## A single negative-energy oscillator

Measure time in $t/R$. Write $A=2maX$, $u=\delta z/\sqrt A$ and $y_0=\sqrt W\,\delta a$. Multiply each gauge perturbation by $R\sqrt{C_i}$. Resolve their two-dimensional axis along $(C_1^{-1/2},-C_2^{-1/2})$ and its orthogonal complement. Denote those fields by $y_1,y_2$, with orientation chosen for $d_2>0$. For $y=(y_0,y_1,y_2)$, the linear equations are

$$
 \ddot u+\mu u-\langle g,y\rangle=0,\qquad
 \ddot y+B y+g u=0 ,
$$

where $ff^*$ denotes the rank-one form given by the squared projection against $f$,

$$
 B=\begin{pmatrix}P&t_1 f^*&0\\t_1 f&T+\ell ff^*&0\\0&0&T\end{pmatrix},
 \qquad g=v(d_0,d_1 f,d_2 f).
$$

Differentiating the Hamiltonian gives, with $\delta=w-b$,

$$
\begin{aligned}
 \mu&=R^2 A[2ma/X^3-1/(Wa^2)],&
 P&=R^2[k(3a^2-1)+3z^2/(W^2a^4)+\delta^2/(4r^2)],\\
 t_1&=R\sqrt W a\delta/(2\sqrt5\pi r^2),&
 \ell&=Wa^2/(20\pi^2r^2),\\
 v&=R\sqrt A,&
 d_0&=R[-2mz/X-2z/(Wa^3)]/\sqrt W,\\
 d_1&=-1/(4\sqrt5\pi r),&
 d_2^2&=3/(16\pi^2r^2).
\end{aligned}
$$

The [existing positive branch](electron_equilibrium.md#let-the-state-and-background-respond-together) has $|a-1|\le10^{-10}$, $0<X\le0.001$, $0.99<r<1$, $m<0.00046$, $W>800000$, $k>5500$, $-0.008<b<w<0$ and $\delta<zr/(Wa^2)$. Use the equilibrium equation $2ma/X=2p_*/z+1/(Wa^2)$ with $p_*=[1.5+(w+3b)/4]/r$ to avoid division by a small unknown $X$. These give

$$
 9.9<\mu<10.2,\quad P>10000,\quad |t_1|<0.001,\quad
 \ell>4000,\quad v^2<1.1\,10^{-6},\quad |d_0|<0.004 .
$$

Since $\|f\|_p^2\le15/(2\pi\zeta)<2.4$ and $d_1^2+d_2^2<0.021$, we have $\|g\|^2<10^{-7}$. The frequency separation below matters even with such small mixing.

## Bound the full radial spectrum

First $(8/(3\pi))c^4\le p\le c^4$. To verify it, differentiate $\Lambda-dc^3$. Its derivative is $c^2(3d\sin x-8F/\pi)$. The ratio $F/\sin x$ decreases from $4/\pi$ to one by the decreasing integrand in $F=(4/\pi)\int_0^{\sin x}\sqrt{1-t^2}\,dt$. For $d=8/(3\pi)$ the difference decreases to zero. For $d=1$ it decreases then increases with both endpoint values zero.

For the weight $c^4$, the first nonconstant even derivative eigenvalue is 12. Indeed, in $s=\sin x$ the operator is $-(1-s^2)\partial_s^2+5s\partial_s$. It preserves even polynomials and has leading coefficient $n(n+4)$ on degree $n$. Orthogonalizing in order of degree therefore gives even eigenfunctions. These polynomials are complete on $[0,1]$ in the transformed measure $(1-s^2)^{3/2}ds$, since polynomials in $s^2$ approximate continuous functions there. Integration by parts against the resulting basis and Bessel's inequality on the derivatives give the stated Poincaré bound. The growing eigenvalues also control the high-mode tail, giving a compact form embedding that carries over by the weight bounds.

A constant trial function gives $\lambda_1(T)\le 4\int c^2/[(8/(3\pi))\int c^4]=2\pi<6.3$. It belongs to the form completion since cutting it off over the last $\epsilon$ costs $O(\epsilon^3)$ in the form. On the codimension-one space of zero $c^4$ mean the derivative bound yields $\lambda_2(T)\ge 4+32/\pi>14$ by min-max.

For the other field, write $u=\bar u+u_0$ with $u_0$ of zero $c^4$ mean. Let $M=\int c^4=3\pi/16$ and $b_u=\int\beta u$. Since $\beta/c^4\le15/(2\pi\zeta)$, the squared difference between the two normalized weights in the dual norm obeys $M\int\beta^2/c^4-1\le13/32$. Consequently $M|\bar u-b_u|^2\le(13/32)\int c^4 u_0^2$. Splitting the square with factors $9/8$ and $9$ gives

$$
 \|u\|_p^2\le (373/256)\int c^4u_0^2+9M b_u^2 .
$$

The scalar cross term costs at most $P y_0^2/2+2 t_1^2 b_{y_1}^2/P$. This leaves a penalty greater than 2000 on $b_{y_1}^2$. Since $(32/\pi)(256/373)>6.9$ and $2000>6.9(9M)$, the whole scalar and difference block lies above 10.9. This also proves the same lower bound for $T$ on $b_u=0$. Thus the complement $B$ has precisely one squared frequency below 6.3 and all others above 10.9.

## Bounded evolution despite a saddle

For a trial squared frequency $\lambda\in[9.8,10.3]$, the distance to the spectrum of $B$ is at least 0.6. There is exactly one root of

$$
 \mu-\lambda+\langle g,(B-\lambda)^{-1}g\rangle=0 .
$$

The last term has magnitude below $2\,10^{-7}$ and derivative $\|(B-\lambda)^{-1}g\|^2<10^{-6}$. The endpoint signs are opposite and the function decreases strictly.

Let $L$ be the displayed coupled acceleration matrix in $\ddot Y+LY=0$ for $Y=(u,y)$. It is symmetric for the indefinite form $[Y,Y]=-|u|^2+\|y\|^2$. The root gives eigenvector $(1,h)$ with $h=-(B-\lambda)^{-1}g$ and $\|h\|<0.001$. Its line has negative energy but positive squared frequency. Its invariant orthogonal complement has $|u|\le0.001\|y\|$. There $[Y,Y]$ is positive and $[Y,LY]=\langle y,By\rangle-\mu|u|^2+2u\langle g,y\rangle$ controls the full positive form norm since $B\ge4$. Thus $[\dot Y,\dot Y]+[Y,LY]$ is a positive conserved norm on that complement. The isolated oscillator separately conserves its sign-reversed energy. The projections are bounded on the energy space because $h$ belongs to the operator domain. This proves linear boundedness for finite weighted-energy data, after removing the common phase and fixing the neutral constraint and Bloch length.

## Instant adjustment predicts the opposite frequency shift

Set $G(\lambda)=\langle f,(T-\lambda)^{-1}f\rangle$ and $H=1/(1/G+\ell)$. Eliminate both gauge directions and then the scalar. The exact correction is

$$
 \lambda-\mu=v^2\left[G d_2^2+H d_1^2+
 \frac{(d_0-t_1H d_1)^2}{P-\lambda-t_1^2H}\right].
$$

Instantaneous gauge adjustment replaces $G(\lambda)$ by the positive static gain $G(0)<0.6$. All terms are positive, and the right side is below $2\,10^{-7}$ with derivative below $10^{-6}$ in the same window. With propagation, $1/G$ equals the minimum of $\langle u,(T-\lambda)u\rangle$ subject to $b_u=1$. The form is strictly positive on variations with $b_u=0$, and the constant trial gives a negative value. The constrained Euler equation then gives the inverse-gain formula. The weighted bound above gives $1/G\ge-(10.3-4)9M>-34$ by retaining the derivative term. Hence $G<-1/34$ and $0<H<1/3000$. With $d_2^2>0.018$ and $d_1^2<0.002$ the negative term dominates both positive terms.

Using the stored 16 powers of $\cos x$ per direction, the saved point and new radial resolvent quadrature gives the following numerical comparisons.

| Gauge response | Gain | Change in squared conformal frequency | Proper frequency |
|---|---:|---:|---:|
| Instantaneous | 0.37261540 | $+2.12983\times10^{-9}$ | 3.00817740024 |
| Propagating | −0.35299882 | $-2.01754\times10^{-9}$ | 3.00817739962 |

The bare squared conformal frequency is about 10.08827045. The numerical values describe this truncation at the saved precision. The bounds and signs above apply to the continuum on the stated branch. The [tests](../tests/test_systems_electron_stability.py) independently differentiate the original Cartesian dynamics and diagonalize the unsplit two-field pencil. Any new moving-boundary mode near the negative-energy frequency would require repeating the separation test. The calculation supplies no protection against that resonance.
