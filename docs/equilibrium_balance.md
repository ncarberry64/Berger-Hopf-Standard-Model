# What can change while the charge pattern persists?

[Study](BHSM_EQUILIBRIUM.md) · [Flow reconstruction](equilibrium_memory.md) · [Ledger](../src/bhsm/systems/equilibrium_balance.py) · [Disturbances](../src/bhsm/systems/equilibrium_probe.py) · [Tests](../tests/test_systems_equilibrium.py)

## Track the available margin

Use the [signed level budget](motion_path.md#what-falling-energy-can-protect). The symbol $g$ here is the weight of the +6.5 level, $p$ the total positive weight, $s$ the +7.5 weight and $B_-$ the excess depth of the negative levels. Put $M=4(G-0.625)$ for the lower bound $g\ge G$. For changes from one initial state, define $L$ as accumulated angular and shear mixing and $C$ as the sum of recorded numerical energy changes. Then

$$
 M=30p-13-\mathcal H-0.111-B_--2s-2.5,\qquad
 M-M_0=L-C-(\Delta B_-+2\Delta s-30\Delta p).
$$

On the finer reconstruction $M_0=0.058618$. The accumulated adverse transfer is 0.079945 and mixing is 0.303600. The margin stays positive at trip ends with minimum 0.055858 and final value 0.282272. It fell by 0.029916 from 1107 to 1152. Monotone accumulation would be an unsafe inference.

For exact future motion starting from the estimated endpoint at 1152, a sufficient condition for continuing protection is

$$
 \Delta B_-+2\Delta s-30\Delta p-L\ \le\ 0.28227
$$

at every subsequent time. Allow for numerical errors when testing it. Even with no future mixing, a change of 0.0094 in $p$ toward negative levels with $B_-$ and $s$ fixed would nearly exhaust this bound. The direct measured $g=0.837725$ exceeds its energy floor $G=0.695568$. Failure of the floor alone cannot establish loss of charge.

## How soon could protection fail?

An independent bound uses only the measured population, the energy cap and the interaction matrices. Write $g=\sin^2\theta$, $0\le\theta\le\pi/2$, $P$ for the projector onto +6.5. From the column equation $i\dot c=(E+V)c$ and $[P,E]=0$,

$$
 |\dot g|\le2\sqrt{g(1-g)}\|(1-P)VP\|,\qquad
 |\dot\theta|\le\|(1-P)VP\|.
$$

Use continuity at the ends. The lowest retained level is −26.5, so $F\ge66g-53$. By the [moving energy estimate](motion_speed.md#budget-for-a-moving-generator), with $x,y,u$ the angular, strain and Maxwell norms,

$$
 0.5x^2+0.25y^2+0.6u^2\le\mathcal H+0.42+53-66g=B^2 .
$$

Only the off-diagonal column matters. Stack the corresponding rows of the spin, pressure and transverse magnetic matrices with their physical scales divided by $\sqrt{0.5},\sqrt{0.25},\sqrt{0.6}$ respectively. The largest singular value bounds the combined linear term per unit $B$. Include the strain times scalar-density term by the triangle inequality. For the remaining bilinear terms of size $c_1xu+c_2yu$ apply Cauchy–Schwarz then $2ab\le a^2+b^2$. The [same vertex estimates](../src/bhsm/systems/motion_speed.py) with $iP$ extract the off-diagonal norms. Mass plus electric, linear and quadratic coefficients are at most 0.001995, 0.105766 and 0.000918 numerically. Use rounded upper values

$$
 |\dot\theta|\le v(g,\mathcal H)=0.002+0.106B+0.001B^2.
$$

With $\mathcal H\le8.50$, a crossing of 0.625 between samples would require more angular travel than $v(0.625,8.50)T/(2N)$ from the nearer endpoint at $N=384$ cells per trip. More precisely, subtract this distance from the smallest measured angle after allowing $10^{-6}$ in population. The lower estimate is $g>0.8180$ through all new trips. This argument does not use the integrated rate quadrature. It assumes the reported samples and energy cap. The allowance covers output precision, without bounding accumulated trajectory error.

Starting at 1152 with $\mathcal H\le8.19$ and $g_0$ recomputed from the normalized column, the earliest possible crossing obeys

$$
 \Delta t\ge\int_{\arcsin\sqrt{0.625}}^{\arcsin\sqrt{g_0-10^{-6}}}
 \frac{d\theta}{v(\sin^2\theta,8.19)} .
$$

A lower sum using 1024 left endpoints gives 0.6404 optical time units, or just over 0.1019 trip. The integrand increases with angle. This is a short forward guarantee under the bounds, without advancing another trajectory. Simultaneously the [incoming mismatch estimate](equilibrium_origin.md) gives a minimum gap of 0.03641 with rate of change bounded by 26.635. Thus at least 0.00136 optical time of further mismatch and $3.60\times10^{-8}$ more mixing are expected even with arbitrary local velocity adjustment. Protected charge and active exchange can coexist.

## Follow the energy through the parent

The [measured exchange](../artifacts/systems/equilibrium.json) records net work into the parent as mixing plus its change in stored energy. Over 865–1152, in optical units,

$$
 0.204597 = 0.301432_{\rm\ angular}+0.002168_{\rm\ shear}-0.099002_{\rm\ storage\ draw}
$$

up to rounding. The parent returned energy on 135 individual trips and in three of eight aligned 36-trip blocks. Each of four aligned 72-trip blocks received net energy. The first 144 trips mixed 0.145975, the last 144 mixed 0.157624. The difference between reconstructed live-energy change and minus mixing, after the numerical adjustments, is below $6\times10^{-9}$. These are exchanges with the retained parent. They do not measure flux across a separate local envelope.

## Disturb the release, keeping total energy fixed

From the matched reconstruction at 864, rotate the magnitudes at +6.5 and +8.5 by $\pm0.01$ radians preserving phases, or add $\pm0.01$ to the first nonrigid material velocity. Use the [transparent adjustment](equilibrium_memory.md) to offset the change in energy at fixed instantaneous transparent shift. Keep the old incoming history. The comparison is with the undisturbed 192-cell matched path for 144 trips. These are chosen finite tests. The signs label the direction of the disturbance.

| Disturbance | RMS difference in +6.5 share, first → last 36 | RMS difference in trip mean differential, first → last 36 |
|---|---:|---:|
| Column + | 0.001039 → 0.000193 | $6.68\times10^{-7}$ → $6.79\times10^{-7}$ |
| Column − | 0.000915 → 0.000163 | $6.82\times10^{-7}$ → $6.93\times10^{-7}$ |
| Layer + | $8.00\times10^{-8}$ → $3.38\times10^{-8}$ | $1.01\times10^{-8}$ → $7.54\times10^{-10}$ |
| Layer − | $7.98\times10^{-8}$ → $3.44\times10^{-8}$ | $1.01\times10^{-8}$ → $7.23\times10^{-10}$ |

In both column tests the contrast discrepancy decreased between the first and last blocks while the live-energy difference grew past 0.006 RMS. After a material disturbance the field discrepancy shrank by more than 92%, while the small contrast discrepancy grew. All four retained positive sampled charge contrast above 0.67. Different observables recover to different degrees. Nonlinear stability of the combined pattern, including its radius, is open.
