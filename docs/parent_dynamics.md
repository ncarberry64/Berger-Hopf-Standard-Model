# Motion from the energy constraint, pressure and charged state

[Main result](BHSM_MOTION.md) · [Mean equations](../src/bhsm/systems/parent_mean.py) · [Evolution](../src/bhsm/systems/parent_dynamics.py) · [Measurements](../src/bhsm/systems/parent_timing.py) · [Tests](../tests/test_systems_parent_dynamics.py)

**There are two distinct gravitational calculations.** The first retains the [archived self-similar cap constraint](BHSM_AETHER_POST_CUT_SELF_SIMILAR_PERSISTENCE_V15_47.md). The second uses the [closed four-dimensional Einstein comparison](axis_gravity.md) to test a geometry that can turn. Neither substitutes for the [local parent equations](parent_clock.md).

## Starting information and clock

Use $\ell_\kappa=1$ for the join, $R$ for the intrinsic radius, $J=2R$ for the round join radius and $R_i$ for a reference radius. Set
$$
 r=R/R_i,\quad z=\log r,\quad d\tau=dt/R,\quad
 T=t/R_i,\quad u=z'=dR/dt,\quad T'=r .
$$
A prime denotes $d/d\tau$ unless otherwise indicated. Content energy $E$ and integrated spatial trace $\Pi$ are both in units of $1/R_i$. A closed account of the contents satisfies $E'=-u\Pi$. Positive pressure does work during expansion. This identity fixes a change of energy **given** a change of radius. Motion requires a separate constraint and spatial equation.

Take $v_0R_i=A_i$ directly from the saved preparation. The absolute ratio $v_0\ell_\kappa$ is still open. Aligning $A_i$ with the archived mean slice is a comparison choice. Use $s=v/v_0>0$, $A=A_i r s$, $\alpha=128\pi^2(R_i r)^6$. The normal motion of a material median and the change of the spatial radius are distinct [enclosure variables](parent_enclosure.md).

## Recover the mean without evolving the old cap again

The [archived result](../artifacts/BHSM_aether_post_cut_self_similar_persistence_v15_47.json) gives $J_*=2.02327083$, $G_*=0.01914281$ and the contracting orientation. The mean volume of a half is $V_c=\pi^4 J^7/6$. The analytic carrier integral from the [join work](parent_material.md) gives $\bar\Lambda=22528/(3150\pi^2)$. For $x=J^{-2}$ the old mean constraint, with its single conserved shear coefficient $D$, reads
$$
\begin{aligned}
 21G &= K-a x+b x^4+D x^7+F_{\rm rot},\\
 K &=15\sqrt[3]5/8,\quad a=21-7\bar\Lambda/2,\quad b=2401\bar\Lambda/8,\\
 F_{\rm rot} &= [8V_c^2\bar\Lambda(1+343x^3)]^{-1}.
\end{aligned}
$$
The $x^7$ term is the stored trace-free motion diluted as $J^{-14}$. Recover $D$ by one substitution at the saved slice, obtaining about 17949.59. This uses the exact carrier average and the rounded initial constraint. It does not rerun the old reconstruction or import a new shear fit.

**A global check replaces a scan.** For $2.02327<J_*<2.02328$ and the stored $G_*$ rounded within the interval used by the [rational test](../src/bhsm/systems/parent_mean.py), $D>17900$. In particular
$$
 21G > 3.206-18.464x+217.46x^4+17900x^7
 \ge L(x)>0.064+0.044x,\qquad x\ge0 ,
$$
where $L$ is the lower polynomial's tangent at $x=0.2093$. Its second derivative is nonnegative on this domain. Thus $G>8/2625$ everywhere on this reconstructed branch. This test strengthens the sign result and gives a speed bound that survives any nonnegative added energy in the same constraint.

## Attach the contents once

For two reflected halves, count the total trace energy once over $2V_c$. With conversion weight $w>0$ define $c=w/(42 V_c R_i)$. At $w=1$ the added integrated proper energy is $E/R_i$. A second test uses $w=(2\pi^2)^2$ to check the effect of reading that same coefficient in an orbit-normalized action. This comparison does not select the conversion or a distributed bulk stress. Keep the intrinsic state and gauge exchange together, without adding a second Maxwell or contact energy.

The two mean equations are
$$
 u^2=R^2(G+cE),\qquad
 u'=R^2\left[G+\tfrac12G_z-\tfrac c2(5E+\Pi)\right].
$$
The second follows by differentiating the first with $c_z=-7c$ and using the work identity. Use the continuous acceleration equation through any regular turn. Here the first equation forbids a turn if $E\ge0$. The launch speed is recomputed with the added energy. We keep the archived orientation in the contracting trial and separately test the expanding orientation. A contraction is observed down to $0.95R_i$ and an expansion to the earlier experiment's outermost radius. These are observation cutoffs. No force or reversal acts at either cutoff.

