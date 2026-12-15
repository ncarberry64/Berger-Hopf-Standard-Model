# What comes back through the radial Higgs field?

The [paired state](paired_source.md) has zero net charge difference but a scalar source $2x$. That source initially pushes the radial field down. On the two [printed variations](../artifacts/systems/slice_path.json), the hidden radius change weakens this effect and the visible change strengthens it. These statements concern one term of the response with its own explicit assumptions.

## Source and preparation

Use the [intrinsic real radial branch](../theory/ae31_c2_intrinsic_m4_lepton_action.md) at a homogeneous stationary $v_0$, with $g=Y_f/\sqrt2>0$, $m=gv_0>0$, curvature $M_H^2\ge0$ and $V=2\pi^2R^3$. Let $h$ be the derivative of the radial field with respect to the amplitude multiplying the complementary occupation difference at zero amplitude. Take a free positive mode of momentum $p=3/(2R)$, Pauli vector $b=(x,y,z)$, and the complementary subtraction on the same spinor. The difference contributes twice the positive-mode expectation of $X$. Retain its radial forcing alone, with the reference sector held fixed.

$$
 (V\dot h)^{\cdot}+V M_H^2 h=-2g x,\qquad h(0)=\dot h(0)=0.
$$

An occupation amplitude already multiplies the source, so its change through $h$ enters that source at higher order. The comparison keeps proper time, couplings and scalar curvature fixed as the radius changes. It does not include gauge fields, a changing reference sector or metric backreaction.

Use elapsed proper time $0\le t\le L$ from interior nodes 1 through 369. The printed midpoint steps and continuous monotone fills between adjacent knots satisfy the same estimates. At jumps carry $h,V\dot h$ continuously. Assume $M_H L\le1$. This tests a short scalar phase without asserting its physical value.

## Bound the retarded response

Put $\alpha=m/E_i$, $\beta=p_i/E_i$, $\Delta=\log(R_f/R_i)$ and $d=2Lp_i\Delta$. The [unitary motion estimate](slice_bounds.md) gives $|x/\alpha-1|\le d$. Define $D=g\alpha/V_i$ and the integral operator

$$
 Ka(t)=\int_0^t\frac{ds}{V(s)}\int_0^s V(u)a(u)\,du,\qquad
 F(t)=2g\int_0^t\frac{ds}{V(s)}\int_0^s x(u)\,du.
$$

Then $w=-h=F-M_H^2Kw$. Up to a first possible zero after launch, $0\le w\le F$. Since $F$ increases and $V$ is nondecreasing, $Kw(t)\le t^2 F(t)/2$. This excludes such a zero. Set $q=(M_H L)^2/12$ and $a_0=(1-3\Delta)(1-d)$. The upper bound $F(t)\le D(1+d)t^2$, the inequality $K(t^2)\le t^4/12$ and the integrated field equation give

$$
 a_0-q(1+d)\le \frac{w(t)}{Dt^2}\le1+d,\qquad
 a_0-2q(1+d)\le\frac{\dot w(t)}{2Dt}\le1+d .
$$

Both lower bounds are positive on the supplied grid.

## Differentiate the same field equation

Let $r=\delta\log R$ and move the initial positive eigenstate with its momentum. From the [carried state](slice_bounds.md), $|\delta x|\le\alpha B$ with $B=|r_i|+2(1+d)\int|\delta p|dt$. Write $r_*=\max|r|$, $\Omega=\max r-\min r$, $C=B+3(1+d)r_*$. Differentiation under the integrals replaces $x(u)$ in $F$ by $\delta x(u)-3r(s)x(u)$ and multiplies the kernel of $K$ by $3[r(u)-r(s)]$. The latter term accounts for the varying volume in the propagation.

In the norm $\sup_{0<t\le L}|a(t)|/(Dt^2)$, the operator $M_H^2 K$ has norm at most $q$, $\|\delta F\|\le C$, and $M_H^2\|(\delta K)w\|\le3q(1+d)\Omega$. The differentiated equation thus bounds $\|\delta w-\delta F\|$ by $q[C+3(1+d)\Omega]/(1-q)$. Since $1-V_i/V(s)\le3\Delta$, the full estimate is

$$
 \left|\frac{\delta h(L)}{DL^2}-3\bar r\right|
 \le B+3(3\Delta+d)r_*+\frac{q[C+3(1+d)\Omega]}{1-q},\qquad
 \bar r=\frac{2}{L^2}\int_0^L t\,r(t)\,dt .
$$

The calculation encloses the weighted mean using each knot pair's minimum and maximum, with positive weights $(t_{j+1}^2-t_j^2)/L^2$. The normalization outside the derivative uses the unperturbed $D$.

| Direction | Bound on $\delta h/(DL^2)$ at $L$ |
|---|---:|
| Hidden | $[2.44388,9.86512]\times10^{-5}$ |
| Visible | $[-0.63421,-0.23766]$ |

## Return to a test particle

Take a recipient with $g_t>0$, $m_t=g_t v_0$, on the same positive momentum branch. Write $\alpha_t,\beta_t,E_{ti}$ for its initial ratios and energy. Perturb only its mass by $-f=g_t h$ with zero initial state change. Denote this separate derivative by $\partial_*$. The unperturbed recipient satisfies $|b-b_i|\le2\beta_t\Delta$ and $|y|\le2\alpha_t t(p_i-p_f)$. The rotating tangent equation gives $\|\partial_* b\|\le2\beta_t(1+2\Delta)\int_0^t f$. Integrate

$$
 \partial_*\dot y=2(p\partial_*x-m_t\partial_* z+fz),\qquad
 \partial_*\dot z=2(m_t\partial_* y-fy).
$$

The leading term is $4m_t\beta_t\int_0^t(t-s)f(s)ds$. Its error is at most that term times $2\Delta+E_{ti}t(1+2\Delta)$, plus $4\alpha_t(p_i-p_f)\int_0^t s f(s)ds$. Using the bounds on $w$ above gives, for $0<m_t/p_i\le1000$,

$$
 0.71246\le\frac{\partial_* z(t)}{m_t\beta_t g_t D t^4/3}\le1.22274 .
$$

The energy change is negative because $-\int x\,df+\int\partial_*z\,dp<0$ with $x>0$, increasing $f$ and nonincreasing $p$. The result is per recipient leg. If the recipient is the emitting pair, the change of its per-pair response must be multiplied by its occupation amplitude in the total source. It contributes at second order there. The signs need not survive additional returning fields.

[Code](../src/bhsm/systems/radial_bounds.py) · [Matrix exponential and constant-background checks](../tests/test_systems_radial_bounds.py). These are bounds on supplied profiles with stated interpolation hypotheses. They do not bound archive errors or select a vacuum, a physical scalar phase or the total coupled solution.
