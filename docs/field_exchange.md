# Where the angular momentum goes

[Joint result](BHSM_MOMENTUM_EXCHANGE.md) · [Calculation](../src/bhsm/systems/field_exchange.py) · [Driver](../scripts/bhsm_field_exchange.py) · [Numerical record](../artifacts/systems/field_exchange.json) · [Coefficients](../artifacts/systems/field_exchange.npz) · [Charged transport](charged_exchange.md)

**The electromagnetic field carries angular momentum across both moving boundaries. Its reaction on the charged columns helps the high region and works against the low region in the reference trial.** The whole-surface angular constraint nearly cancels while the charged pattern continues to change. Neither cancellation nor an increase of pressure by itself supplies restoration.

## One slice, two rotations

Use the same occupied history, [proper-volume cuts](two_cap_charge.md), [passing distribution](passing_regions.md) and normal observers as at the [preceding checkpoint](BHSM_TWO_CIRCULATIONS.md). Work through degree four in the three disturbances, with one active angular coordinate. Use the actual signed components along $K=\partial_\phi,\partial_\psi$ in that order, including the coordinate lever arms. The charged state has positive whole $\phi$ and negative whole $\psi$ momentum. The stationary passing distribution has the opposite signs. A positive change to a negative component weakens its magnitude.

Except where noted, $\Delta$ is the second mean minus the first mean for two intervals of $2\pi$ in volume-averaged normal proper time. Use all three reference magnitudes divided by 16 with phases $(0.4,-0.7,1)$ radians. The absolute residuals reported below refer to these **changes**. They do not bound errors in the underlying fields.

### Vary the shift before integrating over latitude

The [local variation](../src/bhsm/systems/sixth_local.py) has integrand $H_{\rm spin}+H_M-L_g$. For a shift variation $\delta b=f(y)K$, the negative variation of each contribution on an angularly averaged slice is

