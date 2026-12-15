# How much of the particle response does the gauge channel see?

[Four physical questions](BHSM_ENVIRONMENT.md) · [Saved gauge calculation](../artifacts/action_extension/BHSM_AE4_CURRENT_C2_AFFINE72_GAUGE_CALDERON_FIRST_JET.json) · [Saved particle calculation](../artifacts/action_extension/BHSM_AE4_CURRENT_C2_AFFINE72_PARTICLE_FIBER_CALDERON.json) · [Comparison](../src/bhsm/systems/carrier_response.py)

## Compare like with like

Both records use the same 371 nodes, 370 intervals, 72 affine directions, proper duration $T=0.00014769525610799176$, spectral parameter $z=-1$ and zero endpoint trace in the finite Friedrichs comparison. The particle record pins the gauge file. All ten shared input hashes agree. The gauge block is the coexact scalar reduction. The two particle blocks use the lowest spatial product Dirac level with opposite chiralities. Its nine existing attachments retain the separate internal labels for charged leptons and up and down quarks.

This comparison uses only the saved first variations. The records explicitly withhold a nonlinear transfer. The [1,222-interval terminal study](BHSM_SHARED_RESPONSE.md) concerns a different domain. No end load, history or derivative is transferred between them.

## Forecast before comparing the rows

Set $W=3/(2R)$, $r=9/16$, and use proper time $t$ pointing toward the terminal end. Write $G$ for the gauge entry, $M_\pm$ for the chiral entries, $m=(M_++M_-)/2$ and $q=(M_--M_+)/2$. All entries below use the remaining interval from $t$ to $T$. With constant $R$, the [segment map](../src/bhsm/interface/aether_forward_c2_weyl_riccati.py) at $t=0$ gives

$$
G=k_g\coth(k_g T),\qquad M_\pm=k_d\coth(k_d T)\mp W,\qquad
k_g^2=4/R^2-z,\quad k_d^2=W^2-z.
$$

Since $k\coth(kT)=1/T+k^2T/3-k^4T^3/45+O(T^5)$, at fixed duration the leading derivative in $\log R$ of the average is $r$ times the gauge derivative. The factor is the ratio $(3/2)^2/4$, determined before inspecting the rows. Both values also have a large common free term. Its leading duration derivative is $-1/T^2$.

## What survives on a varying profile

For real bounded positive piecewise constant inverse radius and $z<0$, let $Z=\sqrt{-z}\coth(\sqrt{-z}(T-t))$ and $A=rG+(1-r)Z$. Infinitesimal backward transport in the segment map gives the following forward derivatives on each open segment.

$$
G'=G^2+z-4/R^2,\quad Z'=Z^2+z,\quad
m'=m^2+z-W^2+(q-W)^2,\quad q'=2m(q-W).
$$

The returned conormal values are continuous across interfaces. The equation for $m-A$ has linear coefficient $m+A$. Its terminal difference tends to zero on the final segment. Integrating backward gives the exact correction

$$
m(0)-A(0)=
\int_0^T e^{-\int_0^t(m+A)\,ds}
\left[r(1-r)(G-Z)^2-(q-W)^2\right]\,dt .
$$

Finite duration and variation of the profile compete. This identity explains why a discrepancy in the average need not have either sign. In particular, the average derivative need not obey an exact proportion. The displayed center values give $m(0)-A(0)$ around $6\times10^{-13}$ using the printed $T$. At that size even the difference between a summed segment duration and the printed total matters. We draw no sign conclusion from this subtraction.

For a short path keeping the normalized profile $W(v)$ fixed, set $v=t/T$ and $d=1-v$. On a finite fixed partition, the first two terms in the segment expansion give $m,A=1/(Td)+O(Td)$ and

$$
q=\mathcal B W+O(T^2),\qquad
(\mathcal B W)(v)=2d^{-2}\int_v^1(1-s)W(s)\,ds .
$$

