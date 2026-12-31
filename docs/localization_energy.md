# What does independent depth separation cost?

[Localization](BHSM_LOCALIZATION.md) · [Saved cut](differential_charge.md) · [Free levels](depth_domain.md) · [Energy conventions](axial_energy.md) · [Calculation](../src/bhsm/systems/localization_energy.py) · [Tests](../tests/test_systems_localization_energy.py)

Let the added and subtracted states choose independent depth profiles and spin directions. Can a whole-orbit enclosure see nearly one negative unit, with the compensating positive charge farther out? For two spectral choices below, even **90% contrast exceeds the replacement energy**. This tests one route to separation. It leaves open compensation at the same depth, a different reference, additional binding or work from the parent.

Use the [vectorlike comparison](depth_local.md), frozen [fractional profile](renewal_profile.md), fixed mass, radial gauge and common spatial connection only. Charge is assigned to the states. Count a unit addition on positive energies and a unit subtraction on negative energies, including mixtures. Consider signs of either the free operator $H_0$ or the frozen spatial operator $H$ including mass, strain and common connection. Eliminate the electrostatic constraint separately and drop its nonnegative energy. No further neutral or scalar coupling is assumed. The clock conversion is $RH=\zeta rH$, $\mu=\zeta mr$.

Give the replacement the *entire* old sector $5.072590396$ plus $0.000403893$ from the larger impulse, in $rH$. This is a generous comparison budget. It excludes any separate parent reservoir.

| Necessary test in $rH$ | Free signs | Frozen spatial signs |
|---|---:|---:|
| Both states restricted to $n\ge3$, minimum energy bound | 7.00103 | 6.94296 |
| Any $n$, keep the saved common wave, even without separation | 5.49799 | 5.49799 |
| Any $n$, forgive all field storage, contrast upper bound | 0.73886 | 0.78333 |
| Same relaxation, energy floor for 90% | 6.29206 | 5.90150 |
| Extra binding or work required for 90% | 1.21907 | 0.82851 |

Keeping the common wave includes its positive storage $2.055074$ once, evaluated by the [same energy form](renewal_stress.md). Forgiving storage still gives the pair the full benefit of that connection. The rows are separate comparisons. The values are numerical evaluations of bounds, rounded outward in the table, without interval certification.

## What lower modes can evade

At either tip the new amplitude carrier scales as $\Lambda\sim\rho^a$, $a=(\sqrt{33}+3)/4$. After removal, a regular leading power $\ell=|\lambda|$ passes the bare $H^1_0$ condition when $\ell>a+1/2=2.68614\ldots$. The first complete angular block is $n=3$ with $\ell=3.5,4.5$. Its free energy magnitude starts at $\sqrt{16+\mu^2}$. The $n=2$ aligned channel also passes. Its companion at $\ell=2.5$ must cancel its leading term. At $n=0$ both the 1.5 and 2.5 powers must cancel. The two $n=1$ channels face the same tests.

Such cancellations exist at an instant. Each forbidden power gives one linear equation at each end. The tests construct positive-energy examples using eight radial levels. In a finite free expansion of one sign, a nonzero cancellation of the leading power cannot persist over a time interval. Each radial level contributes a distinct exponential with nonzero leading Jacobi coefficient in that angular channel. This argument does not cover general interacting evolution. The contrast bounds admit **all** lower modes, including instantaneous cancellations and even data failing the bare test.

## Two cuts constrain one energy

Put $x=|\rho-\pi/2|$. Write $P$ for the inner region $x<\pi/8$ and $Q$ for the exterior $x>\pi/4$. A negative charge of magnitude at least $q$ across the collar requires
$$
 \langle P\rangle_+-\langle P\rangle_-\ge q,\qquad
 \langle Q\rangle_--\langle Q\rangle_+\ge q .
$$
The second inequality uses neutrality. Only the two ends are needed. With $V=uP-vQ$, $u,v\ge0$, the sum $T$ of the two expectations of $|H_0|$ in parent units satisfies
$$
 T\ge (u+v)q+\inf(|H_0|-V)+\inf(|H_0|+V).
$$
For free signs restrict each infimum to its assigned spectral space. For frozen signs relax both to the whole space. No local axial or transverse spin profile is imposed.

In each [Jacobi block](depth_domain.md) set $E_j=\sqrt{(\ell+1/2+j)^2+\mu^2}$, $D=\operatorname{diag}(E_j)$. Compute the two cut matrices of the normalized $f_j$ components in $t=\cos\rho$ using weight $(1-t^2)^{\ell-1/2}(1+t)$. The integrands are polynomials and the Legendre order covers their degree. Reflection gives the $g$ matrices by conjugation with $(-1)^j$. For free positive signs multiply entries by $c_i c_j+(-1)^{i+j}d_i d_j$ where $c_j,d_j=\sqrt{(1\pm\mu/E_j)/2}$ respectively. Reversing the energy sign or the angular sign at most conjugates by the parity matrix. The unrestricted calculation uses the two legs independently.

For $m$ retained levels let $M$ be the compression of $\pm V$, $W$ that of $V^2=u^2P+v^2Q$, and $g=\lambda_{\min}(D-M)$. The omitted block starts above $g$ by at least $\delta=E_m-\sup(\pm V)-g>0$. The off-diagonal block times its adjoint is bounded above by $W-M^2$ by projection. Completing the square in the omitted variables gives the lower bound
$$
 L=\lambda_{\min}\big[D-M-(W-M^2)/\delta\big] .
