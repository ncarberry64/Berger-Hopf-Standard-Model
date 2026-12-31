# Electric displacement with a transverse return

[Two-level preparation](parent_excited.md) · [Calculation](../src/bhsm/systems/parent_slip.py) · [Independent checks](../tests/test_systems_parent_slip.py)

A small relative displacement of one deficit excites the common electric field. The angular current can also excite a transverse wave. The full spatial estimate below keeps both responses through **four periods** of the prescribed round motion. The pressure remains close to the free signed pressure of this preparation. This is a bound on a perturbation, with no independent solution for the parent dynamics.

## Assumptions carried from the preparation

Use two occupied legs and two subtracted legs on the same moving sphere, each of unit mean square in the rescaling by $\sqrt V$. The [free construction](parent_excited.md) uses spatial eigenvalues $-3/2,-5/2$ and the negative Killing frame. Change the phase of the entire $-5/2$ component on one deficit by $0<\delta\le10^{-4}$. The free comparison includes that phase from the start. The actual evolution solves the common Maxwell and Dirac equations, with Gauss imposed at launch and zero initial free transverse field and velocity.

Here are the spatial inputs to the bound. Each free leg is constant plus linear in the chosen frame with norm at most $\sqrt2$. The signed free density is a first harmonic of amplitude between $0.99\delta$ and $\delta$. The signed free current has degree at most one and pointwise magnitude at most $\delta$. Indeed in the slipped leg only the cross term changes. Its contraction with a real unit vector uses $X\otimes(\hat n\cdot\boldsymbol\sigma)$ of norm one. The two level weights give the factor $2/\sqrt{2}^2=1$, and $|e^{i\delta}-1|\le\delta$. Taking the supremum over $\hat n$ bounds the entire current vector. Projecting it transversely need only preserve the norm estimates, with no assumption that this projection vanishes.

## Compare all spatial modes

Use conformal time with period one and the [analytic norm and continuation argument](parent_transport.md#why-the-full-spatial-estimate-closes). Either Killing frame is invariant under one group action. Exchanging frames interchanges left and right invariant derivatives. This preserves the band argument when the norm is defined throughout in the chosen frame. On the unit sphere, $\lambda=q^2/(2\pi^2 Z)=1/(32\pi^2)<1/300$. The instantaneous Coulomb response costs at most $\lambda/3<1/900$. The retarded transverse vector potential costs at most $\lambda/2<1/600$ times the time integral of the current norm.

Let $y$ be the maximum of the four leg errors in the indicated norm divided by $\delta$, and write $I$ for integration from zero to the current conformal time. Use the following constants for the product with a leg, free signed source per angle, and source error per leg error.

| Norm | $p$ | $w$ | $N$ |
|---|---:|---:|---:|
| Analytic band | 2.51 | 2.5 | 20.1 |
| Root mean square | 1.5 | 1 | 12 |

For the band norm, take a trial ceiling $L=0.14\delta$ on each unscaled error. A free leg as multiplier costs $5/2$. An actual leg then costs at most $5/2+3L<p$. A free signed source costs at most $(21/20)\sqrt5\,\delta$ in this norm. Expanding each bilinear source around the free data gives the coefficient $4(5+3L)<N$ after summing four legs. The estimates apply separately to the scalar and the real vector sources.

In the ordinary root mean square norm the exact Hermitian Hamiltonian produces no growth of the error norm. The field forcing left over in the difference equation multiplies a free leg of supremum norm at most $\sqrt2<p$. The source difference now costs at most $4(2\sqrt2+L)<12$ times the maximum root mean square leg error. This second estimate uses the established pointwise ceiling from the band estimate.

With $y(0)=0$ both comparisons are bounded above by the positive solution
$$
 Y'=\frac p{900}(w+NY)+\frac p{600}I(w+NY).
$$
Here the second term includes the **free** transverse source. Omitting it gives an unjustifiably small error for this bound. Set $Z_*=1+NY/w$, $B=pNT/900$, $C=pNT^2/600$ at time $T$. Iteration of the twice-integrated kernel gives
$$
 Y(T)=\frac wN\sum_{j\ge1}\sum_{k=0}^j
 \binom jk\frac{B^{j-k}C^k}{(j+k)!}.
$$
The order-$j$ row is no larger than $(B+C)^j/j!$. After order 26 use a geometric ceiling on that tail. The rational upper sums at $T=4$ give $Y_{\rm band}<0.139787$ and $Y_2<0.028893$. This closes the band ceiling by continuity, and allows $y_2<0.029$ for the second comparison. The propagators preserve the integrated norms and the initial orthogonality because all legs see the same Hermitian Hamiltonian. These bounds impose no angular cutoff on the actual fields or spinors.

The error of any two-column block has operator norm below $\sqrt2\,0.14\delta$. A free minimum singular value above $\mu_0/20$ therefore remains above $2\times10^{-6}$ by the saved scale. This conclusion requires the free lower bound on the whole time interval. It gives no infinite-time stability for a nonzero displacement.

## Electric field and pressure

A unit first harmonic has root mean square $1/2$. Orthogonal projection onto that space costs at most one. The actual signed first harmonic thus has root mean square above
$$
 (0.99/2-12\cdot0.029)\delta=0.147\delta .
$$
The Gauss energy in this harmonic alone gives $RU_E\ge\lambda\|\rho_1\|_2^2/6>10^{-5}\delta^2$, where $\rho_1$ is in the dimensionless signed density convention. At launch the full electric cost is at most $\delta^2/7200$ in conformal units. The initial magnetic cost is zero. Rephasing distinct spatial eigenvalues preserves the integrated free energy and scalar expectation by orthogonality.

For the subsequent comparison count the field energy once in $E$. At fixed physical mass the integrated scalar expectation $\Sigma$ obeys $(RE)'=\mu'\Sigma$ and $R\Pi=RE-\mu\Sigma$, with $\Pi$ the pressure trace and $\mu=mR$. The change in $\Sigma$ from the free comparison is bounded by $8\cdot0.029\delta$ by unit normalization. The preparation uses a fractional excursion up to $1/128$. Even allowing $1/64$ for this work estimate, four complete $\sin^2(\pi t)$ excursions give total variation of $\mu$ at most $\mu_0/8$, and $\max\mu\le65\mu_0/64$. Consequently
$$
 \frac{|\Delta(R\Pi)|}{\mu_0}
 \le\frac{\delta^2}{7200\mu_0}
 +8\cdot0.029\delta\left(\frac18+\frac{65}{64}\right)
 <\frac1{37000}.
$$
This controls only the change in integrated pressure. Local radial traction and the response of the parent still require their own equations.
