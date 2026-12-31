# Where the link goes when the electric field returns

[Parent study](BHSM_PARENT_RESPONSE.md) · [Audit](../src/bhsm/systems/parent_transport.py) · [Checks](../tests/test_systems_parent_transport.py)

**The small electric displacement leaves almost half a unit of winding in a region carrying less than $1.1\times10^{-17}$ of the occupied probability.** This holds at each time in the twelve-period [transport control](finite_transport.md). It uses the [gauge-invariant winding representative](finite_link.md) in the stated local rest frame. The occupied probability is compared separately from the signed electric density of the two legs. The metric is prescribed. None of these estimates establishes that a real electron forms this way.

## Why the full spatial estimate closes

Use the [screened pair](finite_state.md) and the archived launch with their own initial conditions. On the unit sphere use the positive Killing frame. The free legs have constant and degree-one components because $U_+^\dagger U_-$ is linear in embedding coordinates. Take normalized spatial measure. A band of degree at most $n$ has evaluation norm $c_n$ by the scalar addition identity, with $c_n^2=(n+1)(n+2)(2n+3)/6$. For multiple components apply the scalar estimate and sum squares. The infimum norm in the earlier estimate is complete as a quotient of the weighted $\ell^1$ sum of finite-dimensional spaces by the closed kernel of their sum into continuous fields. Use real bands for real fields. The exponential weight controls every fixed spatial derivative. In particular the derivative of a degree-$n$ band in any unit direction is bounded by $n$ times its supremum by restriction to a great circle and the trigonometric Bernstein inequality. Since $(21/20)^n\ge n/20$, the derivative costs at most 20 times the analytic norm.

In the group frame, invariant derivatives are rotations of the embedding coordinates and the spin connection coefficients are constant. Thus Dirac evolution, gradient, divergence and curl preserve polynomial bands. The free spin evolution is unitary on each band for spatially constant real mass. Its extension is strongly continuous by density. The Hodge splitting preserves each band by scalar inversion on mean-zero functions. For divergence-free $v$ on the round sphere,
$$
 \|\operatorname{curl}v\|_2^2=\|\nabla v\|_2^2+2\|v\|_2^2,\qquad
 \|\nabla v+(\nabla v)^T\|_2^2=2\|\nabla v\|_2^2-4\|v\|_2^2 .
$$
Both follow by parts with Ricci tensor $2g$. The sine propagator divided by frequency has norm at most $1/2$, and its curl has norm at most one. These estimates pass to the quotient by acting on each summand. The Coulomb inverse costs at most $1/3$.

For a product use the smaller band's evaluation norm. The general product coefficient is at most $\sqrt8<3$ by the formula for $c_n$. Multiplication by a free leg costs at most $5/2$ since $c_{n+1}^2/c_n^2\le14/5$ for $n\ge1$ and the pointwise leg norm is at most $\sqrt2$. Use the unit mean square for $n=0$. Real Dirac currents obey the same bounds by taking the supremum against a real unit spatial direction at each point.

Eliminate the fields by the Coulomb inverse with the constant removed and the transverse retarded integral. These bounded operations and polynomial products are Lipschitz on every bounded ball of spinor histories. In the mild Dirac map the final time integral contributes a factor of interval length, giving a contraction on a sufficiently short interval. At a restart the earlier retarded integral is known and bounded for bounded histories on finite time intervals. Thus a uniform strict bound below the trial radius continues the solution. Spatial differentiability and the equations give local continuity. Unitary evolution keeps both integrated probabilities equal to one, so the removed constant vanishes and the longitudinal Maxwell equation follows from Gauss and continuity.

Both free comparisons have zero transverse signed current. For the offset, the two negative-sign coefficients of the deficit acquire the same phase and their diagonal currents do not change. Its dipole rotates by the opposite phase. The lower amplitude follows from $\sqrt{(1-d^2)(1-z^2)}$ and $2\sin(\delta/2)$. The Coulomb forcing times a free leg has the claimed factor $2.1$ because the square of a linear harmonic integrated against the dipolar free probability has no cubic contribution.

