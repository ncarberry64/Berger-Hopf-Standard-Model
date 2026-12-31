# Which charged modes couple to the first transition?

[Transitions](BHSM_TRANSITIONS.md) · [First finite levels](weak_levels.md) · [Current convention](weak_matching.md) · [Calculation](../src/bhsm/systems/transition_kernel.py) · [Tests](../tests/test_systems_transition_kernel.py)

**The two nonzero spin channels probe different fields.** One exchanges a longitudinal field through the depth of the parent. The other retains the contact matrix element because its two circulating currents have opposite curl. On the reflected, weighted round cap the first exchange is suppressed at all three stored three-body resonances. The same calculation locates a longitudinal mode below these transfer frequencies.

This is a conditional linear response on a frozen round geometry. We use the [AE3 parent Maxwell term](../theory/ae3_c2_lorentzian_gauge_ghost_hessian.md), the [AE3.1 intrinsic doublet](../theory/ae31_c2_intrinsic_m4_lepton_action.md) and the [charged generators](../theory/ae31_c2_coexact_su2l_charged_current.md). The two identical caps share one connection trace and one localized Higgs term. We hold the real scalar amplitude and radius fixed, use unitary gauge for the broken charged directions and assume zero background gauge field. The response is stationary and lossless. The calculation omits other insertions in the charged two-point equation. It has no fitted field strength or physical width.

## Find the current before choosing a propagator

Use dimensionless proper time $\tau=t/R$, angular measure $d\mu=d\Omega/(2\pi^2)$, signature $(+---)$ and unit spin columns. Each physical spinor has an additional factor $V^{-1/2}$ with $V=2\pi^2R^3$. For spatial signs $s_a,s_b$ the left current has components
$$
 f=a^\dagger b,\qquad j_i=-a^\dagger\sigma_i b,\qquad
 \nabla_i f=-i(s_b-s_a)j_i/2
$$
in unit-sphere coordinates by the [Killing spinor equation](slice_current.md). For $(-,+)$ it follows that $j=i\nabla f$ and $\Delta f=-3f$. The scalar is a matrix element of the defining $SU(2)$ representation, with $\int |f|^2d\mu=1/2$ per unit spin pair. For equal signs $s$, $f$ is constant, the vector has curl $2s$, and $\int |j|^2d\mu=2-|f|^2$ by Pauli completeness.

In a decay, the first bilinear has signs $(-,s_h)$ and phase $e^{-i\Omega\tau}$. The second has signs $(s_l,+)$ and phase $e^{i\Omega\tau}$. At the saved first equality, writing $r=M_l^2/M_h^2$, we have
$$
 \Omega=E_hR-3/2=E_lR+3/2=3(1+r)/(1-r),\qquad y=\Omega^2.
$$
All three transfers satisfy $9<y<9.14$. The angular assignments have direct consequences.

* For $(s_h,s_l)=(+,-)$ both currents are degree-one scalar densities and gradients. The vector piece cannot be treated as an independently normalized transverse field. Even the two current divergences differ, since their time phases have opposite signs.
* For $(-,+)$ the densities are constant. The vectors have curl $-2$ and $+2$. Their integrated pairing vanishes for a response preserving the two curl spaces. For nonzero frequency a spatially constant temporal trace is pure gauge in the bulk and costs only the intrinsic Higgs term.
* For $(+,+)$ or $(-,-)$ the angular sectors at opposite ends of the exchange are orthogonal. The zero matrix elements survive.

The saved squared matrix elements already include both chiral weights. The factors derived below act on the amplitudes and must be **squared** when applied to those entries. They introduce no extra degeneracy.

## Project the inverse onto the two currents

Write $m=(vR)^2/4$ for the Higgs entry in the conformal action, $g=1/m$, and $\alpha=2 z R K_{F5}$ with $z=\operatorname{Tr}_{16}T_1^2=\operatorname{Tr}_{16}T_2^2=2$. This trace is for the [one parent bundle](retarded_caps.md), with two caps supplying the factor two. The full angular measure is used in the action. The [reflection](../theory/ae3_c2_two_sided_calderon_reflection_no_go.md) makes the two outward boundary variations add. The intrinsic term occurs once. No absolute value for the positive $\alpha$ is assigned.

For frequency $+\Omega$ in the convention $e^{-i\Omega\tau}$, use time and contravariant vector coordinates along a unit normalized degree-one scalar and its normalized gradient. Gauge invariance before the Higgs insertion leaves only the electric combination $e=(\sqrt3,-i\Omega)$. It annihilates the pure gauge direction $(-i\Omega,-\sqrt3)^T$. The two entries of the current couple with opposite metric signs. Let $L(y)$ be the electric coefficient per unit parent strength and $N(y)$ the transverse boundary stiffness computed below. The signed quadratic block divided by $m$ and the positive-static-sign transverse inverse divided by $m$ are
$$
 A=\operatorname{diag}(1,-1)+h\,e^\dagger e,\qquad h=g\alpha L(y),
 \qquad T=1+g\alpha N(y).
