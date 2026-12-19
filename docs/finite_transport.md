# Transport estimate preserved for review

[Checkpoint](BHSM_FINITE_SURFACE.md) · [Arithmetic](../src/bhsm/systems/finite_transport.py)

Use conformal time on a prescribed round three-sphere, rescale the spinors by $\sqrt V$, and use the [signed source convention](flow_winding.md). Coulomb inversion on mean-zero scalars has norm at most $1/3$. The transverse wave sine propagator has norm at most $1/2$. The source coefficient for both is $\lambda=q^2/(2\pi^2 Z)<1/300$. Initial transverse data vanish. Keep every spatial mode so the local scalar and vector multiplications cancel in the density equation. The earlier projected generator lacks this cancellation.

In an invariant spin frame take the infimum over decompositions into bands of degree at most $n$ of the sum of their normalized $L^2$ norms times
$w_n=(21/20)^n c_n$, $c_n^2=\sum_{j=0}^n(j+1)^2$. The addition formula bounds point values by this norm. The invariant derivatives preserve bands and the free Dirac evolution is unitary there, also for uniform time-dependent mass. The Hodge projections preserve the bands in the invariant frame. Products add degrees. Put the smaller band in the supremum norm. For $m\le n$, $c_{m+n}/c_n\le\sqrt8$, giving product factor 3. Real mixed Dirac currents obey the same estimate by testing against a unit spatial vector. Multiplication by a free leg has factor $5/2$ using its pointwise bound $\sqrt2$, $c_{n+1}/c_n\le\sqrt{14/5}$ for $n\ge1$, and its unit mean square for $n=0$.

Both free comparisons have zero signed transverse current. Let $D$ bound the first harmonic charge amplitude, $m_*$ the conformal mass mismatch, $e$ the maximum band error across legs, and $L$ its trial ceiling. The signed source error is bounded by $(10+6L)e$. The first harmonic times a free leg has mean square at most $D^2/4$ by parity and degree at most two. Duhamel comparison therefore gives
$$
 e(t)\le\int_0^t[a+b e(s)+c\int_0^s e(v)\,dv]ds,\quad
 a=5m_*/2+2.1D/900,\quad c=(2.5+3L)(10+6L)/600,\quad
 b=m_*+2.5D/900+2c/3 .
$$
The majorant is $a e^{bt/2}\sinh(\nu t)/\nu$ with $\nu^2=c+b^2/4$. The product bounds give a local contraction on short intervals. A strict bound below $L$ continues the solution to the stated time. The replay checks the series tail with rational numbers.

For the [original launch](flow_winding.md), $m_*\le1/1000$, $D=1$, $t\le3$ give $e<0.017$. The free squared gaps lose at most $3/200$ on each saved window. Divide by $3/2$ to bound the minimum column norm and subtract the error. All margins remain positive. The winding sequence is $-1,0,+1,-1$.

Separately multiply the two negative-spatial-sign coefficients of the [screened reference](finite_state.md) by $e^{i\delta}$ at launch, $0<\delta\le10^{-4}$. The free comparison keeps that phase. Its transverse current difference vanishes and its signed density amplitude is $2\sin(\delta/2)\sqrt{(1-d^2)(1-z^2)}$ between $0.99\delta$ and $\delta$. Use $m_*=0,D=\delta,L=0.08\delta$. The upper endpoint controls all smaller offsets after division by $\delta$. Through 12 conformal periods the error stays below $L<\mu_0/25$. The occupied degree remains $-1$. The signed density error is below $6L$, leaving a nonzero Gauss field. This finite interval does not establish indefinite stability or physical localization.
