# Does a deep round contraction prevent rank loss?

[Redistribution](BHSM_REDISTRIBUTION.md) | [Neutral equations and norms](redistribution_neutral.md) | [Photon and rank test](cycle_rank.md) | [Bounds](../src/bhsm/systems/redistribution_contraction.py) | [Tests](../tests/test_systems_redistribution_contraction.py)

**Even a single descent to 57% of the initial radius and back is covered.** For the same four spatial legs, shared scalar, neutral difference field and photon as the neutral calculation, the upper occupied block still becomes singular between conformal times 0.06 and 0.80. This is conditional on a round angular evolution. The calculation does not derive such an evolution from a parent width or a pressure profile.

Retain the [neutral assumptions and notation](redistribution_neutral.md) including $|s|\le\mu_0/30$, replacing the radius limits by
$$
 r(0)=1,\qquad 0.57\le r\le1.033,\qquad
 V=\int_0^{0.8}|h|\,d\tau\le1.2,\qquad h=r'/r.
$$
Here $r$ is positive and $C^1$. The prescribed comparison allows rapid motion. The single descent example has variation $2\log(1/0.57)<1.2$. Other histories must satisfy the integral bound on the same clock.

## Retain the sign of the mass response

In addition to the saved free leg $f_0$ and photon iterate $\ell$ retain the solution $b_m$ with zero data of
$$
 ib_m'=X D_{\rm sp} b_m+\delta\mu Z f_m,\qquad
 \delta\mu=\mu_0(r-1)
$$
using the same massless equal-weight comparison $f_m$. The analytic norm is at most $D_1\tau$, $D_1=0.000455$, since the free leg has grade one, unit RMS and $|\delta\mu|\le0.00045(0.43)$. The rest matrix $Z$ maps the occupied $X=-1$ eigenspace into $X=+1$. Thus a level of frequency $k$ propagates with reversed sign after the insertion. On the moving ray of offset $\delta$ in the $e^{3i\tau/2}$ frame, the real part of the upper first diagonal entry is
$$
 \frac12\int_0^\tau\delta\mu(u)
 [\sin(3v)-\sin(5v+\delta)]\,du,\qquad v=\tau-u .
$$
At zero offset the kernel including the half is $-\cos(4v)\sin v$. A negative drift can contribute positively only for $v<\pi/8$ on this interval. A positive drift is at most $0.033(0.00045)$. Bound $\sin v\le v$ and add $|\delta|/2$ times the integrated absolute drift. This gives an upper bound $0.000021$ on the late face and an absolute bound $0.0000004$ on the early face.

## Track the neutral response during contraction

Here $m(0)>54$, $30<m<57$. In the earlier oscillator estimate use the norm of $(y'/\nu,y-F/\nu^2)$. The rate of homogeneous growth is at most $\max(0,-h)$, and the source costs $|G|/30+(|F'|+2|hF|)/30^2$ in the notation of the [driven solution](redistribution_neutral.md#resolve-the-rapid-longitudinal-oscillation). The growth factor is at most $\sqrt{\exp(V)/0.57}<2.42$ by integrating the negative part of $h$. Write $K=0.01353$ and $p_*=0.000021$. The two norm ceilings are
$$
 L_g=2.42\left[\frac K{6(54)}+\frac{K(1+2V)}{6(30)^2}+\frac{2Vp_*}{30}\right],
 \qquad L_u=\frac{2.42K(1+2V)}{2(30)^2}.
$$
Gauss gives $|p|\le K/(2\cdot30^2)+3L_g/30<p_*$, closing the trial. Add the respective shifts $K/(6\cdot30^2)$ and $K/(2\cdot30^2)$ to recover the spatial coefficients. The sum of driven first-harmonic norms is below 0.000418.

Use the [nonlinear energy inequalities](redistribution_neutral.md#bound-the-nonlinear-return-into-the-same-legs) with growth factors $3.33>\exp(V)$ for the neutral error and $3.33^2$ for the radial field. Take $P=0.0005$, $\eta=0.000003$, and
$$
 e=(D_1+0.00045)\tau+0.0082\tau^2<0.006 .
$$
This includes the trial $0.00045\tau$ for the remainder of **each** leg. Now the scalar matter source bound uses $67\mu_0/(0.57W)$ and the vector estimate uses 30 for its lower mass. The same integral inequalities give radial norm below $\eta$ and neutral error energy norm below 0.00075. Thus the potential remainder $d_2$ is below $1.415(0.00075)/30$. Combining with the mean $c$ and driven harmonic bound $d_1$ gives $c+d_1+d_2<P$. These bounds preserve the analytic continuation argument for all modes.

## Separate the occupied and missing legs

The neutral generator on $f_m$ is $-1/8$ on the occupied legs and $3/8$ on the deficits. It commutes with the velocity. For either absolute charge $q$ bound the remaining neutral and mass forcing by
$$
 q(2.348c+1.76d_1+2.5d_2)
 +3(3/8)P(0.0064)+2.52\mu_0(1.033)\eta
 +0.00045(0.43)(0.0004).
$$
The second term uses $|f-f_m|_*\le e+0.0004$. The last two terms pay for the scalar modulus shift and for using $f_m$ instead of $f_0$ in the first mass insertion. These ceilings are below $b=0.000112$ on the occupied legs and $b=0.00033$ on the deficits.

The full photon has one current from all four legs. As a separate robustness test allow a conserved additional photon source with zero initial charge density, unchanged initial fields and
$J=\int_0^{0.8}|j_{\rm extra}|_*d\tau\le0.0004$ in the current units **before** the Maxwell coupling. Assume compatible continuous analytic lifts, no direct force or neutral source from that carrier and no other changes. The original comparison has $J=0$. Prepay the whole additional field error by $J/300$. With $a=0.0093$, the round remainder inequalities become
$$
 F\le 5\cdot10^{-9}+J/300+\int_0^\tau(10^{-5}+20.1e)/300,\qquad A\le\int_0^\tau F,
$$
$$
 Z'\le b+\mu_0(1.033)(D_1\tau+0.0082\tau^2)
 +0.0012a\tau+1.8a\tau e+2.52A .
$$
Here $Z$ bounds $f-f_0-\ell-b_m$. Use the unitary round generator with mass $\mu_0r$ on that remainder. The two retained iterates incur the displayed mass cost. The remaining terms are the [earlier photon estimates](cycle_rank.md#bound-the-remainder). Positive polynomial integration gives $Z<0.00045\tau$ for positive time and, on occupied legs, $Z(0.06)<0.000007$ and $Z(0.8)<0.000122$.

Only $Z$ enters the off-diagonal product on the axis. Subtracting the full $D_1(0.8)$ in the pivot estimate still leaves a pivot above 0.05. Apply the signed bounds above on the time faces and the norm bound on the angular faces. Including the earlier interpolation, phase rotation of both iterates and the Schur complement leaves all four sign margins above 0.000010. The same rectangle argument forces a zero. The winding at later times remains undetermined.
