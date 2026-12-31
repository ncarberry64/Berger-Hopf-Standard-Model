# Can the buildup end at a finite time?

[Study](BHSM_EQUILIBRIUM.md) · [Saved moving release](BHSM_MOVING_LEVELS.md) · [Equations](preparation_dynamics.md) · [Checks](../tests/test_systems_equilibrium_limit.py) · [Calculation](../src/bhsm/systems/equilibrium_limit.py)

**The closed optical release approaches a set of dynamically balanced motions. It cannot switch into exact zero mixing at a finite time.** A lasting charge pattern can form earlier while the surrounding flow still settles. Determining whether it does requires a separate persistence test.

Here balance means that the full retained system keeps its live energy while internal work can reverse, pressure can oscillate and the material can rotate. This is the strict lossless interpretation of equilibrium. A definition based on stable local observables during continuing redistribution permits a wider range of motions. Neither definition by itself identifies a physical electron.

Use continuous flight age, $T=2\pi$, winding five, radial order ten, angular degree seven, two angular flows, one material layer, four tensor modes and the raw charged and Maxwell pressure. Keep the [matched inventories](cycle_beat.md), conserved transparent orbit means and zero diagonal ray means. There is no external work. Scattering has $\epsilon=1/4$ and $q=1-2\epsilon=1/2$. The estimates below rely on the [checked energy barrier](exchange_budget.md#prevent-a-false-escape-to-large-fields) at these orders. They concern compatible finite-energy ray distributions, with the characteristic and work laws. The redundant spline restart coordinates can have [consistency errors](motion_memory.md).

## A finite test of exact balance

For a full state $Y$ at time $t$, write $H$ for live energy, $g=h_1(T)-Uv$ for the first angular mismatch and $g_s=(h_s+K^Ta)_\mathrm{shear}(T)$ for the incident shear mismatch in the [transport equations](preparation_dynamics.md#check-energy-and-memory-on-the-way-forward). Here $a$ is scaled strain, $v$ is the material velocity relative to the angular chart and $U$ maps its coefficients to the face. For any duration $b>T$ define
$$
 D_b(Y(t))=H(t)-H(t+b)
 =\frac{2\epsilon(1-\epsilon)}{T}\int_t^{t+b}
      \big(\|g(s)\|_\nu^2+\|g_s(s)\|_\nu^2\big)\,ds .
$$
Let $\mathcal Z$ be the set of states on complete two-sided bounded motions with both mismatches zero almost everywhere. Take the rigid angle modulo its drift, and stay on the low-field side of the energy barrier. Then
$$
 \boxed{D_b(Y)=0\quad\Longleftrightarrow\quad Y\in\mathcal Z.}
$$
The strict inequality $b>T$ matters in this proof. Two consecutive flights give a convenient test. No equality of the charged column at the two endpoints is imposed.

**1. Continue without a jump.** On any interval of zero loss both mismatches vanish almost everywhere. Every transported sky then crosses continuously and the material impulse is zero. As an auxiliary calculation, transmit every ray unchanged at its cut, starting from the same data at an interior time of the interval. This agrees with the zero-loss segment. Its live energy is constant for either direction of mathematical continuation. The unit column and the saved inventories are preserved. The [energy squares](organize_flow.md#what-the-environment-can-restore) bound all coordinates except rigid position and prevent the Maxwell radius from reaching nine at $H<20$. Hence this auxiliary trajectory extends in both directions for the states in question.

With continuous transmission, projecting each age equation onto the finitely many sine, cosine and constant columns of its symbol closes exactly. Age differentiation maps those columns into their span, and the boundary terms cancel. The moments obey linear rotation equations driven by the fields. Together with the charged column, Maxwell amplitudes, material and strain variables they form a finite real analytic system. In particular its fields and velocities are real analytic in time even when the full transmitted sky has a rough translating part.

**2. Remove the unknown translated traces.** Along this auxiliary solution use the [angular](organize_flow.md#what-a-repeating-flow-must-do) and [shear](cycle_shear.md#what-the-cut-can-detect) characteristic identities with transmission multiplier one. For flight age $r$ and angular field $w_1$,
$$
 \begin{aligned}
 g(t)-g(t-T)&=U(v(t-T)-v(t))-
        \int_0^T k'(r)^T w_1(t-T+r)\,dr,\\
 g_s(t)-g_s(t-T)&=\int_0^T K_s(r)^T\dot a_s(t-T+r)\,dr .
 \end{aligned}
$$
Both right sides are analytic in time in a finite face span. The translated rough parts cancel on the left. When $b>T$, the right sides vanish on the overlap of the zero-loss interval with its shift by $T$, an open interval of positive length. Analyticity forces both to vanish identically. Thus both traces are $T$-periodic almost everywhere, and they already vanish on a full flight. This proves that the auxiliary solution is lossless for all times. It also satisfies the original scattering and impulse laws everywhere.

**3. Check that a different past cannot feed this state.** The original scattering is invertible at the saved multiplier. If the outgoing first intensity is $o$, the incoming value is $Uv+(o-Uv)/q$. For transported shear the inverse divides the outgoing value by $q$. On any interval shorter than a flight, tracing backward from a terminal sky determines departures in terms of that terminal sky and the integrals of the finite fields between departure and terminal time. Substitution into these inverse relations and the finite equations gives a backward integral equation with local uniqueness. Indeed differences of departures for fixed terminal sky are bounded by a constant times the current finite differences and their backward integral. The finite equations are locally Lipschitz in the bounded coordinates with linear trace terms. Integrating and applying the integral inequality gives zero difference on a sufficiently short interval. Reconstruct the skies by characteristics and iterate. The same argument forward uses incoming data from the initial sky. For finite-energy data the free trace is locally square integrable and these comparisons hold almost everywhere.

Consequently any original trajectory through the segment agrees with that complete lossless motion throughout its history. The converse follows from the work law. This uniqueness argument requires $q\ne0$ and asserts no physical reversal of time. Dividing by $q$ amplifies errors and is unsuitable as a long-time numerical reconstruction.

## Why the matched release is outside this set

Initially the first sky is rigid and matched to the layer, and the strain, strain rates and tensor sky vanish. Thus $g(0)=g_s(0)=0$, $\dot v(0)=0$. Along the first incident characteristics,
$$
 g'(0^+)=-k'(0)^Tw_1(0),\qquad
 g_s''(0^+)=-\sqrt\gamma K_s(0)^TP_s(0).
$$
The shear trace starts with zero first derivative. The first angular derivative cannot vanish for this launch. To see that directly, the [neutral radial column](../src/bhsm/systems/loop_launch.py) has density $2772y^5(1-y)^5$, opposite real component signs, $\mathbb E y=1/2$ and $\mathbb E[y(1-y)]=3/13$. Substituting the degree-one [rotation vertex](../src/bhsm/systems/directional_vertices.py) gives
$$
 J_1/\sqrt2=2\mathbb E[18y-23/2-3y(1-y)]=-83/13 .
$$
The material projection is $C_{01}=-2/5$ and the coefficient of rigid relative velocity obeys $Iv_0\sqrt Z=-5/9$. Since the rigid ray moment has zero projection on this row and $A_1=1$,
$$
 \sqrt Z\, w_{1,1}(0)=-83/13+2/9=-721/117 .
$$
For the combined angular polynomial $F(y)=\sum_j w_{1,j}(0)K_j(y)$ in the [layer basis](preparation_skin.md), integrating over the face directions gives
$$
 \|g'(0^+)\|_\nu^2=\tfrac13\int_0^1 y^2(1-y) F'(y)^2\,d\sqrt y .
$$
The degree-one coefficient and the linear independence of the profiles with the constant make $F$ nonconstant. The norm is about 0.073878. The separately checked shear acceleration norm is 0.304737. The leading angular and shear **integrated** losses for small positive $t$ are respectively $0.000108582\,t^3$ and $0.000277123\,t^5$ in optical units. The initial live energy 13.033769 lies below the radius-nine barrier of 20.409715. These launch checks require no time stepping.

It follows that the ideal matched trajectory has strictly positive loss over **every** interval longer than one flight. A first permanent zero-loss time would contradict this result. As a numerical cross-check, the [saved history](../artifacts/systems/motion_history.json) has 431 overlapping pairs of whole trips from 433 through 864. The smallest total loss is 0.001130766 on trips 799–800. Trips 863–864 lost 0.002303798. These data alone could not exclude a later exact switch.

## Approach to the full set of balanced motions

Use the product of Euclidean norms of the finite coordinates and the bulk $L^2$ sky norms, omitting the cyclic rigid angle and the cumulative work counters. On any global continuation under the bounds above, the positive orbit has compact closure in this topology. The following steps explain why the infinite age histories do not invalidate that claim.

* The [finite-loss argument](exchange_limit.md#the-energy-bound-supplies-the-required-regularity) bounds the finite coordinates, puts $g,g_s$ in $L^2$ in time and face measure, and gives uniform continuity of $w_1,v,a$. Their translates on the most recent flight therefore have uniformly convergent subsequences.
* For the interacting first sky the characteristic at age $r$ is
$$
 h_1(r,t)=Uv(t-r)+qg(t-r)-\int_0^r k'(s)^Tw_1(t-r+s)\,ds .
$$
  The $qg$ term tends to zero in bulk norm as $t\to\infty$, and the other terms converge on the selected subsequence. The same argument applies to shear with departure $qg_s(t-r)-K_s(0)^Ta_s(t-r)$ and driver $-K_s'(s)^Ta_s(t-r+s)$.
* The second angular sky and diagonal tensor sky transmit. The free age translation of each fixed initial sky is a continuous periodic curve in bulk norm. The added response to the finite fields lies in the finite-dimensional span of all age translates of the symbol derivatives, since the symbols are trigonometric polynomials with fixed face columns. This added part is bounded by the total sky bound and the initial norm. Both parts have compact closure. They can retain oscillations indefinitely.

Continuous dependence over any fixed duration follows from the same forward integral comparison as in step 3. For varying initial skies the extra free trace term has time $L^2$ norm over one flight bounded by $\sqrt T$ times the initial bulk norm difference. Its integral is controlled by Cauchy–Schwarz. Finite moment and field differences and the new sky differences then tend to zero together. This gives continuity of $D_b$ using live energy at the two endpoints.

Write $\Omega$ for the cluster states along times tending to infinity. It is nonempty and compact. Since live energy decreases to a finite limit, $D_{2T}\to0$. Every cluster state therefore lies in $\mathcal Z$ and has the same limiting live energy. If the distance from the evolution to $\Omega$ did not tend to zero, compactness would supply a subsequential limit a positive distance from $\Omega$, which is impossible. Thus
$$
 \operatorname{dist}(Y(t),\mathcal Z)\le\operatorname{dist}(Y(t),\Omega)\longrightarrow0 .
$$
This result gives neither a rate nor a preference for one periodic solution. On the compact closure, excluding a fixed open neighborhood of $\mathcal Z$ leaves a compact set on which $D_{2T}$ has a strictly positive minimum if that set is nonempty. Small loss can therefore certify closeness along this orbit **if** that minimum is independently known. A small observed loss alone does not give the distance.

## What persists and when it counts as formation

On complete motions in $\mathcal Z$ the flight identities force the contacting field, relative material velocities and two shear strains to repeat each flight. See the [column independence proof](organize_flow.md#what-a-repeating-flow-must-do) and [shear proof](cycle_shear.md#what-the-cut-can-detect). The nonrigid displacements also repeat because $\dot v_l=-\Lambda_l^2 x_l$ for $l\ge1$, and their means vanish. Rigid relative velocity is constant and rigid position can advance. In particular $\dot x=v+C w_1$ makes the mean nonrigid relative velocity cancel $C[w_1]$ on those rows. It need not vanish. The contacting sky and shear sky are fixed by their departures, so the angular source and both shear pressures repeat. The [mean pressure law](recurrence_pressure.md#mean-force-balance-including-the-passing-rays) applies to all four modes over long windows with bounded endpoints. It allows continued diagonal motion. The argument does not show that the second angular sky, diagonal pressure or charged column repeats. A common phase need not stop. No static support for the underlying material is derived here.

For the broader question of persistent observables, let $p_0(Y)$ denote the +6.5 population. Compactness gives
$$
 \liminf_{t\to\infty}p_0(Y(t))=\min_{Y\in\Omega}p_0(Y).
$$
If the right side exceeds 0.625 and the late energy is within the [moving bound](motion_speed.md), a finite time exists after which the sufficient condition for charge separation and continued motion holds permanently. The mean differential is then protected too. Equivalently for this strict-margin test, there must exist a positive margin above 0.625 holding on an entire future tail. The [signed energy budget](motion_path.md#what-falling-energy-can-protect) provides one way to try to show that. Protecting the actual charge could require less. A single threshold crossing gives no final entrance time, and the threshold itself is a sufficient mathematical estimate rather than a physical definition of encapsulation.

The distinction is important for BHSM. Exact balance is approached without a finite switch in these equations. Stable observables during the buildup, or a physical change of field contact that alters the equations, are different possibilities. The reflected pair and winding are already present in the launch. Proving their emergence from a seed, proving stability under disturbances and identifying a physical electron remain separate tasks.
