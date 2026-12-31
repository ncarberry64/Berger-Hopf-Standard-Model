# What would the surroundings have to carry to keep the winding?

[Redistribution study](BHSM_REDISTRIBUTION.md) · [Small-current obstruction](redistribution_contraction.md) · [Calculation](../src/bhsm/systems/redistribution_current.py) · [Independent evolution](../tests/test_systems_redistribution_current.py)

**There is a conditional one-period example with electric contact, magnetic response and winding −1 everywhere throughout the motion.** It is an inverse test. Prescribe a returning electromagnetic field, evolve the four legs and the neutral sector, then subtract the current they actually provide. This identifies the extra current that Maxwell's equations would require. It is much larger than the four legs can carry and leaves a charge displacement in the surroundings. BHSM has yet to provide such a material response. No new source is added to the reference action.

## Demand a field return without changing the initial state

Use [the saved preparation](cycle_rank.md) with $|s|\le\mu_0/30$, its same positive and negative legs and the [responding neutral difference and scalar](redistribution_neutral.md). Keep the prescribed breathing comparison $r=1+\epsilon\sin^2\pi\tau$, $0\le\epsilon\le1/128$. The unit interval is a complete period of this radius. Work in the same temporal gauge and scalar-aligned frame. Denote the first scalar harmonic by $t=-w_3$, $g=\nabla t$, $h=v-g/3$, with $\operatorname{curl}h=-3h$. These vectors are orthogonal in spatial mean, with squared norms $3/4$ and $2/3$.

Let $d$ be the saved initial signed charge dipole, $\lambda=1/(32\pi^2)$, $c=4\lambda d/3$. To test the dependence on the speed of field reversal, expand a returning potential in sine harmonics of the prescribed period. Use one longitudinal harmonic and the simplest two transverse harmonics with zero initial transverse derivative,
$$
 A=\frac c\Omega\left[\sin(\Omega\tau)g+
 b(\sin(\Omega\tau)-\tfrac12\sin(2\Omega\tau))h\right],
 \quad \Omega=2\pi n,\quad |b|\le1/2 .
$$
This is a family of output tests. Neither $n$ nor $b$ is a physical coefficient inferred from observations. Let $D=-A'$ and $B=\operatorname{curl}A$. At both endpoints $A=B=0$, $D=-cg$, exactly the saved launch fields. For $b\ne0$ the motion includes a magnetic field. The electric potential in the evolution is small when reversal is fast, even though the initial displacement is unchanged.

The unique required total signed source in these conventions is
$$
 \rho_{\rm total}=4d\cos(\Omega\tau)t,\qquad
 j_{\rm total}=(A''+\operatorname{curl}^2 A)/\lambda.
$$
Evolve the charged legs in this field. Their signed current is conserved. The additional source is the difference of these two conserved currents, hence is conserved, starts at zero and has zero net charge. The test assumes this source supplies no other neutral difference, scalar or geometric force in the charged equation. Its own stress and dynamics remain to be supplied. Removing it restores the problem in which the [upper block loses rank](redistribution_contraction.md).

## Bound the whole occupied pair on the whole sphere

The following sufficient bound covers every integer $n\ge12$. It is deliberately one-sided. It gives no failure threshold at lower frequencies. A harmonic describes changes of field during one breathing period, not a new electron frequency.