At any putative hold, both speed and acceleration must vanish. The **additional** signed content energy and trace needed at the given state are
$$
 \Delta E=-G/c-E,\qquad \Delta\Pi=(7G+G_z)/c-\Pi .
$$
The energy correction would be negative. This is a deficit in a restricted equation. It supplies no physical source of negative energy. Changing the shape, curvature, flux or shear evolution changes the equation itself. The [local lapse test](parent_clock.md) also constrains where a correction must act.

## Test the available energy against a local equation

The mean equation allows expansion. Does its inventory even suffice to satisfy the local lapse variation? Grant arbitrary spatial redistribution at each instant. Assume a round slice, uniform lapse and trace of the expansion rate, the archived mean shear scaling and a nonnegative distribution of the added lapse energy. Keep the identity material profile and the same two caps. This test uses the **integral** of the shear and gives up any assumption of a fixed shear profile.

The [spatial probe](parent_clock.md#how-much-distributed-response-is-needed) has minimum above $-3/4$. Let $V_o=(2\pi^2)^2$ and $B_p=675392/(31216185\pi^2)$. The trace-free kinetic energy enters the lapse constraint with the same sign as added positive energy. Even if all of that energy and the contents could be placed at the most helpful depth, one needs
$$
 \underbrace{2V_cD/J^{14}}_{S(J)}+wE/R_i
 \ \ge\ \underbrace{\tfrac83 V_o B_p
 \left(\tfrac72 J^5+\tfrac{2401}{8J}\right)}_{B(J)} .
$$
The right side counts both halves. It omits the additional positive rotation cost. A purely median source is invisible to the probe, so this is deliberately more generous than the physical placement of the particle. If the distributed lapse variation is signed, includes additional curvature terms or couples to lapse derivatives, the argument must be redone.

For $J\ge J_*>2$, $B$ increases and $S$ decreases. If $E$ does not exceed its launch value, solving the equality with $E=E_i$ gives an upper limit on the radius ratio for which this necessary condition can hold. Without that assumption, the work law on a monotone expansion requires the following mean trace over log radius
$$
 \frac{1}{\log r}\int_0^{\log r}\Pi\,dz
 \ \le\ \frac{E_i-(B(J)-S(J))R_i/w}{\log r}.
$$

| Averaged trial | Upper radius ratio if $E\le E_i$ | First field ratio | Fraction of local requirement available at that match | Required mean trace at most |
|---|---:|---:|---:|---:|
| Tau, $w=1$ | 1.22467 | 2.05852 | 0.002965 | −14,186 |
| Tau, $w=V_o$ | 1.44728 | 2.05852 | 0.129133 | −30.55 |
| Muon, $w=1$ | 1.22453 | 31.77053 | $2.30\times10^{-11}$ | $-2.56\times10^9$ |

The numbers are rounded. The trace has units $1/R_i$. This is a test of compatibility of the assumed inventories, without a claim that the full solution stops or turns at the limit. Even the larger tau weight would need the contents to gain energy on expansion. The projected trial does the opposite. Varying the radius alone cannot repair the missing local balance under these assumptions.

## Evolve matter, field and scalar together

Use the [saved spin projection](passage_modes.md) and [pressure derivatives](parent_pressure.md). For a neutral mean comparison take two independent charge-conjugate copies with equal stress, averaging over orientations. Each includes its own charged field and neutral spectator channel. Their probabilities are reported per copy. This idealization cancels the net electric charge and uses an isotropic stress trace. Mutual interactions, local Gauss and angular constraints, the full neutral current and the physical process of making the pair remain open. The earlier complex vectors are reused for the loaded probes. The scalar is prepared at $s=1$ with zero radial momentum, including in those probes.

Write $a_c$ for one normalized state, $h$ for its conformal energy matrix, $G_f$ for the real skew field connection and $B=h/r$. The two logarithmic derivatives of the radial parameter $\alpha/m$ are 4 and $-2$. The state obeys
$$
 a_c'=-ih a_c-(u-s'/(2s))G_f a_c .
$$
An irrelevant common phase may be removed. Use twice the expectations of $B$, $-D_z B$ and $-D_{\log s}B$ to obtain $E_m,\Pi_m,F$. Here $D$ includes the commutator with the appropriate connection. The two basis derivatives are parallel in parameter space, so they have zero mutual curvature in this projection. The projected work law is $E_m'=-u\Pi_m-Fs'/s$.

