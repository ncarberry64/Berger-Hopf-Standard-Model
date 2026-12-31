# What can drive the geometry through both matches?

[Whole passage](BHSM_PASSAGE.md) · [Earlier crossings](transition_crossing.md) · [Calculation](../src/bhsm/systems/passage_geometry.py) · [Tests](../tests/test_systems_passage_geometry.py)

**The stored path reaches neither match.** The two-match experiment requires another history. It also requires a work budget. A charged quantum carried from the first match loses energy to an expanding geometry even if its occupation stays at one.

## Reach and normalization

Write $R_i$ for the initial radius and $A=vR$ for the scalar amplitude times the intrinsic radius. The saved [three-swap preparation](shared_higgs.md) has $M_\tau R_i=3/2$, so $A_i^2=9/(2Y_\tau^2)$ and $A_i\simeq209.9314$. The [history bound](weak_levels.md#can-the-saved-motion-reach-the-crossing) gives every $M_hR<1.511$. At the first field match $(M_hR)^2=y+3\sqrt y$ with $3<y<8.8$. Even the lower end of this range lies above the stored preparation.

For the round lift use $R_F=2R$. The [five-dimensional coefficient law](BHSM_AETHER_EINSTEIN_CARTAN_JOINT_PUSHFORWARD_V15_75.md) and [charged trace convention](transition_kernel.md) give
$$
 K_{G5}=2\pi^2\kappa_1 R_F^3,\qquad K_{F5}=K_{G5}R_F^2/2,\qquad
 \alpha=4R K_{F5}=128\pi^2\kappa_1R^6
       =128\pi^2\left(\frac{A}{v\ell_\kappa}\right)^6 .
$$
Here $\ell_\kappa=\kappa_1^{-1/6}$ is the [parent length unit](BHSM_AETHER_CYCLE_SCALE_RENORMALIZATION_V15_89.md). The stored intrinsic $A_i$ does not fix $v\ell_\kappa$. Changing units cannot choose this dimensionless ratio. Once a comparison fixes it on one history with constant $v$, every radius uses the same coefficient law.

At fixed $v$, set $q=R/R_i$. The [saved free three-particle equalities](weak_levels.md) imply the following reach. Intermediate passages can alter the energy and the actual location of the later response.

| Channel | $q_3$ at free equality | $\alpha_3/\alpha_i=q_3^6$ | Necessary initial expansion rate in the separate energy test below |
|---|---:|---:|---:|
| Tau to electron | 2.82843 | 512.0004 | above 1.352 |
| Tau to muon | 2.84379 | 528.9134 | above 1.357 |
| Muon to electron | 47.08374 | $1.0895\times10^{10}$ | above 6.788 |

A separate necessary test uses the [four-dimensional Einstein comparison](axis_gravity.md) with a closed round space, fixed positive gravitational coefficient $\kappa$, zero cosmological term and complete compatible stress. Its time constraint is $\dot R^2+1=\kappa E/(6\pi^2 R)$ in proper time, with $E$ the total proper energy. Therefore $E_3/E_i\ge q_3/(1+\dot R_i^2)$. If $E_3\le E_i$, for example during expansion with nonnegative total pressure and no outside power, one needs $|\dot R_i|\ge\sqrt{q_3-1}$. This is a scale-factor rate. The [normal speed](parent_enclosure.md) of the reflected median can stay zero. With $W$ the integrated work done by the contents on the expansion, additional net input must be at least $E_i[q_3/(1+\dot R_i^2)-1]+W$. A negative bound imposes no positive input requirement. Neither the Einstein comparison nor its $\kappa$ follows from the gauge coefficient alone.

## Could the homogeneous scalar supply the travel?

Consider only the earlier homogeneous scalar with quartic $1/8$, the three relative occupations and an arbitrary monotone expansion from their saved preparation. Keep the scalar and spinors continuous. Leave out applied fields and additional sources. Write $a=|v|/v_0$. In units of $1/R_i$, decompose the [stored energy and stress equations](shared_higgs.md) into Dirac energy $D$, its spatial trace $S$, scalar kinetic energy $K\ge0$ and potential $U$. The equations read
$$
 E=D+K+U,\quad \Pi=S+3(K-U),\quad
 U=q^3 U_0(a^2-1)^2,\quad U_0=\pi^2 A_i^4/16,\quad dE=-\Pi\,d\log q .
$$
The potential follows from $V=2\pi^2R^3$ and $\lambda_H v_0^4(a^2-1)^2/4$. On a trial interval with $|a-1|\le\delta=7\times10^{-5}$, unitarity bounds $|S|\le9/q$ and
$$
 |D|\le 2\sum_f\sqrt{9/4+(1+\delta)^2 Y_f^2 A_i^2/2}<10.31.
$$
Even after adding the initial scalar rotational energy, at most $9/(4\pi^2 A_i^2)$, the launch energy is below 10.31. The potential cancels in the derivative
$$
 d[(E+10.31)/q^3]=q^{-3}(-S-6K-3D-3\cdot10.31)\,d\log q\le 9 q^{-4}\,d\log q .
$$
Therefore $U_0(a^2-1)^2\le(E+10.31)/q^3<20.62+9/4=22.87$. At a possible first exit $U_0(2\delta-\delta^2)^2>23$, a contradiction. This closes the bound on any monotone expansion, including intervals of fixed radius. At fixed $R_i$, reaching even $A=400$ requires additional work above $8\times10^9/R_i$. At that point $|D|<13$ by the same spinor bound with $A=400$, so the required input in initial radius units exceeds $\pi^2(400^2-A_i^2)^2/16-24$.

These tests concern the isolated scalar control. Another returning field could do work on it. A small modulus drift relative to the full journey may still be large compared with a narrowly tuned resonance.

## Work carried by the lower mode

Use the [frozen pole equation](transition_kernel.md) for a differentiable family of round caps,
$$
 3m f(y)+\alpha(3-y)=0,\qquad m=A^2/4,\qquad
 D_p=\alpha-3m f'(y)>\alpha .
$$
The same pole derivative that fixes the residue determines the mechanical response. Along the fiber law the total differential is
$$
 dy=\frac{2\alpha(y-3)}{D_p}(d\log v-2\,d\log R).
$$
For a single adiabatically carried quantum, above the vacuum and at fixed $v$, the proper energy and integrated pressure conjugate to $\log R$ satisfy
$$
 E_L=\frac{\sqrt y}{R},\qquad
 \Pi_L=-\partial_{\log R}E_L
 =E_L\left[1+2(1-3/y)\frac{\alpha}{D_p}\right].
$$
The response increases the positive expansion work beyond the pure redshift. A changing $v$ supplies its own work. Constant occupation here is a test of the branch, without any assumption about transfer probability. Rapid motion, other modes or interference require the full time-dependent work balance.

Let $u=\sqrt{y_L}$ at the earlier heavy match, $X_L=u(u+3)$ and $X_3=(M_hR_3)^2$ at the later free equality. Since $-4<d\log(y-3)/d\log R<0$,
$$
 3+(u^2-3)(X_L/X_3)^2<y_3<u^2,\qquad
 \left[\frac{E_L(R_3)}{E_L(R_L)}\right]^2
 =\frac{y_3(1+3/u)}{X_3}.
$$
The rational calculation covers $\sqrt3<u<\sqrt{8.8}$ by 640 cells of width $1/512$. In the lower bound it uses the increasing factors at the left endpoint, clipping $u^2-3$ below by zero, and $1+3/u$ at the right endpoint. The upper bound uses the maximum of $X_L/X_3$. For all three saved channels the quantum retains **between 66.8% and 99.2%** of its own proper energy. The rest is work on the geometry during this isolated adiabatic leg. This fraction measures energy, not population.

## Compare two routes to the same radius

Start at the earlier equality with either the heavy state or the neutral spectator and one longitudinal quantum. They begin at equal energy. Write $W_{\nu L},W_h$ for their respective work on the expansion if they remain on those free or isolated branches. At the later free equality $\Omega_3=E_h(R_3)R_3-3/2>3$, so
$$
 W_{\nu L}-W_h=E_h(R_3)-[3/2+\sqrt{y_3}]/R_3
 =\frac{\Omega_3-\sqrt{y_3}}{R_3}>0.0079\,M_h .
$$
This compares both routes in proper energy, including the spectator. The remaining on-shell field quantum alone falls short of the light pair energy. The shortfall equals the extra work already delivered to the expansion. A full transition could involve a superposition, off-shell exchange, incoming energy, a changing geometry or further states. It would have to account for that difference once. Compressing reversibly on the same isolated branch restores its energy. Population recovery also depends on phase and subsequent interactions.