For an independent check let $I$ denote time integration. Iterate $e\le a t+(b I+c I^2)e$ with the [saved coefficients](../artifacts/systems/finite_surface.json) reconstructed from these norms. The positive majorant is
$$
 at\sum_{j\ge0}\sum_{i=0}^j\binom ji\frac{(bt)^{j-i}(ct^2)^i}{(j+i+1)!}.
$$
After order 39 bound each remaining row by $(bt+ct^2)^j/(j+1)!$ and sum with the first ratio as a geometric ceiling. This verifies both earlier budgets without the hyperbolic sine formula. For smaller slip $\delta$ divide by $\delta$ first and use monotonicity. The launch window margins and the offset column bound survive. The two preparations remain separate.

## A lower bound on the electric energy

The maximum ordinary $L^2$ leg error $e_2$ admits a smaller comparison. Evolve the error with the actual Hermitian potential on its left. The remaining forcing is the potential times the free leg. The signed source error costs at most $(4\sqrt2+2L)e_2<6.01 e_2$ by the band ceiling $L$. With $\lambda=q^2/(2\pi^2 Z)<1/300$, the free Coulomb forcing costs at most $\lambda\delta/6$ by the same parity argument. Take
$$
 a=\delta/1800,\qquad b=6.01/600,\qquad c=6.01/400
$$
using $\sqrt2<3/2$ in the feedback. The positive series gives $e_2<0.01\delta$ through period twelve. The signed degree-one density has root mean square above $(0.99/2-0.0601)\delta>0.43\delta$. Its contribution alone gives $R U_E>\lambda(0.43\delta)^2/6>0.00009\delta^2$. The initial cost is at most $\delta^2/7200$. The scalar expectation changes by at most $4e_2$ by unit normalization, since a free phase slip does not change the integrated scalar. With the [work identity](finite_balance.md), total mass variation $3\mu_0$ and maximum $9\mu_0/8$, this gives $|\Delta(R\Pi)|/\mu_0<1/60000$ for the same twelve periods. This is an integrated stress estimate.

## The opposite hemisphere lies in a dilute cap

At each time apply the same two spatially constant rest-column phases as in the screened calculation to the actual occupied spinor. These left and right diagonal translations of the relative map preserve its degree form and commute with the electric gauge generator. Write $u,w$ for the rephased upper and lower columns scaled by $\sqrt V$, before unit normalization. The region $D$ where $\Re(w^\dagger u)\le0$ is gauge invariant. Its bare degree integral in Coulomb gauge is $-1/2$ by pullback of the opposite group hemisphere under the degree $-1$ map. The degree identity extends to hemisphere indicators by approximation, since the equator has measure zero and the pullback Jacobian vanishes at critical points.

For the free comparison use subscript 0 and let $F$ be its occupied density times $V$. Direct expansion gives
$$
 2\Re(w_0^\dagger u_0)=\frac{F-z^2}{\sqrt{1-z^2}}.
$$
On $D$, perturbing the quadratic form gives $F-z^2\le 2L\sqrt F+L^2$. Since $|z|<0.92\mu_0$ and $L<0.018\mu_0$, $\sqrt F<0.94\mu_0$. The actual density times $V$ is below $\mu_0^2$. The dipole formula places $D$ within angle $1.4\mu_0$ of the free density minimum by $1-\cos r\ge r^2/2-r^4/24$. Its volume fraction is below $v=2(1.4\mu_0)^3/9$.

Finally the bare relative map derivative has operator norm below $K=92/\mu_0$. Each unnormalized column has directional derivative at most $1+20L$ and norm above $0.022\mu_0$. Normalization costs at most the reciprocal norm. The retarded potential has spatial norm at most $A=12(10+6L)L/600$ and curl norm at most $2A$ in the unit metric. In the [exact differential correction](finite_link.md) the trace form $k$ has norm at most $4K$ and $dk$ at most $8K^2$ by the commutator formula. Integrating the correction directly on $D$ bounds it by $v(2AK+2AK^2)<10^{-5}$. Thus $|\int_D{\cal W}|>0.49999$ while its occupied probability is below $v\mu_0^2<1.1\times10^{-17}$. The region follows the comparison phases. No assumption that it is a material cut or that every local winding density has one sign is needed.