Compare with the exact massive free legs at constant $\mu_0$. Use the [polynomial band norm](recovery_margin.md#analytic-budget) with fixed weight $\sigma=1.01$. The spatial generators are round. There is no variable principal part. Write $C_1=2.26$, $C_2=3.82$ for upper bounds on $\sigma\sqrt5$ and $\sigma^2\sqrt{14}$. Let $e$ be an analytic error bound per leg, including either occupied input spin combination of unit norm. The trial value is $0.00020$.

For one insertion of the potential on a free leg, initial spatial degrees zero and one go to opposite parities of degree at most two. Free evolution preserves each parity. The two initial frequencies have magnitudes below 2.501 and final magnitudes below 3.501. Each difference $\delta$ thus has $\delta^2<37$. For a real vector multiplier $V$, the sum of the squared RMS norms on the two input levels after multiplying by $\boldsymbol\alpha\cdot V$ equals $\|V\|_2^2$ since each spatial factor is unitary and the input probabilities sum to one. Resolve the output by orthogonal spectral projections. For every partial time $u\le1$,
$$
 \left|\int_0^u e^{i\delta\tau}\frac{\sin(\Omega\tau)}{\Omega}\,d\tau\right|
 \le\frac{2}{\Omega^2-37}.
$$
This follows by separating the two exponentials. The RMS norms of $g+bh$ and $bh$ are below 0.958 and 0.409. Thus the analytic norm of the first photon correction is at most
$$
 P_\gamma=2 C_2(0.00423)\left(\frac{0.958}{\Omega^2-37}
          +\frac{0.409}{4\Omega^2-37}\right)<0.0000061.
$$
Only this forcing term is resolved by a finite set of harmonics. All spatial products in the interacting solution are retained in the error bounds.

### Include scalar and neutral feedback

Use the [neutral energy inequalities](redistribution_neutral.md#bound-the-nonlinear-return-into-the-same-legs) through time one. The radius satisfies $\int |r'/r|\le2/128$. The vector mass lies between 53 and 56. In the notation of that comparison let $p,\ell,m_h$ be upper bounds on the scalar dipole, longitudinal and transverse coefficients of its free driven field, and $p_0$ a bound on its mean scalar potential. The same shifted oscillator estimates give
$$
 p<0.000005,\quad \ell<0.000045,\quad m_h<0.000005,\quad p_0<0.0000047.
$$
Under the trial $e$, the difference-sector spatial current source error costs at most $(3/8)20.1 e$. In the radial and vector energy inequalities use the time interval one, scalar trial $\eta=10^{-7}$, total neutral potential norm trial $P=0.00014$ and growth bound $1/(1-2/128)$. The [rational calculation](../src/bhsm/systems/redistribution_current.py) improves both trials and gives a neutral potential remainder $P_r<0.0000007$.

Set $M=0.00045[\epsilon+(1+\epsilon)\eta]$, $A_1=C_1(0.00423)(0.958+0.409/2)/\Omega$. The products acting on spinor errors cost at most $J=3(A_1+3P/8+M)e$. Thus $P_\gamma+2.5(M+3P/8)+J<e$. This closes the analytic bound for both signs. Finite band prefixes and convergence at smaller analytic radius work as in the neutral argument.

For the occupied pair refine the estimate in the uniform spatial norm. Its free rest vectors are within $\mu_0/3$ of the $X=-1$ eigenspace in vector norm. Acting by $Q=I/8+X/4$ on these vectors costs below 0.126. This also applies to the contracted velocity since $Q$ commutes with it. For the longitudinal neutral term use $3\ell_{\rm signed}=p_{\rm signed}'+2(r'/r)p_{\rm signed}$. One integration by parts against each free phase bounds its time integral by $p(1+6.01+4\epsilon)/3$. The initial dipole potential is zero. The combined neutral correction on free occupied inputs is bounded by
$$
 0.126\left[1.415p_0+C_2\left(p/2+0.817m_h+
        0.867 p(1+6.01+4\epsilon)/3\right)\right]+(3/8)2.5P_r .
$$
The uniform mass change acts separately on the two rest vectors, so its contribution is at most $1.415(0.00045)\epsilon/2$ by the integral of $\sin^2\pi\tau$. Add $2.5(0.00045)(1+\epsilon)\eta$ for the scalar change. Adding these, $P_\gamma$ and $J$ gives a uniform error below **0.000019** for any unit combination of the occupied columns. This is already a matrix operator bound.

The two free block gaps are bounded below by $0.00044[0.266-(2+0.00090)/30]/(4\cdot1.001)$ from the [saved gap calculation](induction_winding.md). Subtraction leaves both least singular values above **0.0000025** at every point and time. Continuous deformation from launch preserves the relative winding −1.

## Settle the pressure, current and charge accounts

The conformal electromagnetic energy is also its integrated conformal angular pressure trace. On the round sphere,
$$
 U_\gamma=\frac{\langle |D|^2+|B|^2\rangle}{2\lambda},\qquad
 U_\gamma'=-\langle j_{\rm legs}\cdot D\rangle-\langle j_{\rm extra}\cdot D\rangle.
$$
The field returns, so the two integrated works cancel. Neither work need vanish separately. Direct averaging gives
$$
 \frac{\int_0^1 U_\gamma\,d\tau}{U_\gamma(0)}=
 \frac12+\frac89 b^2\left(1+\frac{45}{8\Omega^2}\right)<0.723 .
$$
Use the instantaneous trace divided by the angular radius for physical pressure. The [parent work equations](redistribution_geometry.md) must include that load and the extra carrier's own stress. Adding the old photon trace as well would count the same field twice.

At the first quarter of the fast oscillation the total current projected against $g$ is $-d\Omega$ by continuity. Four normalized legs contribute at most four in magnitude because the local velocity contraction has operator norm at most one. Thus the required extra projection has magnitude **above 71** in the saved normalized units. This bound concerns this example only.

At time one the charge dipole is again $d>0.999999$, but the legs remain within $4(e+e^2)$ of $d\cos(E_2-E_1)$ in that moment. The surroundings therefore retain a dipole **above 0.45**, despite having zero net charge. Returning field and radius with uninterrupted winding is possible as an inverse calculation. The example fails the stricter demand that the surrounding material also recover its initial charge distribution.