$$
  \int_0^1(fJ+f'H)\,dy,\qquad
 J=-K^i\partial_{b^i}\mathcal L-(\nabla_i K^j)\partial_{\nabla_i b^j}\mathcal L,
 \qquad H=-2\sqrt{y(1-y)}K^j\partial_{\nabla_r b^j}\mathcal L.
$$

Here $\mathcal L$ denotes the indicated signed integrand. The geometry term uses the full kinetic action with inverse lapse. The signed spinor term includes the [rotation of the moving frame](deformation_spin.md), both occupations and the mechanical vector potential. Differentiation precedes angular projection and retains the solved mean at each degree. The Maxwell and passing terms require only $J$, given respectively by $K\cdot(D\times B)/\lambda$ and the angular moment of the transported canonical intensity. With $f$ approaching the indicator of an interval, the constraint requires

$$
 J_g^{\rm int}+J_M^{\rm int}+J_s^{\rm int}+J_o^{\rm int}
  =[H_g+H_s]_{\rm left}^{\rm right}.
$$

The edge is evaluated at its displaced latitude. Expanding its **value** uses the first and second derivatives. The volume integrals use the values and first derivatives at the edge instead. The right side is a spatial boundary term on one slice. It carries no interpretation as a time-integrated flux. The gravitational split is tied to this action, gauge and foliation.

A second check uses [Gauss's law](coupled_shift.md). The Maxwell rotation equals the integral of $D\cdot\mathcal L_K A/\lambda+\rho A(K)$ less the jump of $2\sqrt{y(1-y)}D_r A(K)/\lambda$ across the interval. The potential term cancels its counterpart in the signed mechanical rotation. The difference between this mechanical rotation and the spinor shift response is kept as the moving-frame correction. At primary order 24 the largest Gauss identity discrepancy among the sharp regions is below $1.4\times10^{-18}$.

### Whole-surface change

| Contribution | Order 16, $\phi$ | Order 24, $\phi$ | Order 24, $\psi$ |
|---|---:|---:|---:|
| Passing | $+7.78914\,10^{-9}$ | $+7.78632\,10^{-9}$ | $+5.39\,10^{-19}$ |
| Signed spinors | $-7.78374\,10^{-9}$ | $-7.78091\,10^{-9}$ | $-1.57470\,10^{-12}$ |
| Maxwell | $-5.15044\,10^{-12}$ | $-5.15125\,10^{-12}$ | $+1.57462\,10^{-12}$ |
| Geometry | $-2.49430\,10^{-13}$ | $-2.49302\,10^{-13}$ | $-1.78\,10^{-26}$ |
| Sum before rounding | $+2.47\,10^{-16}$ | $+1.49\,10^{-16}$ | $-8.38\,10^{-17}$ |

All four terms enter once. The oriented change of the **passing** component here is a loss along its original active direction.

For every nonzero mixture up to one sixteenth of each reference, both resolutions give $\Delta J_{o,\phi}>0$, $\Delta J_{s,\phi}<0$ and

$$
 |\Delta J_{g,\phi}|+|\Delta J_{M,\phi}| < 0.01\Delta J_{o,\phi}.
$$

The [rational tests](../src/bhsm/systems/sixth_direction.py) check both signs of each absolute value, all phases, and independent 1% variations of real and imaginary entries of each Hermitian change matrix before combining terms. The proof applies to these measured fourth-degree polynomials. Small net changes in field momentum are compatible with substantial transmission through the fields.

## Spatial resolution of the constraint

The sharp regions use 96 Legendre functions for local fields and 72 for the passing profiles. At order 24, the high core's $\phi$ change in passing momentum is $+7.381\times10^{-7}$ and the adjacent band's is $-7.977\times10^{-7}$. The low core's $\psi$ change is $-7.089\times10^{-9}$ and its adjacent band's is $+2.765\times10^{-8}$. The metric boundary changes in the cores are respectively $+7.306\times10^{-7}$ and $-3.755\times10^{-9}$. The spin boundary changes are $+2.367\times10^{-10}$ and $-7.231\times10^{-10}$.

The high core's $\phi$ constraint residual changes from $+2.34\times10^{-9}$ at order 16 to $-5.53\times10^{-10}$ at order 24. The largest absolute residual of any sharp-window change at order 24 is $7.86\times10^{-10}$. Reducing only the passing profile count to 56 changes the readings by at most $7.91\times10^{-12}$ there. A sharp boundary probes shifts beyond the solved radial basis.

Two independent smooth alternatives keep each region's proper-volume share. Put $x=y$ on the high side and $x=1-y$ on the low side. For each slice choose the scalar $\eta$ in each window by integrating the proper volume, before evaluating any angular moment.

- For the first choice use $x^k[1+\eta(1-x)]$ with $k=9,4$ for the narrow and wide regions.
- For the second use Bernstein functions $B_j=\binom{19}{j}x^j(1-x)^{19-j}$ with weights one for $j>m+1$, $1/2+\eta$ for $j=m,m+1$, zero otherwise. Use $m=17,15$ respectively.

The absolute bounds on $\eta$ are below 0.006 in the retained calculation. Both pairs of nested weights, their differences and the complementary weight are nonnegative. For these polynomial tests replace an edge jump by $-\int f'H\,dy$. Neither choice uses a larger field basis or forces a constraint to vanish. At order 24 all their shift residual changes lie below $1.5\times10^{-16}$. The high passing change remains positive and the low negative in the reference trial. The low magnitude moves to $1.036\times10^{-7}$ and $9.589\times10^{-8}$ respectively, a strong dependence on the radial measurement. Even its sign depends on the initial mixture. A resolved integral does not establish pointwise convergence.

## Electromagnetic torque and transport

Use [the same canonical Maxwell equations](deformation_maxwell.md), $E=F e^Q D+b\times B$, $\mathcal H=F e^Q B-b\times D$, with $F=1+h$. For signed charge density $\rho$ and coordinate charge current $U$, they give $\dot D=\operatorname{curl}\mathcal H-\lambda U$, $\dot B=-\operatorname{curl}E$ and $\mathrm{div}D=\lambda\rho$. Forming the derivative of the Poynting rotation and averaging the two angles yields

$$
 \dot J_M+\partial_y P_M=T_g+T_s,\quad
 P_M=-\frac{2\sqrt{y(1-y)}}{\lambda}
 \left\langle D_r E(K)+B_r\mathcal H(K)\right\rangle,
$$

$$
 T_g=-\lambda^{-1}\left\langle D\cdot\mathcal L_K E+B\cdot\mathcal L_K\mathcal H\right\rangle,
 \qquad T_s=-\langle(\rho E+U\times B)\cdot K\rangle.
$$

Terms that are total angular derivatives integrate to zero. The two derivative terms in $T_g$ reduce to the explicit angular dependence of the field Hamiltonian through the geometry. They vanish in the passive angle. The [charged calculation](charged_exchange.md) obtains the opposite torque using the time derivative of $A$ and the gradient of $V$ independently.

For each edge include $-P_M+\dot y_{\rm edge}J_M$ with the outward orientation. Integrate each optical-time rate from the past where the disturbances vanish, then take the same successive normal-time means of the cumulative impulses. Entries below are in $10^{-12}$ model units at order 24.

| Region and axis | Field change | Inflow | Moving edge | From geometry | From charges |
|---|---:|---:|---:|---:|---:|
| High core $\phi$ | +0.359 | +1137.723 | −0.106 | +0.368 | −1137.625 |
| High band $\phi$ | −0.793 | −515.936 | −0.016 | +0.642 | +514.516 |
| Low core $\psi$ | −0.306 | +297.013 | −0.005 | 0 | −297.315 |
| Low band $\psi$ | +0.159 | −3.881 | −0.020 | 0 | +4.059 |
| Whole $\phi$ | −5.151 | 0 | 0 | +0.845 | −5.996 |

The maximum unrounded electromagnetic discrepancy is $5.32\times10^{-19}$ in the original units at order 24. The positive reaction on charged $\phi$ in the high region partially opposes its angular loss. The positive reaction on charged $\psi$ in the low region makes its negative angular momentum weaker. In this trial the field passes momentum into both regions without renewing both directions of the original charged pattern. A long-lived state beyond this weak one-axis history remains open.

## Replay

With the inputs and one-thread environment of the [preceding study](BHSM_CONTINUE.md#continue-with-both-circulation-regions), run

~~~powershell
python -B scripts/bhsm_field_exchange.py --check
python -B -m pytest -q --noconftest -p no:cacheprovider tests/test_systems_field_exchange.py
~~~

The tests also read the independent charged record. The archive includes stationary values and independent signed products for each window. The separate Maxwell arrays use the nonconstant products only. The tabulated residuals are checks of the model equations. No empirical particle identification or measurement is used.
