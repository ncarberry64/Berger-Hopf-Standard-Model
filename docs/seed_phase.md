# Can travel around the two angles keep the restoring force positive?

[Seed study](BHSM_SEED_FLOW.md) · [Free radiation modes](formation_gravity.md) · [Orbit projection](formation_selection.md) · [Calculation](../src/bhsm/systems/seed_phase.py) · [Checks](../tests/test_systems_seed_phase.py)

**A rotating pattern can keep moving while adding no new preference for circulating paths.** Two rotating patterns can transfer angular momentum between the geometry and the rays. Their relative phase determines which part of the beat helps a distorted loop. No free mixture of the two cubic frequencies can keep a strictly positive increment bounded away from zero at all late times.

These are second variations of the collisionless orbit mean relative to its own initial value. As in the [standing release](formation_selection.md#what-the-pressure-test-actually-guarantees), a positive aligned contribution to stiffness still has to exceed the surface cost. An initial angular bias, collisions, continuous forcing and nonlinear changes of frequency would require separate tests.

## Which phase is free?

Use a complex spatial polynomial $P_{mn}$ with longitude factors $e^{i(m\phi+n\psi)}$ and mean square $1/8$ for either real quadrature. The relative lapse is $\operatorname{Re}(h(t)P_{mn})$ with spatial response $\operatorname{Re}(u(t)P_{mn})$. Use $h,u$ for the first-order coefficients. Each may contain both senses of travel at both [free frequencies](formation_gravity.md#two-frequencies-and-a-release-with-no-initial-field-change),

$$
 h(t)=\sum_{\nu=\pm}\big[a_\nu e^{-i\omega_\nu t}+b_\nu e^{i\omega_\nu t}\big],
 \qquad \omega_\nu^2=(22+\nu\sqrt{349})/5 .
$$

Multiply each term by $U_\nu=-5/(13-\omega_\nu^2)$ for $u$. The complex amplitudes allow independent time phases for the sine and cosine components. Apply the formulas separately to each distinct longitude pair before summing. The two quadratures of a **single** pair must first be combined coherently.

Vanishing initial density, momentum and directional stress force $u=\dot u=h=0$. The two spatial ratios differ, so the first and third conditions set both $a_\nu+b_\nu=0$. The second leaves only a common complex multiple of the old standing release. A genuine traveling wave therefore needs additional initial information in the lower moments or later forcing. Simply choosing a different orientation of a hidden third angular moment cannot launch it.

## What changes under reversal of travel?

Write $\Delta$ for the difference from $t=0$, and define

$$
 E=|\dot u|^2+13|u|^2,\qquad L=\operatorname{Im}(\bar u\dot u).
$$

For signed flight frequency $r=\pm1,\pm3$, put $j=|r|$, $c_1=5$ and $c_3=-5$. The complex version of the first-order angular response is

$$
 A_r=c_j\left[h+ju+\frac{i}{r}(\dot h+j\dot u)\right],
 \qquad \dot A_r+irA_r=irh .
$$

In general $A_{-r}$ differs from $\overline{A_r}$. The Liouville projection still uses $\partial_t|A_r|^2=2r\operatorname{Im}(\bar h A_r)$. Substituting the four responses and using $\ddot u+13u+5h=0$ gives

$$
 \Delta|A_{\pm1}|^2=5\Delta|h|^2-\Delta E\ \pm2\Delta L,\qquad
 \Delta|A_{\pm3}|^2=3\Delta E-5\Delta|h|^2\ \mp18\Delta L .
$$

For example $\dot L=5\operatorname{Im}(\bar h u)$ and $\dot E=-10\operatorname{Re}(\bar h\dot u)$. The odd parts of the two amplitude changes have ratio $-9$.

The [angular label derivatives](formation_selection.md#compute-the-orbit-mean-without-choosing-a-second-order-metric) act separately on each of the four signed flight powers $W_r$. For $\chi=X+Y$, equal power and a common complex time function over the four highest Hopf harmonics of $H_+$ give

$$
 B=-\frac58\Delta|h|^2+D\chi^2-\frac{15}{2}\Delta L\,\chi^3,\qquad
 D=\frac{15\Delta|h|^2+6\Delta E}{8}.
$$

The signed cubic term drops out of the aligned real static shape slopes by reflection. It can still change angular transport. A full delay stability test for a circulating state would need its response out of phase as well.

## Where the angular momentum goes

In the uniform label measure on the diamond the energy change is $\Delta E/4$. For either angle the signed change on $H_+$ is $-3\Delta L/4$, using $\langle X\chi^3\rangle=\langle Y\chi^3\rangle=1/10$. All three are relative to the background intensity $I$ per squared perturbation amplitude.

For **one** normalized pair the ray angular change is $-(m,n)\Delta L/2$. To see it directly, the first-order optical energy density divided by $I$ is $20\operatorname{Re}(uP_{mn})$. Multiply by the negative longitude gradient of $\operatorname{Re}(hP_{mn})$ and integrate. The resulting torque is $-(m,n)\dot L/2$. The [Einstein kinetic term](selection_joint.md#gravitational-equations-and-constraints) is $-3\dot U^2/\gamma$ for real spatial perturbation $U=\operatorname{Re}(uP_{mn})$. The rotation generator is minus canonical momentum times the angular derivative. Since $\gamma I=3/2$, its normalized contribution is $4\langle\dot U\partial_{\phi,\psi} U\rangle=(m,n)L/2$. Its change exactly balances the ray contribution. The mean weight of either angle on $H_+$ is $3/2$, giving the earlier result.

Only changes are fixed by this calculation. A rotating wave with $L(0)\ne0$ needs a compensating initial inventory on a globally balanced parent. Subtracting the initial orbit mean does not remove that obligation. Stationary mixed spatial patterns can also carry other rotation generators beyond these two projections. Full second-order constraints are outside this test.

## The phase criterion and its limitation

For a single traveling frequency, $h=a e^{-i\alpha t}$ and $u=U h$. All four $|A_r|$ are constant, so $B=0$ relative to the starting orbit mean, even though $L=-\alpha U^2|a|^2$ can be large.

For two traveling frequencies let $h=a e^{-i\alpha t}+b e^{-i\beta t}$, with $\alpha=\omega_-$ and $\beta=\pm\omega_+$. Write $q=U_-$, $r=U_+$ and $R=\operatorname{Re}(\bar a b e^{-i(\beta-\alpha)t})$. Then

$$
 \Delta|h|^2=2\Delta R,\quad
 \Delta E=2qr(13+\alpha\beta)\Delta R,\quad
 \Delta L=-qr(\alpha+\beta)\Delta R,\quad
 D=\frac{15+6qr(13+\alpha\beta)}4\,\Delta R .
$$

The coefficient is positive in both cases. For nonzero amplitudes and folded initial phase $\delta=\arg(\bar a b)\in[-\pi,\pi]$, the fraction of a beat with $D>0$ is $|\delta|/\pi$. Only initially opposed phases keep the increment nonnegative throughout the beat. Even then the increment vanishes every beat.

| Relative travel | Beat period | $D/\Delta R$ | $b/a$ for $u(0)=0$ | $b/a$ for $\dot u(0)=0$ |
|---|---:|---:|---:|---:|
| Same sense | 3.08340 | 13.32737 | −0.39426 | −0.11260 |
| Opposite senses | 1.71340 | 10.42263 | −0.39426 | +0.11260 |

At initially opposed phases, $L(0)=0$ requires one of the two ratios $-q/r$ or $-\alpha q/(\beta r)$. The positive ratio in the last row would instead start in phase. The half-beat controls in the numerical record use $a=1$ and $u(0)=0$ purely to compare signs and angular reaction. Neither the initial alignment nor this ratio follows from free evolution.

There is a stronger obstruction independent of phase choices. All independent combinations of these cubic components have only two free temporal phases. Their ratio is irrational. Arbitrarily late times return both phases as close as desired to their initial values. Every projected increment above is a continuous function of those phases and vanishes at that initial point. Thus **a positive lower bound on the generated restoring increment is impossible** for the free system. A persistent positive margin must come from an already biased orbit mean or a physical process changing it beyond this recurrent comparison. This argument concerns the perturbative coefficients. It does not bound the long-time error of a nonlinear trajectory or exclude stability of a driven moving layer.
