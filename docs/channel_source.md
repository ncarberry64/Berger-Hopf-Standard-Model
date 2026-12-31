# The scalar source while the moving surface readjusts

[Charged channels](BHSM_CHARGED_CHANNELS.md) · [Static return](channel_reaction.md) · [Computation](../src/bhsm/systems/channel_source.py) · [Tests](../tests/test_systems_charged_channels.py)

The saved pressure calculation gives three local slopes. A scalar field driven by the particle changes the mass parameter itself. Testing arbitrary strengths therefore needs the source at **every** intermediate value. We can bound it without dividing two small numbers at the electron end.

## Keep the old branch

Use the [positive stationary ray](parent_stationary_energy.md) at spatial winding five, angular degree 7 and radial order 10. Let $F(x)$ be the optical energy above the matched empty parent, including the fields, material motion, compensation and stress. The internal mass times the common optical radius is $x$. In the [two-row notation](encapsulation_rows.md),

$$
 H=D_0+xM+W,\quad Hc=\omega c,\quad M^2=I,\quad \{D_0,M\}=0,\quad
 c=(u,d)^T,\quad F'=2c^TMc .
$$

Here $W$ is the returned interaction matrix. It preserves each row. Use the real normalized representative. The derivative formula includes all induced changes by stationarity. The free positive level is $\sqrt{6.5^2+x^2}$. The [earlier estimates](exchange_steady.md#bounds-for-the-stationary-map) and [branch bounds](../artifacts/systems/parent_energy.json) give, on $0\le x\le1.501$,

$$
 \|W\|\le .12,\quad 6.38\le\omega<6.8,\quad
 \operatorname{gap}\ge .977-2(.12)=.737 .
$$

These are finite matrix estimates subject to the earlier numerical assumptions. We reuse their Lipschitz constants. The derivative of the normalized transverse field has norm bounded by $.144\|c'\|/(1-.018)$ from its own fixed point equation. The projector distance has derivative norm $\|c'\|$ on the normalized tangent. Thus

$$
 \|W'\|\le L\|c'\|,\qquad L=.525+.072(.144)/(1-.018).
$$

## A uniform curvature sign

Let $Q=I-cc^T$ and let $B$ be the inverse of $\omega-H$ on $Q$, extended by zero. Anticommutation of the free blocks gives

$$
 2\omega Mc=(\omega-H)Mc+2xc+\{M,W\}c .
$$

Consequently $|c^TMc|\le(x+.12)/\omega$ and
$BM c=(QM c+B\{M,W\}c)/(2\omega)$. The large gap to the opposite sign of the selected ray thus controls most of the forcing. Direct application of the smallest gap to the full mass perturbation would lose this information.

Set $A=(1+.24/.737)/(2\cdot6.38)$. Since $c'=B(M+W')c$, one obtains

$$
 \|BMc\|\le A<.104,\qquad
 \|c'\|\le A/(1-L/.737)<.381,\qquad \|W'\|<.204 .
$$

Writing $q=(1.501+.12)/6.38$ and using the unrounded bounds in the computation gives

$$
 F''=4(Mc)^Tc'\ge
 4\left[\frac{1-q^2}{2\cdot6.8}
 -\frac{.24}{.737\cdot 2\cdot6.38}-A\frac{LA}{1-L/.737}\right]>.088.
$$

At zero mass the selected column lies entirely in the upper row, so $F'(0)=0$. The force is positive for every positive mass in this branch. This is convexity of the stationary value with respect to a parameter. It does not assert stability against independent changes of occupation.

## Enclose the source even at zero

Put $T=\omega I-H_{22}$ on the lower row. Its closest free positive level starts at 7.5. Both the branch and that block can shift by .12 and the free branch stays below 6.672. Hence $\|T^{-1}\|\le1/.587$. The lower equation gives $d=xT^{-1}u$. The quotient extends smoothly to zero,

$$
 k(x)=F'(x)/x=4u^TT^{-1}u .
$$

Let $V=(H_{11}+H_{22})/2$ with $\|V\|\le.12$. The upper equation implies $Tu=2(\omega-V)u-xd$. Applying $T^{-1}$ gives
$$
 \|T^{-1}u\|\le C=\frac{1+.24/.587}{2\cdot6.38-1.501^2/.587}.
$$

The eigenvalue derivative satisfies $|\omega'|\le q+\|W'\|$. Thus $|k'|\le4(2\|c'\|C+(q+2\|W'\|)C^2)<.55$. The [numerical record](../artifacts/systems/charged_channels.json) uses midpoint cells and adds .55 times each half-width plus a numerical allowance of $10^{-8}$.

| Range | New midpoint solves | Smallest and largest midpoint values | Bounds used |
|---|---:|---:|---:|
| 0 to 0.1 | 256 | 0.30799513 to 0.30803155 | 0.3078 to 0.30815 |
| 0.1 to 1.501 | 1024 | 0.30011518 to 0.30799448 | 0.2996 to 0.3085 |

The simultaneous column and field update stops below $10^{-12}$ in the saved scales. The previous contraction ceiling .81 gives a fixed point error below $5.3\times10^{-12}$ in exact arithmetic. Each midpoint checks the branch radius and the undivided source. The numerical allowance covers the stopping tolerance with margin. The underlying eigensolves and inherited matrix estimates do not use directed rounding. These are conditional bounds for the retained model. No experimental ratio or selected return strength enters the grid.
