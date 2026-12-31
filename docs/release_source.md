# What current would de-encapsulation require?

[Overview](BHSM_RELEASE.md) · [Wave and conventions](release_packet.md) · [Transition at the previous checkpoint](capture_transition.md) · [Source calculation](../src/bhsm/systems/release_source.py) · [Symmetric comparison](../src/bhsm/systems/release_symmetric.py)

**Current interpretation.** Norman specifies that the [skin stays connected and settles](BHSM_CONNECTED_SKIN.md). Free edges are an excluded control. The seed’s attachment can change on the same surface.

## First subtract the existing field once

The old optical pair already includes the stationary field. In the [old stress tensor](../src/bhsm/systems/circulation_stress.py) the electric field is radial. Its first field moment is $-\int\sqrt y E_r B_2/\lambda$, and its second is $\int\sqrt{1-y} E_r B_1/\lambda$. Reconstructing those two integrals gives the work and angular impulses needed for either complete neutral return tested here.

| Optical inventory | Energy | First moment | Second moment |
|---|---:|---:|---:|
| Already in the stationary field | 0.002976188 | 0.001356149 | −0.001356149 |
| Required from the other degrees of freedom | 12.996496625 | 4.998643851 | −4.998643851 |
| Final electromagnetic field | 12.999472813 | 5 | −5 |

For Maxwell evolution the increase in field energy is $-\int j\cdot E\,dt\,dV$. The corresponding angular changes integrate the negative Lorentz force density $\rho E+j\times B$ against the two rotation vectors. These relations follow by contracting the field stress balance with time translation and each rotation, then integrating on the closed slice. The [previous uniform removal](capture_work.md) over a positive integer multiple of $\pi$ returns the stationary energy to the sources with zero residual field. It can run concurrently with any of the drives below. Its zero angular harmonic is orthogonal to the new $(5,-5)$ harmonic in all three integrated balances. The wave drive supplies the full final totals and removal credits back the first row. Recoil or a remaining pattern requires recomputing the target.

## What the old current can do

Keep the old optical columns and allow an arbitrary scalar envelope on the transition current $j_{vu}=v^\dagger T\boldsymbol\sigma u$. Work in the angular harmonic $m(\phi_1-\phi_2)$ with basis $(e_r,q,b)$ of the [packet calculation](release_packet.md). Define
$$
 \mathcal R w(y)=\operatorname{diag}(1,-1,1)w(1-y).
$$
The old transition current obeys $\mathcal Rj_{vu}=j_{vu}$. In the [stored row construction](../src/bhsm/systems/selection_modes.py) the vacancy rotates the reflected upper and lower two-vectors by $R$ and $-R$, where $R(u,v)=(-v,u)$. The product $R^T\operatorname{diag}(1,-1)$ is symmetric. Thus the radial sum and Hopf component are even under radial reflection, and the side difference is odd. The phase convention for the radial component leaves this parity unchanged.

On this harmonic the curl of $w$ is
$$
 (im w_b/s,\ -2s w'_b,\ 2w_b+2(sw_q)'-im w_r/s).
$$
It commutes with $\mathcal R$. The mode of radial degree $k$ has reflection sign $(-1)^k$ for either curl sign. The old zero angular harmonic has no projection here. With zero incoming field in this harmonic, **any time profile of the fixed transition current gives equal wave energies in both halves**. This exact selection rule also explains the missing odd degrees in the saved list. It holds independently of rounding of small coefficients. It does not forbid a symmetric return.

### An explicit symmetric return

Take the real current $2\Re[z(t) j_{vu}]$, with the angular phase included in $j_{vu}$. Use the saved current projection $p_{12}=-5.779672444\times10^{-6}$ at curl $+12$ and the same phase convention. The opposite curl at this frequency has odd degree and vanishes. For duration $T=n\pi$ prescribe $z=z_+e^{-12it}+z_-e^{12it}$. All other even frequencies integrate to zero. Any longitudinal current can be accompanied by the charge fixed by continuity from zero. Its time integral vanishes and the extra charge returns to zero. This is a prescribed electric source.

For a mode with energy $U_\pm$ and temporal sign $\pm$, the first angular momentum is $\pm m U_\pm/12$. This follows by inserting $B=\mp i E$ for curl $+12$ in the angular integrals. The two opposite temporal parts contribute additively. Therefore use
$$
 U_\pm=(M\pm12)/2,\qquad
 z_\pm=-\sqrt{2U_\pm/\lambda}/(T p_{12}).
$$
The two energies are 12.49973641 and 0.49973641. Direct field integration recovers the full energy and $(5,-5)$, with $\bar y=1/2$. Choosing the first integer $n$ that makes $|z_+|+|z_-|\le1/2$ gives $n=11744381$ at the stored projection precision. This very long example uses the bound for one normalized coherence. It does not evolve that occupation or fix its phase dynamically. This duration depends on the prescribed drive and printed input precision. It has no interpretation as a particle lifetime. A classical field with both signs of frequency is also distinct from a transition to a single quantum.

## Why a localized return asks for more

For any field supported entirely on one half, its reflected copy has disjoint support up to a set of zero volume. Hence $(1\pm\mathcal R)/2$ put exactly **half its energy** in each parity. The [one-sided packet](release_packet.md) requires 6.49973641 optical energy in the odd part. The old profile supplies zero there.

There is a second independent test. At frequency 12 collect the complex modal amplitudes for curl $+12$ and $-12$ as rows, and set
$$
 Z_{\sigma,\pm}=e_\sigma\pm i\,\operatorname{sgn}(\sigma)b_\sigma .
