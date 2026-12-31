# How much charge can follow a moving knot?

[Localization](BHSM_LOCALIZATION.md) · [Angular states](localization_spin.md) · [Electric work](localization_field.md) · [Calculation](../src/bhsm/systems/localization_motion.py) · [Tests](../tests/test_systems_localization_motion.py)

## Choose the observable before the trajectory

Write $a,b$ for the added and removed columns, each of norm one. The relative charge is $P(x)\rho(g)$ with $\rho=|b|^2-|a|^2$. A region may move, change shape, split into pieces and include any depth range. Its absolute net charge is at most

$$
 V=\tfrac12\|\rho\|_{L^1(d\mu)}=\int_{\rho<0}(-\rho)\,d\mu .
$$

The equality uses neutrality. Integrating the common $P$ over the part of each depth line inside a region gives a weight between zero and one. The sign region attains this maximum if arbitrary regions are allowed. A connected region surrounding the seed could do worse. The observable measures **relative net charge**. The two state norms stay one even through complete overlap. An individual half-spin state and a compensating absence can coexist while $V$ vanishes.

## One source and one potential

Keep the [refined stationary contact](renewal_profile.md), its depth probability, homogeneous rotating connections, scalar and geometry. Set $\tau$ to proper time divided by $r$. Let $H_c$ be the saved four-component contact Hamiltonian with the strained spin connection. Set $v_i=\int P/(\zeta s h_i)\,dx$. On the normalized matrix element $\sqrt{n+1}\,D^{n/2}_{ij}$ use right angular momentum $J$, with $J_3=j-n/2$ and spectator weight $m=i-n/2$ for indices $0\le i,j\le n$. In the frame rotating at the saved $\Omega$,

$$
 H=H_c+2\sum_\ell v_\ell Q_\ell J_\ell
        -\Omega(J_3-m+S_3/2),\qquad Q_\ell=T S_\ell .
$$

The point-fixing orbital generator $J_3-m$ annihilates the initial characters. The interaction uses the [depth-averaged Gauss inverse](localization_field.md) $G$ with eigenvalues $c_{nk}$ and zero constant mode. The functional and equations are

$$
 \mathcal E=\langle a,Ha\rangle-\langle b,Hb\rangle+
               \tfrac12\langle\rho,G\rho\rangle,\qquad
 i\partial_\tau u=(H-\Phi)u,\quad \Phi=G\rho,\quad u=a,b .
$$

The removed column has a minus sign in both the action's kinetic term and the energy variation. Both columns therefore feel the same potential. Using opposite potentials for the two columns would change the evolution. They preserve their mutual inner product. The signed rotating energy is conserved in this autonomous reduction. It is distinct from the positive replacement budget in the [depth calculation](localization_energy.md).

For full angular resolution the scalar potential drops out of the local continuity equation. Each density moves with invariant current $v_i u^\dagger Q_i u$ and frame advection. Subtract the two currents with the same signs as the densities. At a moving cut the charge change is the current through it relative to the wall. In a finite angular projection an additional source $2\operatorname{Re}u^\dagger i(\Pi-I)(\Phi u)$ has zero integral and may affect individual cuts. At the separated midpoint the combined omitted product norm is $1.48\,10^{-5}$ or less in the degree-ten calculation. The comparison below allows the entire angular spectrum.

The two starts use the same stationary columns. In the first, each gets the same narrow envelope $f$. In the second, the missing state gets the wider antipodal $g$. Both trial preparations change the old angular distribution. The columns can change their spin directions everywhere. We impose no positive or negative spatial spectral restriction in this angular test. The common depth remains fixed. No new transverse radiation, depth motion, pressure work, separate weak response or metric evolution is included. The charge term alone is updated from the moving pair. The calculation is a conditional reduction of the saved equations.

## Resolved trajectories

Use the symmetric power of the fundamental SU(2) matrix with first row $(z,y)$, second row $(-\bar y,\bar z)$ and $z=\sqrt{v}e^{i\alpha}, y=\sqrt{1-v}e^{i\beta}$. Haar measure is uniform in $v\in[0,1]$ and the two phases. For spinor degree $L$, the charge reaches degree $2L$. For products through degree $4L$ the $4L+1$ points per phase remove all nonzero frequencies. Matched powers then give polynomials in $v$ integrated by $2L+1$ Gauss nodes. The absolute value in $V$ needs a separate resolution check.

