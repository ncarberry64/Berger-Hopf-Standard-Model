# When did the release start holding its shape?

[Equilibrium study](BHSM_EQUILIBRIUM.md) · [Calculation](../src/bhsm/systems/equilibrium_origin.py) · [Checks](../tests/test_systems_equilibrium_origin.py) · [Long-time criterion](equilibrium_limit.md)

**Charge settles on one side well before the returning flow settles.** In the saved release, the last sampled half-region reversal is in trip 59. A new between-sample estimate supports positive contrast from trip 75 through 864. By trip 291 a different calculation can explain both the persistent sign and continued motion from the population of a single level. Even at the end, the incoming flow cannot yet match any local material velocity profile.

This is hindsight on the unmodified [matched launch](../artifacts/systems/cycle_test.json), [trips 37–288](../artifacts/systems/recurrence_history.json), [289–432](../artifacts/systems/level_exchange_history.json) and [433–864](../artifacts/systems/motion_history.json). No trip was rerun. Each trip lasts $T=2\pi$ in optical time. The first 36 have exchange summaries without the later spatial minima. The rate integral is available from 145. All statements about the continuous path assume the finite model and accurate stored summaries. The matrix checks, spline histories and quadratures have numerical errors.

## Separate the signs of buildup

The dates below give the first whole trip of the **unbroken suffix through 864** passing each test. A failed sufficient test can mean insufficient information. Only a measured reversal directly contradicts a persistent sign.

| Test | Last failure | From | Smallest positive margin thereafter |
|---|---:|---:|---:|
| Centroid on one side, sampled | 44 | 45 | 0.001320 |
| Centroid, including interpolation allowance | 53 | 54 | 0.002086 |
| Half-region contrast, sampled | 59 | 60 | 0.000796 |
| Half-region contrast, including interpolation allowance | 74 | 75 | 0.005393 |
| Mean contrast sufficient for the angular source bound | 90 | 91 | 0.003197 |
| +6.5 weight above 0.625 at trip end | 233 | 234 | 0.000173 |
| Same weight throughout, accounting for transverse motion | 290 | 291 | 0.001723 |

The last negative contrast sample is $-0.020691$ in trip 59. Thus under these estimates the first wholly positive trip of the final run lies **between 60 and 75 inclusive**. The earlier grid comparison for 142–144 moved a contrast statistic by 0.00175, greater than the raw margin on 60. That comparison is local and supplies no error bound for 60. A half-region bias and its centroid show coarse localization. They cannot resolve the seed's size or prove permanent confinement.

### Recover a bound without the missing early rate integrals

In the [free basis](motion_speed.md), take a real observable $A$, free diagonal $E$, full perturbation $V$ and $B=i[E,A]$. For $a=\langle A\rangle$ write
$$
 a'=\langle B\rangle+n,\qquad n=\langle i[V,A]\rangle,\qquad
 (\langle B\rangle)'=\langle i[E+V,B]\rangle.
$$
If $|n|\le N$ and the last derivative is at most $H$, the chord over one grid cell of length $h=T/192$ exceeds $a(t)$ by at most
$$
 (H/2+2N/h)t(h-t)\le Hh^2/8+Nh/2.
$$
Indeed the primitive of the first term has curvature bounded above by $H$. The two weighted integrals of $n$ on either side of $t$ cost $2Nt(h-t)/h$. No derivative of the moving pressure or incoming sky is needed.

Use the [connected energy shell](exchange_budget.md) and the matched live energy below 13.034. The [moving budget](motion_speed.md) gives $0.6u^2+0.5x^2+0.25y^2\le13.034+0.42-2\langle E\rangle\le K=66.454$. For either derivative collect the fixed operator $D$ and rescale the linear commutator vertices $W_j$ by the corresponding energy weights so their coefficients have this squared norm bound. Completing squares for any $b>0$ gives
$$
 b(13.034+0.42)+\lambda_{\max}\left(D-2bE+\sum_j W_j^2/(4b)\right)+R .
$$
The last term adds the four existing commutator envelopes for electric, scalar strain, angular–Maxwell and strain–Maxwell effects with factors $1,\sqrt{K/0.25},K/(2\sqrt{0.5\cdot0.6}),K/(2\sqrt{0.25\cdot0.6})$. For $n$ conjugation reverses the imaginary commutator and preserves the free budget. The same upper bound controls either sign. Fixed proof weights $(b_N,b_H)$ of $(0.006,0.1)$ for centroid and $(0.015,0.69)$ for contrast give $(N,H)$ about $(0.781,48.30)$ and $(1.692,419.92)$. The allowances are 0.019243 and 0.083896 rounded up.

### Distinguish level protection from a first crossing

Weight $g$ at +6.5 first exceeds 0.625 at endpoint 220 but falls back. Write $\theta=\arcsin\sqrt g$ and use the charged column in the interaction picture. One free trip changes only common phase. The saved integral $L$ of phase-removed interaction speed bounds total variation in $\theta$. The whole trip therefore lies in $\bar\theta\pm L/2$ for the average $\bar\theta$ of its two endpoint angles. This test first passes at 261, fails again at 290, then passes through 864. Holding endpoints fixed, the weakest trip in that suffix allows an additional 0.001008 of integrated speed. The recorded three-trip refinement near 288 moved $L$ by at most $3.05\times10^{-7}$.