$$
They satisfy $\dot Z_{\sigma,\pm}=\mp12 i Z_{\sigma,\pm}-\lambda j_\sigma$. With zero initial amplitudes, any **one fixed complex spatial pattern** times a scalar waveform gives two proportional columns. This includes profiles which already break reflection. The localized target gives $|\det Z|=0.01026516$. The smaller squared singular value divided by $8\lambda$ is 0.03259486. Even the best rank-one approximation leaves at least that much squared field error in energy units at this frequency. This is a restriction on this particular packet. It calls for two independent source directions during launch or additional incoming data.

### Size and duration checks

* For an odd source, free evolution preserves the norm of the pair $(E,B)$. Duhamel's formula therefore requires $\int_0^T\|j_{\rm odd}\|_2dt\ge\sqrt{M/\lambda}$ for the one-sided target. Projecting onto transverse fields can only reduce the available norm. In the stored convention $\|j_{vu}\|_2^2=6.127164292\times10^{-11}$. A real radial transmission fraction $0\le\chi(y,t)\le1$ on $2\Re[z(t)j_{vu}]$ with $|z|\le1/2$ gives $\|j_{\rm odd}\|_2\le\|j_{vu}\|_2/\sqrt8$. The odd fraction is bounded by $1/2$ and angular averaging contributes $1/\sqrt2$. This forces at least $3.68$ million optical cycles of length $2\pi$ under this restricted modulation. Extra transverse transport or a different domain changes the bound.
* For arbitrary real currents, use the odd probe $w=e^{im(\phi_1-\phi_2)}(imQ/s,-2sQ',-12Q)$ with $Q=(2y-1)(4s^2)^{5/2}$. It has curl $-12$. With $x=4s^2$, the maximum squared norm of a real phase rotation is the larger of $100x^4(1-x)$ and $x^4(100-96x)$. Thus the global real supremum is $C=\sqrt{20}(5/6)^2$. Project $E\pm iB$ against the conjugate probe. Free motion only rotates that projection. Its final magnitude divided by $\lambda C$ bounds $\int\!\int |j|$ from below. The numerical projection includes a factor $1/2$ from taking real fields. The stronger sign gives 43.19573. If two causal unit charges are the only carriers, $\int |j|\le2$ at every instant gives at least **3.437 optical cycles**. This is a necessary condition for this packet with the old initial field. It is independent of the chosen temporal waveform.

## Two electric sources that launch the packet

These are inverse constructions with external control. They test Maxwell consistency, source size and the work required of any later collision model.

**A source confined to the child half.** Let $u=t/T$, $G=10u^3-15u^4+6u^5$ and $H=-4u^3+7u^4-3u^5$. In temporal gauge prescribe
$$
 A=G A_1-T H E_1,\quad E=-\partial_t A,\quad B=\operatorname{curl} A,\qquad
 \lambda\rho=\operatorname{div}E,\quad
 \lambda j=\operatorname{curl}B+\partial_t^2 A .
$$
The data start at zero and end at the target $(E_1,B_1)$, since $H(1)=0$ and $H'(1)=1$. The two Maxwell equations give charge continuity identically. Net charge vanishes, and $\rho$ vanishes at both endpoints. Turn off $j$ at the end and propagate freely. There is a finite jump of current. In the limit $T^-$ the second derivative of $A$ vanishes, so $\lambda j=\operatorname{curl}B_1$. Its radial component alone gives
$$
 \int |j|\ge \frac{2N}{\pi\lambda}\int m g/s\,dy=403.305
$$
independently of $T$. An added angularly invariant background cannot reduce this lower bound since opposite phases have opposite sign. The displayed interpolation fails the two-unit carrier test. This endpoint obstruction depends on that interpolation.

**A distributed source with minimum integrated squared current.** Let $(E_f(t),B_f(t))$ be the free solution with the desired data at $T=n\pi$. Use its known mode phases as a forward forcing pattern on $0<t<T$,
$$
 j(t)=-\frac{2}{\lambda T} E_f(t),\qquad \rho=0 .
$$
For each mode $E_f=e\cos[\sigma(t-T)]+b\sin[\sigma(t-T)]$. Duhamel's two endpoint equations integrate the current against these cosine and sine functions. They are orthogonal with squared norm $T/2$. The displayed source supplies the exact data from zero and is the unique minimum squared norm for the transverse launch. Any orthogonal addition increases the cost. Summing the modes gives
$$
 \int_0^T\|j\|_2^2dt=\frac{4M}{\lambda T},\qquad
 \|j(t)\|_1\le\frac{2}{T}\sqrt{\frac{2M}{\lambda}} .
$$
At $T=29\pi$ the latter bound is 1.98923 for this harmonic alone. This distributed drive passes one necessary global size check. It requires coordinated current throughout the slice. The bound does not cover simultaneous removal of the initial static sources, local carrier availability or the ability to deliver the energy. Applying the minimum cost separately to the odd part also strengthens the simple transmission bound to 5.21 million cycles for an integer multiple of $\pi$.

## What the collision still owes

Neither inverse drive evolves the occupation through the charged dynamics. The [earlier reference test](capture_transition.md) shows why fading a signed column cannot accomplish that. The evolving contact on a continuous skin must supply the electric current, account for work and both angular impulses, and say where the original carriers went. Energy retained in a returned pattern can be counted separately from radiative energy.