Project the envelopes and normalize the columns separately. Evolve the linear blocks exactly for two half steps around an explicit midpoint update of the projected nonlinear term. At 33 readings over $0\le\tau\le\pi$ the results are

| Maximum spinor degree | Steps | Together, peak $V$ | Apart, midpoint $V$ | Apart, final $V$ | Largest sampled energy drift, apart |
|---:|---:|---:|---:|---:|---:|
| 6 | 64 | 0.02363 | 0.45037 | 0.99942 | $1.52\,10^{-5}$ |
| 8 | 64 | 0.02361 | 0.45442 | 0.99976 | $1.47\,10^{-5}$ |
| 8 | 128 | 0.02361 | 0.45442 | 0.99976 | $3.67\,10^{-6}$ |
| 10 | 128 | 0.02360 | 0.45345 | 0.99979 | $3.67\,10^{-6}$ |

Doubling all three diagnostic grid counts gives 0.45316 at the separated midpoint. The sampled Gram matrix stays within $4\,10^{-12}$ of the identity. The separated electric energy goes from 0.014448 to 0.000900 to 0.014414 in $rH$. Almost all the stored energy returns. The signed linear term takes up the difference. The charge moment $\int\rho\cos\theta\,d\mu$ changes from $-1.66229$ to $+1.66062$. The charge distribution has crossed to the other side.

In the same trajectory the added axial spin and orbital readings start at $(-0.499275,0)$, reach $(-0.253779,-0.246114)$ at midpoint and end at $(-0.498106,-0.001176)$. These integrals follow the entire added column even when it overlaps the compensation. They describe exchange of the two terms in the rotation generator. The prescribed background can also exert torque. The near half-unit sum does not imply a pure local spin state or a separate seed angular momentum.

**Why refocusing can look like recovery.** Take the isotropic, massless, connection-free angular control with unit speed in a nonrotating frame. The two eigenvalues of $3/2+2\sigma\cdot J$ are $n+3/2$ and $-n-1/2$, with only the first at zero degree. At $\tau=\pi$ the evolution is exactly $iT(-1)^n$ on every block. The parity factor sends the packet to its antipode. This is a spectral explanation for a return without any damping, restoring potential or material adjustment. It supplies a control for interpreting the nearby strained result. It does not assume a round seed.

## Remove the angular cutoff from the exclusion

Keep the saved numerical radial coefficients. Assume $0\le c_{nk}\le C/[n(n+2)]$ as obtained from the Gauss form. On the unit angular chart write $A=-\Delta$ with eigenvalues $n(n+2)$, multiplicity $(n+1)^2$. All norms below use probability Haar measure. These are analytic estimates evaluated by floating-point quadrature and matrix operations. The displayed decimals have no interval certification.

### Existence over the comparison interval

The linear group commutes with $A$. For $X_\ell(u)=\|(A+1+\ell)^{1/2}u\|_2$,

$$
 \|u\|_4\le s_\ell^{1/4}X_\ell(u),\qquad
 s_\ell=\sum_{d\ge1}\frac{d^2}{(d^2+\ell)^2}.
$$

Indeed the scalar resolvent has convolution kernel of squared $L^2$ norm $s_\ell$. Young's inequality gives its $L^{4/3}\to L^4$ norm at most $\sqrt{s_\ell}$. Factoring the resolvent into two square roots and using duality gives the stated estimate. Sum squared component estimates for spinors. Here $s_0=\pi^2/6$ and $s_6<0.320690$ by 100 terms and the integral tail.

For the potential, $\|A\Phi\|_2\le C\|\rho\|_2$. The three invariant derivatives commute with $A$, and the first nonconstant eigenvalue is three. Consequently
$\|\nabla\Phi\|_4\le s_0^{1/4}\sqrt{4/3}\,C\|\rho\|_2$.
The kernel bound below gives $G:L^2\to L^\infty$. Together these inequalities make $(G\rho)u$ locally Lipschitz in angular $H^1$ by the product rule. The Duhamel map contracts on a sufficiently short time interval in continuous $H^1$ histories. The norms in $L^2$ are conserved.

