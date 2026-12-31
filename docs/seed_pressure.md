# How much pressure is needed, and can one flow deliver it?

[Study](BHSM_SEED_ROUTES.md) · [Drift and charge](seed_speed.md) · [Cost certificates](../src/bhsm/systems/seed_split_cost.py) · [Moving construction](../src/bhsm/systems/seed_distributed.py) · [Data](../artifacts/systems/seed_routes.json)

Use the same angular coordinate and modes as the [speed comparison](seed_speed.md). Let $P_s$ denote orthogonal projection onto triplet $s$. In this section the same signed change $w$ of the gap passage gives both the linear drift $T_w$ and a positive load $p=\eta w^2$. Use $\eta=\kappa/2$ in the numerical controls. A general positive conversion $\xi$ would give $\eta=\xi\kappa/2$ at fixed speed normalization. This additional link from stored field energy to the particle operator is a hypothesis. The mode and time units come from different saved comparisons and have no independently derived physical conversion.

## An energy obstruction independent of the flow profile

Let $p_i(y)=|f_i|^2$. At aligned entry, with the drift supplying the specified pulse, define
$$
 \delta=(p_{U1}-p_{D1},p_{U2}-p_{D2},p_{N1}-p_{E1},p_{N2}-p_{E2}) .
$$
For any nonnegative load with angular mean $\bar p(y)$ the four requirements are $\int\bar p\,\delta\,dy=h$ with $h=(-36x,-40-48x,20-8x,84+8x)$. The [exact polynomial check](../src/bhsm/systems/seed_split_cost.py) proves
$$
 (-28,-1,-46,138)\cdot\delta(y)<198\quad(0\le y\le1).
$$
Subtract the left side from 198. Its value at zero is positive and the exact closed-interval root count is zero. Integrating the inequality gives
$$
 \langle p\rangle>(10712+2528x)/198 .
$$
The bound applies to every angular profile, including ones that depend on the second phase. It concerns this scalar positive response law. Pressure terms of either sign, additional currents or a different drift assignment require their own bounds.

For reference passage $q_0=0.8623940744$, through and around are $q_0+w$ and $2-q_0-w$. If both stay nonnegative, $\langle p\rangle\le\eta\max(q_0,2-q_0)^2$. At $x=0,\xi=1$ the lower bound is 54.1010101 and the cap is 1.0920909. Therefore a forward-only solution would require $\xi>49.53$ in this convention just to pass the diagonal test. This necessary condition is independent of pulse speed. It measures neither a particle's energy in joules nor the parent's actual energy supply.

## A narrow bracket when the phase-averaged load is radial

At a resting start require the pressure after averaging over $\psi$ to depend on $y$ alone. The U, N and E off-diagonal matrix elements vanish by angular integration. In D the first two slots have the same winding. Their overlap must vanish, adding the fifth moment $\int p(y)P_3(2y-1)\,dy=0$. Here $p(y)$ denotes that radial average.

| Spectral comparison | Lower bound | Constructive upper bound |
|---|---:|---:|
| $x=0$ | 71.5339 | 71.5581 |
| $a=1.157054135733433$ from the [archived family calculation](../artifacts/systems/operation_muon_family_pauli_20261215.json) | 82.2750 | 82.3021 |

The comparison at the second stretch does not select a physical shape. The table rounds outward. Both brackets have relative width below 0.04%. For the lower bounds use the five polynomials above and the following integer weights and ceilings. The strict polynomial inequalities were checked exactly after a numerical search.

| Case | Weights | Ceiling |
|---|---|---:|
| Round | 15895, −65038, −5264, 55444, −183755 | 100002 |
| Archived | 19711, −74197, −5561, 50628, −202554 | 100004 |

For the upper bounds take five unit-integral densities $(n+1)\binom ni y^i(1-y)^{n-i}$ with $n=65536$. The indices and full rational weights are in the record. They were sought to concentrate on the near-saturating regions of the lower bound. Their $j$th moment is $(i+1)_j/(n+2)_j$ using rising factorials. Solve the five equations over the rationals. All five weights are positive. The degree controls how tightly the example approaches the bound and is unrelated to the number of families.

To obtain a smooth velocity, add $10^{-4}[1-P_{11}(2y-1)]$ to the radial load. This changes each diagonal equally and the fifth moment by zero, since all test polynomials have degree at most ten. All the selected densities vanish at $y=1$. Divide the resulting load by $1-y$, multiply its square root by $\sqrt{2/\eta}\operatorname{Re}z_2$, and use this for $w$. The load after averaging the square over $\psi$ is exactly the desired one. The linear velocity averages to zero against every retained product. The bound includes the added amount. This is a resting entrance result only.

