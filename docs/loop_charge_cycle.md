# From initial overlap to a separated charge

[Overview](BHSM_LOOP_CHARGE.md) · [Sign reconstruction](loop_charge_orientation.md) · [New releases](../src/bhsm/systems/loop_launch.py) · [Bounds](../src/bhsm/systems/loop_charge.py) · [Record](../artifacts/systems/loop_charge.json)

## Two launches with no local electric field

Use the same two $n=5$ sectors, mass $\mu$, stiffness $Z=16$ and [radial Maxwell equations](selection_radial.md) on the fixed **unit** optical scale. Reuse the reflected vacancy rule. Put $y=|z_1|^2$, $K=y(1-y)$ and use $dy$ after angle integration. The child region is $y>1/2$. Define $C$ as the excess of the added over the removed probability inside that half. The original charge is $-eC$, the conjugate gives $+eC$. The return half carries the opposite value.

Require equal initial densities at every point. The regular upper and lower rows have factors $y^{5/2}$ and $y^3(1-y)^{1/2}$. A simple choice with both rows on the positive $T$ leg uses the lowest powers that yield a common factor $K^5$ times $1-y$ and $y$ in their squared amplitudes. In the notation of the radial calculation, with the lower row's explicit $i$ stripped off,

$$
 f=2772 K^5,\qquad U=\sqrt{f(1-y)},\qquad D=e^{i\delta}\sqrt{f y}.
$$

The factor normalizes $\int_0^1 f\,dy=1$. This is a chosen regular preparation. The old occupation signs can be recovered from the unchanged second rotation levels and the stated angular balance. The two densities coincide, the signed tangential current vanishes by reflection and the initial Maxwell data can be zero. Neither column is empty.

The unsigned outward unit-frame current is $j_r=2\sqrt K f\sin\delta$. The signed pair gives $J_r=j_r(y)+j_r(1-y)$, including the motion of the compensating state. The area factor for the increasing-$y$ cut is $2\sqrt K$. The initial flux and acceleration are

$$
 C(0)=0,\qquad \dot C(0)=2 f(1/2)\sin\delta,\qquad
 \ddot C(0)=24 f(1/2)\cos\delta .
$$

To see the acceleration directly, set $a=\sqrt{f(1/2)/2}$ and $b=e^{i\delta}$. The upper and lower entries of $H(U,D)$ in the initial mass leg at the cut are $a(6.5-6b)$ and $a(-6-5.5b)$. Differentiate $4\operatorname{Im}(U^\dagger T D)$ using $i\dot\psi=H\psi$. The mass term is orthogonal at launch. This calculation has no incident electromagnetic force.

Each row has norm squared $1/2$. The free upper-to-lower derivative sends the upper polynomial $(1-y)^3$ to $-6(1-y)^2$. The initial total signed matter energy including both columns is therefore $1-12\cos\delta$. We use two transparent choices.

| Launch | Optical energy | Initial rate of $C$ | Initial acceleration |
|---|---:|---:|---:|
| Match the [saved unit-scale pair](circulation_moving.md) and take the positive sine | 12.99947281307 | 0.050749 | −64.96590 |
| Set $\delta=\pi$ for zero current everywhere | 13 | 0 | −64.96875 |

The first condition fixes a cosine from the energy budget. The other sine sign is allowed. Neither a target charge nor a recovery time entered the preparation. In the second case the local electric source starts at zero in **all four components**. It develops a radial current because the two phase patterns evolve differently under the same Hamiltonian. Conjugating the launch reverses the electric response at every time. The seed and the clock stay fixed. This is a redistribution of an assumed pair.

## Where the energy goes

The [shared radial evolution](../src/bhsm/systems/selection_radial.py) follows both releases for $0\le\tau\le 2\pi$. The amplitude and transverse field equations are unchanged. Compare orders 12 and 16, 144 quadrature nodes and relative time tolerances $2\times10^{-11}$ and $2\times10^{-12}$ at 1,025 reporting times. The measured maximum difference over the recorded functions is below $10^{-7}$. The cut derivative and direct radial current agree within $10^{-8}$ in these samples. Independently Gauss gives $C=4K V'/\lambda$ at $y=1/2$, agreeing within $10^{-10}$. The total energy error is below $10^{-8}$. These are numerical consistency checks.

The energy-matched run reaches a sampled range $[-0.35243,0.98951]$ in $C$. The positive launch slope gives way rapidly to the negative acceleration. Its largest sampled separation occurs near $3\pi/2$. The combined longitudinal and transverse field energy is then 0.00394573, taken from the matter. At $2\pi$ the field retains about $1.1\times10^{-9}$ and $C$ is about $-0.000026$. The zero-current launch reaches 0.98951 and ends near $-0.0000064$. Changing the charge inside the region does not change the total. This compares matter and Maxwell dynamics at fixed geometry. The initial constraint on total angular momentum does not solve the local gravitational constraints.

## An estimate that covers the time between samples

The following bounds use the exact finite equations at either saved radial order, independently of the sampled trajectories. Assume unit normalization, the chosen stationary branch, fixed real mass profile with $\|\mu s\|_\infty<0.0005$, and the angular and scalar cutoffs of the earlier [radial test](selection_radial.md). The prepared stationary profile is held fixed for that test. The separate new launches use $s=1$. Nothing here bounds an arbitrary increase of the cutoff or an angular deformation.

Write $N=12,16$, $M=2N+7\le39$, $H_M=\sum_{r=1}^M 1/r<4.254$, $\lambda=1/(32\pi^2)<0.003167$. Let $\chi$ be the positive $T$ massless free upper row $\sqrt6\,z_1^5$. It has unit norm, energy $6.5$ and norm $1/8$ on the wrong half. Its free spectral gap in this sector is one, including the other mass leg.