$$
The two columns in this frequency convention are $b_h=(1,-i\sqrt3)^T$ and $b_l=(1,i\sqrt3)^T$. The latter is conjugated to put the second bilinear at the same frequency. After removing the scalar overlap, the three signed matrix elements of $(b_h,b_l)^\dagger A^{-1}(b_h,b_l)$ are
$$
 D=1+(3-y)h,\qquad
 B_{hh}=\frac{-2-h(\Omega+3)^2}{D},\quad
 B_{ll}=\frac{-2-h(\Omega-3)^2}{D},\quad
 B_{hl}=\frac{4+h(9-y)}{D}.
$$
For the cross element restore $\int f_h f_l\,d\mu$ and the two charged left amplitudes. The common coefficient in the conformal interaction is $1/(2m\,2\pi^2)=R(2/v^2)/V$ in magnitude. A self element instead carries the squared left amplitude and $\int|f|^2 d\mu=1/2$. These are projections onto the specified currents. They are not full scattering amplitudes.

The constant-density and transverse sector gives self elements $1-1/T$ for aligned spins and $-2/T$ for orthogonal spins. The opposite-curl cross element is the constant density product alone. These formulas require nonsingular inverses. At $T=0$ a free transverse mode has to be included even when its direct cross contraction vanishes.

The signed normalized responses $H=B_{hh}/(-2)$, $J=B_{ll}/(-2)$ and $F=B_{hl}/4$ obey
$$
 (H-1)(J-1)=4(F-1)^2,\qquad
 h=\frac{F-1}{F(y-3)+(9-y)/4}.
$$
Thus a signed cross element and the aligned self element recover $h,T$ at the stored transfers. Check all the remaining entries and the common parent condition $hN=(T-1)L$. Unsigned rates alone are insufficient. If a local electric kinetic coefficient were simply positive, $h>0$ would **increase** the cross amplitude below its pole at $D=0$. The cap must be evaluated at the actual frequency before making this inference.

## Compute the longitudinal boundary response

On $0<\rho\le b=\pi/2$ take the frozen metric $R^2(d\tau^2-d\rho^2-s^2d\Omega_3^2)$, $s=\sin\rho$, $c=\cos\rho$, and
$$
 t_*=\rho-sc,\quad W=4(t_*/\pi)(1-t_*/\pi),\quad p=Ws^3,\quad w=Ws .