$$
Indeed $L\le g$, so the high block minus $L$ remains at least $\delta$. This accounts for arbitrarily high radial levels. Use 96 levels for $\ell=1.5$, 32 for $\ell=2.5,\ldots,6.5$. At larger $\ell$, $8-\sup(\pm V)$ suffices. The trial multipliers $(2.25,3.5),(7.5,6.5)$ for free signs and $(3.25,4.25)$ for frozen signs give the bounds in the table. No optimality is assumed.

## How much can the frozen fields lower the cost?

On the volume-preserving diagonal frame $h=(e^{-w},e^{-w},e^{2w})$, the radial volume connection is unchanged. Use the [angular frame variation](renewal_stress.md) with spin connection $\sum h_i^2/2$ and the directional derivatives $2\sigma_i J_i/h_i$. Write $H=H_0+B+C$, with $B$ the geometry change and $C$ the spatial common coupling. Both carry the leg matrix $X$. With $s=\sin\rho$ the angular block obeys
$$
 \|s B_n\|\le \tfrac12\big|\textstyle\sum h_i^2-3\big|+
 n\textstyle\sum |1/h_i-1|,\qquad
 \|C\|\le |A/h|/s,\quad A=U/(\zeta\sqrt{r C_Q}) .
$$
Here $U$ is the saved canonical common position reconstructed in the cap basis. The strain and $A/s$ are powers $s^{2k-2},s^{k-1}$ times polynomials in $\cos(2x)$ of degrees 27 and 39. For Chebyshev coefficients $a_j$, the polynomial factor has derivative in $2x$ bounded by $\sum j|a_j|$. On 4096 equal intervals use its left value plus this allowance times the width and the left value of the decreasing power. Numerically $|w|<0.0065$, $\|C\|<b=0.063$.

Expanding $\|f'-\tfrac12\cot\rho\,f\|^2\ge0$ gives $-\partial_\rho^2\ge 1/(4s^2)+1/4$ as forms. The free square therefore dominates $(\ell-1/2)^2/s^2$. In block $n$ the smallest $\ell-1/2$ is $\max(1,n)$. Thus $\|B\psi\|\le0.027\|H_0\psi\|$, and by square-root monotonicity $|B|\le0.027|H_0|$. For free signs this gives pair energy at least $\alpha T-2b$, $\alpha=0.973$.

For signs of $H$ the energy is the sum of expectations of $|H|$. On unit vectors with $t=\|H_0\psi\|\ge2$,
$$
 \|H\psi\|^2\ge(\alpha t-b)^2\ge(\alpha-b/2)(\alpha t^2-2b).
$$
The last difference is $\alpha b(t-2)^2/2$. Taking operator square roots and using the largest scalar deficit at free magnitude 2 yields $|H|\ge c|H_0|-d$, $c=\sqrt{\alpha(\alpha-b/2)}$, $d=2c-2\alpha+b$. The pair costs at least $(cT-2d)/\zeta$ in $rH$. This second comparison allows mixing of the free signs within each state, while still charging for a positive excitation and a negative vacancy. Neither comparison establishes the physical reference or a stable localized electron.

## How far can the frozen signs rotate?

Relaxing the frozen signs entirely gives contrast at most 0.89758 and a 90% cost of at least 5.08892. The table uses a stronger test. Write $W=H-H_0$ and $\eta=1-\alpha+b/2=0.0585$. The norm estimates give $|W|\le\eta|H_0|$ and $|H|\ge(1-\eta)|H_0|$ by square-root monotonicity.

For a free negative unit vector $u$ and frozen positive unit vector $v$, evolve $x=e^{-t|H_0|}u$, $y=e^{-t|H|}v$. Their overlap derivative is $-\langle x,W y\rangle$. By the form bounds its magnitude is at most
$$
 \frac{\eta}{\sqrt{1-\eta}}
 \sqrt{\langle x,|H_0|x\rangle\langle y,|H|y\rangle}.
$$
Each factor under the radical integrates to $1/2$, by differentiating the squared norms. The gap makes the final overlap vanish. Cauchy therefore bounds the opposite-sign amplitude by $\epsilon=\eta/(2\sqrt{1-\eta})<0.030146$. Interchanging signs gives the same estimate.

Project each frozen state onto its matching free sign and normalize. The angle changes by at most $\theta=\arcsin\epsilon$. If a cut originally had probability $p$, its projected probability is at least $f(p)=\sin^2(\max(0,\arcsin\sqrt p-\theta))$. This follows by splitting the overlap into the measured subspace and its complement and applying Cauchy to each. The function is increasing and convex since above $\epsilon^2$ it is linear plus a constant minus $\sin(2\theta)\sqrt{p(1-p)}$. Apply Jensen to the added inner and subtracted non-inner probabilities, whose sum is at least $1+q$. Repeat with the outer cut and reversed roles. This also covers mixtures. Both projected contrasts are at least
$$
 q'=2f((1+q)/2)-1=\cos(\arccos q+2\theta).
$$
At $q=0.90$ this retains at least 0.87209. If $L(q')$ is the maximum of the free-sign lines above, then $T\ge(1-\epsilon^2)L(q')+4\epsilon^2$. Indeed each matching projection has squared norm at least $1-\epsilon^2$ and all free magnitudes are at least 2. Applying $(cT-2d)/\zeta$ yields the stronger frozen bounds. The overlap estimate compares spectral choices at one instant. It does not describe actual time evolution.