1. For odd scalar mode $k$, the normalized Legendre function is bounded by $\sqrt{2k+1}$. The source is twice its expectation. The inverse divides by $4k(k+1)$. Summing $(2k+1)/(k(k+1))=1/k+1/(k+1)$ over the odd indices gives $\|V\|_\infty\le\lambda H_M/2$. Two normalized states at distance $d$ have potential difference at most $\lambda H_M d$.
2. With $r=k+1$ the angular polynomial is $p_k(y)=\sqrt{2r}P_k^{(0,1)}(2y-1)$. The bound $\sqrt y\,|P_k^{(0,1)}(2y-1)|\le1$ follows by rotating two coordinates with cosine $\sqrt y$ and sine $\sqrt{1-y}$. In the normalized symmetric power of degree $2k+1$ the diagonal entry for occupations $(k+1,k)$ is $\sqrt y\sum_j {k+1\choose j}{k\choose j}y^{k-j}(y-1)^j$ by expansion. It equals the displayed Jacobi expression and the rotation is unitary. Therefore the angular multiplier combining both reflected directions has norm at most $2\sqrt r$. Its compression cannot increase this bound. The source coefficient $j_r$ here denotes the corresponding angular expectation, distinct from radial velocity above.
3. For a coefficient vector $p$ the operator norm of $\alpha\cdot A(p)$ is at most $\sqrt{2M(M+1)}\|p\|_2<56\|p\|_2$ for nonzero $p$. On $\chi$ the sharper bound is $\sqrt6\|p\|_2$, by orthonormality in $y\,dy$ and $6[y^5+(1-y)^5]\le6$. The quadrature is exact on these products.

### Why the overlapping launch cannot enter the stationary state in one cycle

For the **initially overlapping** trial, $p(0)=\dot p(0)=0$. The angular wave equation has frequency $2r$ and forcing $\lambda j_r$, so $\|p(t)\|_2\le\lambda\sqrt{H_M}\,t$. The initial overlap amplitude $|\langle\chi,c(0)\rangle|=\sqrt{6\cdot2772}/504<0.256$ follows by integration. Removing the free phase, the derivative of this overlap is bounded by the perturbing Hamiltonian acting on $\chi$. Thus for $t\le 2\pi$,

$$
 |\langle\chi,c(t)\rangle|
 \le 0.256+(0.0005+\lambda H_M/2)t+
 \sqrt6\,\lambda\sqrt{H_M}\,t^2/2 < 0.618.
$$

The numerical maximum is 0.25604 rounded upward. The selected stationary state is within 0.022 of $\chi$ as shown below. Therefore the overlap amplitude with the stationary state is **below 0.64** at all times in this window, even when nearly one unit of charge is inside the child half. This excludes capture into that particular state over this interval.

### Why an already separated pair retains its sign

For the stationary field $p_{*,r}=\lambda j_{*,r}/(4r^2)$ the angular potential is bounded by $\lambda H_M$. The total perturbation of the massless operator is at most $w=0.0005+1.5\lambda H_M<0.021$. The selected eigenvalue is within $w$ of the isolated free one by Hermitian perturbation. Projecting its eigenvector equation onto the complement gives a sine of angle at most $w/(1-w)$. Aligning phase gives $\|c_*-\chi\|<0.022$. This uses the branch of the saved solve, without asserting that the parent selects it.

Launch at most $1/32$ orthogonal admixture as in the saved runs, with the stationary transverse field and zero initial field velocity. In the stationary phase frame let $d(t)=\|c(t)-c_*\|$, so $d(0)<0.032$. Each current coefficient changes by at most $4\sqrt r\,d$. The wave formula gives

$$
 \|p(t)-p_*\|_2\le 2\lambda\sqrt{H_M}\int_0^t d(u)\,du .
$$

Use unitarity of the **live** Hermitian evolution on the difference. Only the changed operator acting on $c_*$ drives its norm. The angular bound on $c_*$ uses $\sqrt6+56(0.022)$, giving

$$
 d'(t)\le a d(t)+b\int_0^t d(u)\,du,\qquad
 a=0.0135,\quad b=0.0482 .
$$

This upper derivative inequality also holds at zero by continuity of the forcing. Remove $e^{at}$ and compare the resulting positive integral inequality with the solution of $y''=by$, $y(0)=0.032$, $y'(0)=0$. Hence $d(t)\le0.032e^{at}\cosh(\sqrt b\,t)<0.074$. The [rational check](../src/bhsm/systems/loop_charge.py) uses $2\pi<44/7$ and positive series with a geometric remainder.

Throughout the cycle the distance to $\chi$ is less than $r_0=0.096$. The wrong-half probability is at most $(1/8+r_0)^2=0.048841$. The reflected return gives

$$
 C>1-2(1/8+r_0)^2=0.902318,\qquad
 J>1-2r_0^2=0.981568 .
$$

The second inequality uses $\alpha_K\chi=\chi$ for the Hopf tangent of the [orientation calculation](loop_charge_orientation.md). Restricting the added wave's passage to the child half still gives more than 0.932727. The other leg has the opposite integrated passage. The conjugate reverses the lifted phases while preserving the unsigned passage.

For a clock check the angular potential is below $0.355$ by the wave estimate above. The lowest free level is no lower than $-(2N+6.5)$. The integrated covariant rate of the added wave, with its physical phase restored, is at least $6.5-(2N+13)r_0^2-0.0005-0.355>5.7$. The reflected rate is opposite. These are integrated bounds in optical units. They do not assert a local clock rate inside the seed.

The previous [dipole estimate](BHSM_HANDEDNESS.md) required a continuum sample-error hypothesis. This bound instead concerns the finite equations for all times in one cycle. It does not establish attraction, physical stability or charge quantization.