For $X=\max(X_6(a),X_6(b))$ the real potential cancels from the differentiated norm except for its gradient. Therefore

$$
 X'\le\max_u\|u\|_4\|\nabla\Phi\|_4
 \le 2s_6^{3/4}s_0^{1/4}\sqrt{4/3}\,C X^3 .
$$

One may first differentiate projected equations and pass to the local solution by the same Lipschitz estimate. Both preparations have $X(0)^2\le16.469$. The comparison function stays finite until about 3.991, beyond $\pi$. This gives angular existence over the interval used here. It says nothing about extension in the physical depth variable.

### Comparison against explicitly propagated linear states

The kernel has both row and column $L^2$ norms at most

$$
 \sigma=C\sqrt{\sum_{n\ge1}\frac{(n+1)^2}{n^2(n+2)^2}}
       = C\sqrt{\pi^2/12+1/16}.
$$

Each complete normalized degree has constant sum of squared point values $(n+1)^2$. The sum follows by squaring $(1/n+1/(n+2))/2$. Thus $\sigma$ bounds $G$ from $L^1$ to $L^2$ and from $L^2$ to $L^\infty$.

Let $v_i$ here denote the two **linear** degree-ten comparison solutions from the normalized projected launches, $u_i$ the full nonlinear columns, and $D=\sum_i\|u_i-v_i\|_2$. Compute $D(0)$ from the two omitted amplitude tails, including renormalization. The difference of the two signed densities has $L^1$ norm at most $2D$. Thus $V_u\le V_v+D$. A time-independent bound on $\sum_i\|v_i\|_\infty$ is $M=\sum_{i,n}(n+1)\|v_{i,n}(0)\|_2$ by the same addition formula and degree preservation.

On a mesh of spacing $h=\pi/128$ write $B=\max_j\|\rho_v(t_j)\|_2/2$. The coefficient norm gives each value directly. Interpolating the signed density linearly between these times has half-$L^1$ error at most

$$
 \epsilon=\frac{h^2}{8}\sum_i\left(
 \|(H-\lambda_i)v_i\|_2^2+\|(H-\lambda_i)^2v_i\|_2\right),
 \qquad \lambda_i=\langle v_i,Hv_i\rangle.
$$

Differentiate each phase-adjusted squared amplitude twice and use Cauchy. The norms on the right are constant. Call the interpolant $l$. Then $\|Gl\|_\infty\le2\sigma B$ and $\|G(\rho_u-l)\|_2\le2\sigma(D+\epsilon)$. Subtract the evolutions, retaining the full real potential in the norm-preserving generator of the difference. The forcing is the potential acting on the comparison states. This gives

$$
 D'\le4\sigma B+\gamma(D+\epsilon),\qquad\gamma=2\sigma M,
 \qquad
 D(t)\le D(0)e^{\gamma t}+
 (4\sigma B+\gamma\epsilon)\frac{e^{\gamma t}-1}{\gamma}.
$$

| Launch and interval | $D(0)$ | $B$ | $\epsilon$ | $\gamma$ | $D$ upper | $V_u$ upper |
|---|---:|---:|---:|---:|---:|---:|
| Together, through $\pi$ | 0.03492 | 0.07448 | 0.00351 | 0.20276 | 0.07755 | 0.15554 |
| Apart, at $\pi/2$ | 0.02163 | 2.54607 | 0.00257 | 0.15889 | 0.14517 | 0.75331 |

Use $B+\epsilon$ for the linear contrast throughout the first interval. In the second row only the midpoint is needed, where $\|\rho_v\|_2/2=0.608146$ to the precision shown. These bounds allow arbitrary angular harmonics in the target. They use a fixed depth law and the same two trial starts. They are independent of the nonlinear time step and the gridding of the absolute value.

### A target for additional induction

An extra norm-preserving interaction giving additional state rates $F_i$ contributes at most $e^{\gamma T}\int_0^T\sum_i\|F_i\|_2\,dt$ to the final comparison. To reach $V=0.90$ at any time through $\pi$ from the shared start requires integrated rate at least **0.3937**. To keep even that much contrast through midpoint from the separated start requires at least **0.1142**. These are necessary state changes under the same observation law. They are neither energies nor prescriptions for a new coupling. A different depth law or compensating sector requires recalculating the observation and the estimate.