Sharpen this by choosing the first component real, $c=(\sin\theta,\cos\theta\,w)$ with unit $w$. All preliminary intervals lie inside $(0,\pi/2)$. Removing common phase gives squared speed at least $\dot\theta^2+\sin^2\theta\cos^2\theta\|\dot w\|^2$. Put $\kappa=\min\sin\theta\cos\theta$ on the preliminary interval. The triangle inequality for these two speeds gives
$$
 \operatorname{Var}(\theta)^2\le L^2-\kappa^2\|w_1-w_0\|^2,\qquad
 \|w_1-w_0\|^2\ge\frac{2(\cos(\theta_1-\theta_0)-1+d^2/2)}{\cos\theta_0\cos\theta_1},
$$
where $d$ is the recorded phase-aligned endpoint distance and Var denotes total variation. This raises the lowest estimated weight on 291–864 from 0.625488 to 0.626723. Using the exact [overlap threshold](recurrence_levels.md) 0.62401959… gives the same suffix. With live energy below 9.851 at entrance, the [rotation estimate](motion_speed.md) now gives negative-energy share above 0.0460, weighted rotation above 6.57 and charged speed above 1.11. These are properties of coherences in the model.

## Pressure and circulation on shared intervals

Apply the [mean field identity](motion_mean.md) with both end traces, removing uniform rotation. Extending its charge bound from 9.851 to 13.034 adds $0.00045(13.034-9.851)/0.8$ to the upper eigenvalue, giving 0.714788 rounded up. Exceeding that bound since 91 supports a nonzero projected source. A limiting field guarantee would require that margin to persist and the boundary term to vanish.

| Trips | Signed mean differential | Included end correction | Relative mean pressure residual |
|---|---:|---:|---:|
| 37–144 | 0.00004221 | −0.000000182 | 0.001034 |
| 145–288 | 0.00005493 | −0.000000753 | 0.000302 |
| 289–432 | 0.00006067 | +0.000000489 | 0.000115 |
| 433–864 | 0.00006636 | −0.000000024 | 0.000028 |

The final reconstructed mean differs from the directly recorded field by $5.62\times10^{-10}$ or less in norm. The pressure column divides the norm of the mean four-component static residual by the norm of the mean scaled forcing. Moving endpoint impulses can cancel over long windows. Different durations also affect the comparison. The shear conditions for exact one-trip replay remain violated throughout. The scaled angular inventory errors stay below $10^{-12}$.

## Why even the final cut still mixes

Initial contact mismatch was zero, yet trip 1 cost 0.012044. The parent returned net work on 340 trips beginning with trip 4. Closest to zero net transfer was 822, still losing 0.000860. The smallest available mean pressure residual occurred at 295 with loss 0.002980. Trip 799 lost least, 0.00056524. Trip 864 lost 0.00119705. The stored instantaneous loss rate at its end is 0.00018331 from either side of the join.

Can a change of local speed immediately remove that cost? Let $P$ be the [residual Gram](../src/bhsm/systems/preparation_skin.py) after removing every local material velocity. For the previous departing spline $o$ and rolling memory $M$, the angular gap norm is at least $\|o-M\|_P$. Check both stored and [reconstructed memory](motion_memory.md). The smaller initial lower bound at trip 864 is $\delta=0.0495225$. From $M'=Rk(f-f_{\rm old})-RM$ and orthogonal rotation,
$$
 \|o(t)-M(t)\|_P\ge\delta-Dt,\qquad
 D=\sup\|o'\|_P+\sqrt{\|P\|}\big(\|RM(0)\|+
 \|Rk\sqrt A\|(\sqrt{2K}+\sup\|A^{-1/2}f_{\rm old}\|)\big).
$$
Here $A$ is the diagonal angular energy scale. Use the larger initial memory term and bound the two spline suprema by their largest control coefficient norms. For either representation $D<26.702$. Conditional on the same energy bound and past spline, a further **0.00185 optical time units** of mismatch are unavoidable, costing at least $2\epsilon(1-\epsilon)\delta^3/(3TD)>9.0\times10^{-8}$ with $\epsilon=1/4$. This short bound requires no continuation and does not repair accumulated history errors.

## Which event could this represent?

In Norman P. Carberry's interpretation encapsulation marks settled cooperation between seed geometry and continuous flow. The [first engagement](BHSM_CAPTURE.md) can precede it. A [pulse](BHSM_SUPPORT_PULSE.md) can preserve the association when the seed carries the [portion between its features](BHSM_CARRIED_SUPPORT.md) on departure and returns with it. Spacetime can pass around and through the seed while its pure-energy geometry retains its intrinsic structure. The wider skin remains connected.

This release assumes the winding, pair and angular inventories. It tests redistribution within an overall neutral pair. Its velocity mismatch measures mixing at the parent cut. The model lacks a separate record of the seed's passage between topologies and the spacetime carried in its gaps. It cannot identify a pulse, select the seed or measure the proposed support ratio from that cut. The above dates constrain the buildup. Establishing a stable electron still requires a persistent localized state, recovery from disturbances and a physical identification of the contact and charge observables.