$$
Here $W$ is the retained radial weight of the [frozen symbol test](../theory/ae3_c2_photon_symbol_audit.md). In the bulk scalar sector choose a gauge with zero tangential gradient potential. This is a change of bulk variables to compute the gauge-invariant electric kernel. The intrinsic Higgs matrix still acts on the original wall coordinates. Let $u$ be the resulting temporal coefficient and $a$ the covariant radial coefficient. Their form per unit parent factor, suppressing the common half, is
$$
 \int_0^b \left[p|u'+i\Omega a|^2+3w(|u|^2-|a|^2)\right]d\rho.
$$
With $\Pi=p(u'+i\Omega a)$ the two Euler equations give $a=-i\Omega\Pi/(3w)$ and $\Pi'=3wu$. Writing $z_1=\Pi/(Ws^2)$,
$$
 s u'=(1-y s^2/3)z_1,\qquad s z_1'=3u-(d+2c)z_1,\qquad d=sW'/W .
$$
There is no division by $3-y s^2$ at the interior turning point. The on-shell boundary term is $\bar u(b)\Pi(b)$. The boundary electric amplitude in this gauge is $\sqrt3\,u(b)$, so $L(y)=\Pi(b)/(3u(b))$. The transverse coefficient is $N(y)=U'(b)/U(b)$ from $(w U')'=(4/s^2-y)w U$ at the retained squared curl four.

Use the regular branch in the weighted finite-energy domain. Near zero, $W$ vanishes cubically and $u\sim\rho^\beta$ with $\beta(\beta+5)=3$, $\beta>0$. The other exponent has divergent weighted energy. For the transverse mode $U\sim\rho$. The longitudinal derivative can be unbounded at the pole. Smooth unweighted local fields would impose a stronger condition. This computation does not establish such smoothness or solve the separate material and metric junction equations.

## Control the signs and locate the resonance

Put $f_0=u/z_1$ and $Z=sU'/U$. Then
$$
 s f_0'=1-y s^2/3+(d+2c-3f_0)f_0,\qquad
 s Z'=4-y s^2-(d+Z)Z.
$$
The initial limits are $(5+\sqrt{37})/6$ and $1$. Up to $\pi/16<0.2$, $2.9<d\le3$ follows from $t_*=\int_0^\rho 2\sin^2 x\,dx$, $\sin\rho\ge\rho-\rho^3/6$ and concavity of sine. In particular $2s^3/t_*\le3$ and the factor $(\pi-2t_*)/(\pi-t_*)$ is at least $1-2t_*/\pi$. The two vector fields point inward on $[1.5,2]$ and $[0.9,1.1]$ respectively for $0\le y\le9.14$.

The [interval calculation](../src/bhsm/systems/transition_kernel.py) continues lower and upper endpoints with outward-rounded balls. For each cell of length $\Delta$ and endpoint $x$ it chooses $r=2\sup|\Delta F(\text{cell},x)|+2\Delta$, then requires $\sup|\Delta F(\text{cell},[x-r,x+r])|<r$. The solution stays inside the trial interval and the integral of the derivative is enclosed by that last interval evaluation times $\Delta$. Both scalar equations decrease in $y$ and solutions preserve ordering in their initial data. At 4096 and 8192 subdivisions of the half cap the entire interval $9\le y\le9.14$ gives
$$
 -8<L(y)=1/[3f_0(b)]<-4.7,\qquad -4.05<N(y)=Z(b)<-3.69 .
$$
The undivided linear equations provide an independent numerical check. Changing the starting cutoff from $10^{-3}$ to $10^{-4}$ and maximum step from $0.025$ to $0.01$ changes each value below by less than $10^{-8}$ relatively. The wider interval bounds supply the sign proof.

| First resonance | $\Omega$ | $L$ | $N$ |
|---|---:|---:|---:|
| Muon to electron | 3.000147 | −7.42345 | −3.73267 |
| Tau to electron | 3.000001 | −7.44658 | −3.73099 |
| Tau to muon | 3.021732 | −5.06615 | −3.99238 |

For lower nonnegative $y$ the same scalar comparison keeps both ratios finite, bounded below by their solutions at $9.14$ and above by the common barrier $2$. The wall ratio $f(y)=f_0(b;y)$ decreases strictly because its differentiated equation has forcing $-s^2/3$ in $s\partial_\rho\partial_y f_0$, zero limiting data and a bounded regular solution. Indeed the coefficient of $\partial_y f_0$ tends to $-\sqrt{37}$, so the growing homogeneous solution at the pole is excluded. The interval checks give $f(3)>0$, $f(8.6)>0$ and $f(8.8)<0$. There is one longitudinal Dirichlet zero of the regular potential at $y_D\in(8.6,8.8)$.

For the charged trace, clear the boundary denominator before locating a mode. At fixed $m,\alpha>0$ the equation is
$$
 S(y)=3m f(y)+\alpha(3-y)=0 .
$$
It has a unique root $3<y_L<y_D$ and no nonnegative root below three. The bulk Dirichlet zero by itself is not a charged pole. At $y_L$ the signed heavy projection has positive residue in $y$,
$$
 \operatorname{Res}_{y_L} B_{hh}
 =\frac{3\alpha(\sqrt{y_L}+1)^2}{\alpha-3m f'(y_L)}.
$$
This follows by multiplying numerator and denominator by $3mf$. The light numerator uses $(\sqrt{y_L}-1)^2$. A positive-frequency residue in $\Omega$ includes the additional divisor $2\sqrt{y_L}$. These results concern a restricted lossless mode on the stated cap, with no physical mass assignment.

## What changes in the first transition?

At the saved three-body equalities let $c_*=g(y-9)/4$ and $d_*=g(y-3)$. Both are positive and $d_*>c_*$. Then
$$
 F=\frac{1-c_*\alpha L}{1-d_*\alpha L},\qquad
 \frac{3r}{2(1+4r+r^2)}=\frac{c_*}{d_*}<F<1.
$$
For the $+,-$ combination multiply the saved squared contact entry by $F^2$. For $-,+$ the multiplier remains one. The two zeros stay zero. These statements exclude the transverse singularity at $\alpha=-1/(gN)$. Reversing the process conjugates the same matrix element on this stationary domain. The negative finite-frequency boundary coefficient is compatible with a positive static action and a lower intervening mode. A zero-frequency normalization alone cannot test the sign here.

A moving or absorptive environment needs an actual causal history kernel, mode preparation, junction balance and the charged source normalization on that domain. The frozen pole, the conditional contact comparisons and the singularity of a boundary quotient each answer different questions. None yields a physical lifetime.