## One flow through an entire pulse

This is an inverse existence test. Set $\theta=(1-\cos t)/4$ for $0\le t\le2\pi$ to test the outward and returning legs up to the previously tested half-unit angle. The imposed time law is a control. The target in the [previous convention](seed_motion.md) is
$$
 i\dot M=H_uM-MH_d,\qquad
 H_s=L_s+P_s(T_w+\eta w^2)P_s .
$$

**1. Preserve nontrivial family differences.** Write $M=e^{i\theta B_u}e^{-i\theta B_d}$. Take a Hermitian matrix $D$ initially equal to $(L_u+L_d)/2$, the earlier minimum-norm choice at rest. Keep its excited two-by-two block. Only change
$$
 D_{02}=-\frac{\sum_{j=1,2}|M_{0j}|^2D_{jj}}{2M_{00}\overline{M_{02}}},\qquad D_{20}=\overline{D_{02}} .
$$
Use the zero limit at $\theta=0$. The numerator vanishes quadratically and the denominator linearly. For $b=\|B_u\|+\|B_d\|$ the remainder after the linear term of $M$ has norm at most $\theta^2 b^2/2$ by two differentiations. On both pairs $b^2/4<|(B_u-B_d)_{02}|$ and $b^2/8<1$. Thus neither denominator factor vanishes for $0<\theta\le1/2$.

Require pressure shifts $S_d=D-L_d$ and $S_u=MDM^\dagger-L_u$. These have zero 00 entries, and D10 is real. Then $L_u+S_u$ and $L_d+S_d$ intertwine. The linear drift $-\dot\theta B_s$ supplies precisely $i\dot M$. Adding the same scalar to every shift cancels out of the equation. It still costs energy.

**2. Find the missing angular information.** Let $w_b=-\dot\theta w_*$, using the minimum speed of the [forward test](seed_speed.md). Seek a real function $Z(y,\phi)$ with
$$
 P_s[(1-y)Z]P_s=S_s-P_s(\eta w_b^2)P_s .
$$
All four origin entries on the right agree. The D10 entry is real. Group the products $\bar f_i f_j$ by nonnegative difference $p=q_i-q_j$, removing their phase, normalization and $y^{p/2}$. The remaining radial polynomials $r_i$ have group sizes 10, 2, 3, 2, 2, 1, 1 at $p=0,1,2,3,4,6,8$ respectively. Each matrix $\int_0^1(1-y)y^p r_i r_j\,dy$ has strictly positive determinant by exact arithmetic. Hence the 32 remaining real entries can be specified independently. Inverting those Gram matrices constructs $Z$. This freedom explains why matching an inverse target need not reveal the underlying geometry.

**3. Supply the pressure through the same speed.** Define
$$
 Z_0(y)=\frac{1-P_{11}(2y-1)}{1-y},\quad
 w=w_b+\sqrt{2(Z+C Z_0)/\eta}\ \operatorname{Re}z_2 .
$$
Polynomial division and a root count give $Z_0>1/4$ throughout the closed interval. Choose $C$ four times a smooth upper bound on $|Z|$ from the sum of coefficient magnitudes bounded by Cauchy. The second term averages to zero over $\psi$ along with its linear drift and its cross term with $w_b$. Its mean squared contribution times $\eta$ is $(1-y)Z+C(1-P_{11})$. Since $P_{11}$ has zero projection on every measured product, the required pressure matrices are exactly $S_s+C I$.

This proves the projected identity through the continuous test cycle. At its endpoints the flow pattern and exchange matrix return, while physical state recurrence and stability are separate. Forward quadrature at 36 and 48 radial nodes checks the matrix defects below $5\times10^{-7}$ at four stages and two stretches. Additional tests cover both signs of the rate at intermediate angles. The construction uses a loose positivity bound. At $x=0$ its common offsets run from about 855,000 at entry to 1,036,000 at the turning sample. These are costs of this particular inverse choice. The earlier narrow bracket concerns a different optimization at rest.

## Remaining physical conditions

The shared flow uses the same opening for every row. The construction determines neither the choice of the hidden component nor the energy needed to create and maintain its gradients. A stationary split comparison does not supply a mass-continuity law across the angular coordinates. The external work, return of the carried portion of spacetime, sign of the mechanical traction and couplings to modes outside the measured triplets require a parent solution. The large hidden velocity can cause further leakage. No inference about a stable physical particle follows from the projected identity alone.