Reuse the [homogeneous scalar normalization](shared_higgs.md) with a real neutral magnitude, $W=2\pi^2 A_i^2$, $k=A_i^2/8$ and speed $d=ds/dT$. The quartic $1/8$ remains an illustrative input. Couple the force of this charged state in place of the earlier occupation swaps.
$$
\begin{aligned}
 s'&=rd,& d'&=\frac{F}{Wr^2s}-3ud-rk(s^2-1)s,\\
 K_s&=Wr^3 d^2/2,& U_s&=Wr^3 k(s^2-1)^2/4,\\
 E&=E_m+K_s+U_s,&\Pi&=\Pi_m+3(K_s-U_s).
\end{aligned}
$$
Differentiating the scalar energy gives $-3u(K_s-U_s)+Fs'/s$, so the two source powers cancel exactly. The geometry receives the opposite of the integrated work on the contents. The reported total is the energy of the added contents. It excludes any assignment of a global gravitational energy.

Separately, for field amplitudes $a_f$ with frequency matrix $Q$ and matter amplitudes $a_m$, record $2a_f^\dagger Q a_f/r$. Its internal gain rate is $4\,\mathrm{Im}(a_f^\dagger Q h_{fm}a_m)/r$. Its geometric and scalar work use the field subblocks of the trace and force after removing the $3/2$ spectator contribution. The three integrated powers are checked against the field energy change.

## A bound independent of return phase

Let $p$ be the probability in the field plus spectator sector. The [three-mode vertex bound](passage_cycle.md#a-bound-that-does-not-need-the-phases) gives $|(\arcsin\sqrt p)'|\le C/(\pi A_i r s)$ with $C$ defined there. For a monotone leg between $r_1<r_2$ in either direction, assume nonnegative added energy and $s\ge s_{\min}>0$. The lower bound on $G$ gives
$$
 \Delta\tau \le \frac{r_1^{-1}-r_2^{-1}}{R_i\sqrt{8/2625}},\qquad
 |\Delta(\arcsin\sqrt p)|\le
 B_*=\frac{C(r_1^{-2}-r_2^{-2})}{2\pi A_i s_{\min} R_i\sqrt{8/2625}} .
$$
This follows by integrating $|d\tau|=|dr|/(r|u|)$. On a loaded return, heavy probability cannot exceed $1-\sin^2(\max(0,\arcsin\sqrt{p_{\rm in}}-B_*))$. Other products can only lower that ceiling. The reported test assumes $s_{\min}=0.99$. The very small scalar changes in the trajectories support this condition numerically. There is no interval enclosure for the continuous scalar.

## A geometry that does turn

A separate closed four-dimensional comparison has zero cosmological term and $L=\kappa/(6\pi^2 R_i^2)$. The [round equations](axis_gravity.md) reduce to
$$
 u^2=LE/r-1,\qquad u'=-L(E+\Pi)/(2r) .
$$
Use $L=1$ for both families first. The muon trial turns too early to meet the field. To test a long excursion, use $L=256$ for the muon in both radius controls. Its free content energy near $r=47$ is about 0.19, so $L$ must be about 250 or greater to reach that radius. The value 256 deliberately tests reach. No data fix it. This comparison has no asserted identification with $\kappa_1$.

An exact pause requires $\Pi=-E$ as well as $r=LE$. On the solved comparison trajectories the sampled total trace is positive. The [independent time and pressure bounds](parent_residence.md) explain why passage alone leaves little opportunity for transfer.

## Numerical scope

The [solver](../src/bhsm/systems/parent_dynamics.py) tabulates $h$ and $G_f$ in $x=z-\tfrac12\log s$ using quintic interpolation. At fixed $x$ the field basis stays fixed. The coefficient of $\log s$ is $h/2-r(F_{\rm op}+\Pi_{\rm op}/2)$ for one copy at $s=1$. This first-order expansion of the matrix in the small scalar change avoids a radial eigensolve at every fast scalar step. The nonlinear scalar potential is retained. Energy, trace and force are differentiated from the same interpolant.

The adaptive eighth-order integration checks the independent speed constraint, norm, work on the contents and work on the field. At 81 points per run it compares the matrices to fresh unexpanded evaluations. Refinement changes the density from 50 to 80 intervals per unit log radius and tightens time tolerances by five. The largest change among selected observables at 101 matched fractions of the trip is below $5\times10^{-7}$. The [independent nonlinear return test](../tests/test_systems_parent_dynamics.py) instead uses the direct matrices and canonical scalar momentum. The peak occupation statistic uses 1,001 samples. These checks estimate numerical sensitivity only. The bracket widths of $10^{-4}$ on either side of a free match are comparison intervals, without any physical linewidth assignment.