Indeed the leading equation is $(d^2q)'_v=-2dW$. Substitution in the exact correction gives $-T\int_0^1 d^2(W-\mathcal B W)^2\,dv+O(T^3)$. Its leading first variation vanishes on a constant profile. Two equal intervals with $1/R=1,2$ instead give $-9T/64+O(T^3)$. The [short-path tests](../tests/test_systems_carrier_response.py) evaluate these examples independently through the segment map and vary the second radius. This prevents treating the short constant result as a law for all shapes.

A different inequality does hold on all these profiles. Normalize $u(0)=1,u(T)=0$. The two Dirac values minimize

$$
 J_\pm[u]=\int_0^T\big((u'\pm Wu)^2-z u^2\big)\,dt
$$

with the stated boundary data. Integration by parts at the minimum gives precisely the initial conormal value. For the gauge minimizer $u_g$, the gauge functional replaces the square by $(u')^2+4u^2/R^2$. Thus

$$
G-m=(4-9/4)\int_0^T u_g^2/R^2\,dt+
\tfrac12\sum_{\pm}J_\pm[u_g-u_\pm]>0 .
$$

The last terms use zero boundary variations and stationarity. The archived center gap is $0.0000870376245$ on the printed values. A positive value gap by itself imposes no ordering of the derivative rows.

## Test all directions together

The saved [gauge](../src/bhsm/interface/ae4_current_c2_affine72_gauge_calderon_first_jet.py) and [particle](../src/bhsm/interface/ae4_current_c2_affine72_particle_fiber_calderon.py) calculations split each derivative into radius and duration terms. Each segment duration changes by its normalized width times the common duration change. Thus the analytic duration rows are parallel. Let $t_0$ be the printed gauge duration row and $P$ the Euclidean projector perpendicular to $t_0$ in the archived coordinates. Apply $P$ to each row to form $g,p_+,p_-$. Use $e=(p_++p_-)/2$, $o=(p_+-p_-)/2$.

| Quantity | Saved radius pieces | Already summed rows |
|---|---:|---:|
| Gauge norm | $5.7822042\times10^{-5}$ | $5.7822037\times10^{-5}$ |
| Average norm | $3.2524899\times10^{-5}$ | $3.2524898\times10^{-5}$ |
| Half-difference norm | $0.2190942350$ | $0.2190942350$ |
| Norm of $e-rg$ | $1.62330\times10^{-13}$ | $1.05852\times10^{-10}$ |
| Discrepancy divided by average norm | $4.991\times10^{-9}$ | $3.2545\times10^{-6}$ |
| Largest absolute half-difference for a unit direction with zero gauge and timing changes | $6.18093\times10^{-6}$ | $6.20222\times10^{-6}$ |

Each raw summed row has norm about $358{,}389$. After projection the two particle duration pieces retain norms about $1.4\times10^{-10}$. Even the stored addition of the two pieces has defects near $2\times10^{-11}$. This is why we report both comparisons. The norm of $e-rg$ bounds the **absolute** error for any unit perturbation orthogonal to $t_0$. A relative bound for each direction would fail near a zero. A change of parameter units would change these Euclidean norms.

## A direction the gauge reading misses

Construct $w=o-g(o\cdot g)/(g\cdot g)$. Then $w\cdot t_0=w\cdot g=0$ and $o\cdot w=w\cdot w>0$. On the restricted unit sphere the maximum absolute response equals $\|w\|$, attained along $\pm w/\|w\|$. The [code](../src/bhsm/systems/carrier_response.py) returns the rational vector from `project` and checks the identities exactly on both sets of printed decimals. Their unit witnesses have cosine above $0.99994$. The split witness applied to the full rows gives a gauge change around $5.53\times10^{-12}$ and a half-difference around $6.18\times10^{-6}$.

These are tests of archived derivatives. Decimal intervals bound the arithmetic on those records. Trajectory, interpolation and physical state errors are outside them. At that resolution a single scalar reading cannot specify both channels. The next useful calculation would carry this direction through the internal operators, normalization and physical source derivatives, retaining both chiralities. A common fractional multiplier cancels in family ratios. Neither the gauge boundary value nor the chiral difference is a measured magnetic moment.
