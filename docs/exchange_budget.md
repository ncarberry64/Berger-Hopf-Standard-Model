# Which charged states fit the remaining energy?

[Level exchange](BHSM_LEVEL_EXCHANGE.md) · [Saved history](../artifacts/systems/recurrence_history.json) · [Energy calculation](../src/bhsm/systems/exchange_budget.py) · [Checks](../tests/test_systems_exchange_budget.py)

**The energy left at trip 288 rules out a purely positive free spectrum in this closed optical model.** Some weight must remain on the negative side or move there. This conclusion allows all retained levels and changing populations.

The live energy is 9.850992. Minimizing the surroundings at the saved charged and Maxwell state gives 9.646887, leaving 0.204105 in environmental motion above that minimum. The normalized free positive weight across **both** blocks is 0.849136. The calculation reads the restart directly. No time steps or selected final states enter it.

## Prevent a false escape to large fields

Take the retained winding five, radial order ten, angular degree seven, four shape modes and saved angular inventories. Use the [minimized energy](organize_cost.md#keep-both-signs-and-all-conserved-angular-inventories) with full directional stress. Let $F=2c^\dagger H_f c$ for the massless generator, $\|c\|=1$, and
$$
 u^2=(p^T\Omega^2p+\|v\|^2)/\lambda
$$
for the transverse Maxwell energy. Its saved value is $u=0.0491255$. The mass correction to $F$ is bounded by $2|\mu|$. The uniform angular cost is $A_0=0.02491985$ and the remaining angular squares and electric energy are nonnegative. The minimized shape correction is $-\|R^{1/2}P\|^2/2$ with $R=\gamma\,\mathrm{diag}(44/5,8,1688/35,48)^{-1}$ from the [pressure equations](recurrence_pressure.md).

Here is how the matrix bounds are obtained. Use operator norms and the [stress vertices](../src/bhsm/systems/directional_vertices.py). Write $M_j$ for the transverse matter matrices, $T_i,L_{ij}$ for the matter and magnetic terms of stress, $G_i$ for the Gauss term and $B_i,W_i$ for the transverse quadratic terms. The odd scalar coefficients obey $|\rho_k|\le d_k=2\sqrt{2k+1}$ by the Legendre bound and unit norm. Cauchy–Schwarz gives
$$
 \begin{aligned}
 D^2&=\lambda\sum_j\|M_j\|^2/\Omega_j^2,\\
 a_i&=2\|T_i\|+\tfrac12 d^T |G_i|d,\qquad
 b_i^2=4\lambda\sum_j\|L_{ij}\|^2/\Omega_j^2,\\
 e_i&=\max(\|\Omega^{-1}B_i\Omega^{-1}\|,\|W_i\|).
 \end{aligned}
$$
The absolute value on $G_i$ is entrywise. Magnetic interaction costs at worst $-2Du$. Each $|P_i|\le a_i+b_i u+e_i u^2$. The evaluated $D$ is 0.067028 to upward rounding. The three vector norms after multiplication by $R^{1/2}$ are about 0.46137, 0.00220 and 0.03776. Rounding outward gives the lower bound on live energy
$$
 H\ge F+A_0-2|\mu|+u^2-0.136u
 -\tfrac12(0.47+0.003u+0.038u^2)^2 .
$$
Although extrapolating the relaxed pressure to unlimited fields makes the quartic unbounded below, **at $u=9$ even $F=-53$ gives $H>20.40$**. Continuity and nonincreasing live energy prevent reaching this radius from the saved state. This is an energy barrier inside the truncated equations. The large radius has no interpretation as a physical limit on fields.

For $0\le u\le9$, replace $0.038u^2$ inside the square by $0.342u$ and complete the remaining quadratic. This yields $H\ge F-0.111$ for every subsequent state. In the other direction, at $p=v=0$ take the minimizing surroundings. Drop the strain credit and bound the two angular quadratic forms entrywise using $|J_j|\le2\|S_j\|$ and the electric term by $\tfrac12\lambda\sum d_k^2/[4k(k+1)]$. This gives a **static trial** of energy at most $F+0.185$ for every column. These are analytic inequalities with numerical matrix checks at the saved orders. Floating-point errors have no interval certificate.

## What follows without holding either occupation fixed?

For total negative free weight $q$, the full two-block spectrum gives $F\ge13(1-q)-53q$. Hence
$$
 q\ge\frac{13-H-0.111}{66}.
$$
At the saved budget and below, this requires at least **4.60%**. Restricting to the seven initial levels would raise the bound to 8.43% because the lowest pair contribution there is $-23$. A pure negative level has a static trial below budget. Energy alone does not select it or explain how excess energy would be transferred.

## Compare the candidate pairs at the measured weight

Use the [seven-level comparison](recurrence_levels.md) to test a column with one level of each sign. For single-column levels $E_-<0<E_+$ put $a=2E_-$, $b=2E_+$ and let $p_+$ vary. Then $F=a+(b-a)p_+$. A static trial fits when $p_+<(H-0.185-a)/(b-a)$. Every continuation is excluded at that budget when $p_+>(H+0.111-a)/(b-a)$. The strip between those tests remains unresolved by these two bounds.

At $p_+=0.849136$ the three lowest positive combinations pass the energy test. With zero transverse data and minimizing surroundings their energies and contrast floors over **all** relative phases are

| Single-column levels | Free pair energy | Static energy enclosure | Contrast above |
|---|---:|---:|---:|
| −11.5, +6.5 | 7.56889 | 7.59687–7.59697 | 0.8136 |
| −9.5, +6.5 | 8.17235 | 8.20112–8.20160 | 0.8378 |
| −7.5, +6.5 | 8.77580 | 8.80285–8.80745 | 0.9295 |

The real quadratic moments are affine in the cosine of the relative phase. Gauss stress is quadratic in those moments. The minimized energy is therefore at most quartic in that cosine. The reader obtains the degree-four Bernstein coefficients from five evaluations on the full cosine interval. Their extrema enclose the polynomial by nonnegative partition of unity. The nine combinations with higher positive levels all exceed budget even allowing Maxwell and material feedback, since their free pair energy is at least 10.96543. Angular compatibility, pressure recurrence and dynamical access remain independent tests.

**Allow transfer into other levels.** At any specified $p_+$ let $\eta$ be the total weight outside the proposed pair, distributed arbitrarily across both blocks. Moving weight within each sign changes $F$ by at least $-\eta\max(b-13,a+53)$ and at most $\eta\max(53-b,-13-a)$. At the observed sign split the cheapest excluded pair $(−11.5,+8.5)$ needs at least 3.34% outside weight to fit. Reducing the positive fraction also changes this conclusion. For $(−11.5,+6.5)$ up to 5.24% outside weight still guarantees a static trial below budget. In that example the unpaired upper level then carries at least $p_+-\eta>0.796$, enough to [protect positive contrast](recurrence_levels.md#a-sign-test-valid-in-the-full-retained-space) at that instant. No equation here holds these populations fixed or proves that the trajectory reaches or stays near any of the trial states.
