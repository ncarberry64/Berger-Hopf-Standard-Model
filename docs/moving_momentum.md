# Momentum required by a moving differential

[Result](BHSM_MOVING_SUPPORT.md) · [Stationary pressure construction](circulation_streams.md) · [Earlier bound](formation_inventory.md) · [Calculation](../src/bhsm/systems/moving_momentum.py) · [Checks](../tests/test_systems_moving_momentum.py)

**The prepared, moving solution balances momentum internally. The tested launches cannot supply the same flow by the assumed elastic transport.** These statements answer separate questions.

## Measure the same paths in the same variables

Use the normalized canonical optical measure of the [transport law](timing_kinetic.md) on the reference sphere. Include all positions and directions. For $y=|z_1|^2$ and reference unit direction $v$, write

$$
 X=\sqrt y\,v_\phi,\quad Y=\sqrt{1-y}\,v_\psi,\quad
 g=(1-y)Y-y X,\qquad E=\langle I\rangle,\quad 2M=\langle gI\rangle.
$$

Here $I=\int P^3 f\,dP$ with reference covector magnitude $P$. The moment $M$ measures how angular momentum is distributed over position. Equal and opposite integrated momenta can leave $M$ nonzero. It has no interpretation as electron mass. The energy variable $E$ applies only to the passing paths. The proper local energy, the total Hamiltonian and the lapse variation $\langle I\sqrt{v^T e^{-Q}v}\rangle$ are distinct. In particular the energy transfer is internal to the coupled calculation. Use the full lapse constraint to test the energy balance.

For first-order amplitudes $a,b$ define $u=(a^2+b^2)/2$. The zero angular Fourier component receives each wave times its conjugate. Exchange of planes with reversal of passage preserves both $E$ and $M$. Consequently both depend on $u$ through order two. The [independent axial solve](BHSM_MOVING_SUPPORT.md) checks this symmetry. The following coefficients multiply $u$. The errors of a smooth power expansion in the two amplitudes start at fourth order for these spatial averages.

| Canonical moment | Rest | Direct quadratic response | Response to the induced metric | Total change coefficient |
|---|---:|---:|---:|---:|
| $E$ | 1408.223561 | −1.999785 | 0 | −1.999785 |
| $\langle XI\rangle$ for equal amplitudes | −5 | +1.000074 | 0 | +1.000074 |
| $\langle YI\rangle$ for equal amplitudes | +5 | −1.000074 | 0 | −1.000074 |
| $M$ | 4.642115 | −16.548645 | +2.507783 | −14.040862 |

For unequal amplitudes the $X$ correction scales with $a^2$ and the $Y$ correction with $b^2$ to the numerical accuracy of the projected solve. The first two angular momenta are balanced separately.

The direct term uses the [quadratic transport](timing_pressure.md) including advection by the first metric perturbation. For the driven mean geometry the new Hamiltonian term is $V=h-\beta\cdot v-v^TQv/2$. Its linear response about the saved distribution has orbital Fourier coefficients

$$
 \delta I_k=\frac{k(4 I_0+X I_{0,X}+Y I_{0,Y})}{2i\sigma-k} V_k.
$$

Thus its orbital mean vanishes on each complete path. $E,X,Y$ have no dependence on the flight angle in their weights. The factor $y$ in $M$ has a second harmonic and detects this additional response. Omitting it leaves an error of 2.507783 in the weighted momentum equation.

## An independent test of what the charged state and geometry require

The shift variation of the Hamiltonian is $-\beta\cdot v$. In the reference orthonormal frame, test the mean shift equation with $\beta=(0,y^{3/2},-(1-y)^{3/2})/2$. This gives $g/2$ on every direction. Reconstruct the other terms directly from the [restored mean solution](deformation_solve.md) and the products of the first-order waves. The entries below are gradients in the sign convention where they sum with the passing momentum to zero.

| Contribution | Gravity | Maxwell | Signed matter |
|---|---:|---:|---:|
| Induced mean | +12.271475 | +0.000742 | +4.588881 |
| Quadratic first-wave products | −0.000061 | −0.000304 | −2.819871 |

Their sum is $+14.040861924$, verified independently of the ray integral. The residual after including the rays is below $7.4\times10^{-10}$. The two rigid angular balances close within $6.1\times10^{-9}$. The two flight quadratures change the total coefficients by less than $5\times10^{-10}$ on the stored geometry. The [charge current test](moving_flux.md) uses moving surfaces instead of whole-parent moments.

## Variable support and time averaging

Define the unnormalized optical inventory $\mathcal A=\langle I^{3/4}\rangle$. The [complete-path transport proof](formation_inventory.md) conserves it under homogeneous Hamiltonian motion, including work by moving elastic reflectors. The specified reciprocal frequency-independent mixing can only increase it. In the coupled collisionless calculation the two terms of its quadratic variation are

$$
 \tfrac34\langle I_0^{-1/4} I_2\rangle=+8.371873559,\qquad
 -\tfrac{3}{32}\langle I_0^{-5/4} I_1^2\rangle=-8.371873559.
$$

The sum vanishes within $6.3\times10^{-11}$. Keeping only the angular mean of the intensity would omit the square of its fluctuating part.

For $0<t<1$ put $C=[1+(1-t^2)^{-2}]/2$. At fixed $y$, the angular mean of $(1-tg)^{-3}$ is $(1-t^2[y^3+(1-y)^3])^{-2}$. The chord bound with $\langle y^3+(1-y)^3\rangle=1/2$ makes the full mean at most $C$. Hölder's inequality gives on each comparable slice

$$
 \mathcal A_{\rm start}^4\le\mathcal A^4\le C(E-2tM)^3,\qquad
 \overline E-2t\overline M\ge(\mathcal A_{\rm start}^4/C)^{1/3}.
$$

The last inequality follows by averaging the linear lower bound after taking the cube root. Use common positive normalized weights and the same phase measure. There is no stationarity or periodicity assumption. The conversion of physical readings back to the common canonical measure matters. Use a single energy normalization throughout.

For the three earlier [launch controls](electron_sky.md) at the smooth reference energy take the previous witness $t=0.01$. The margin is the left side minus the required minimum. Using each starting floor gives upper bounds. Negative rules out the target moments under the stated transport conditions.

| Initial population | Resting margin | Quadratic margin for $a=b=0.010$ |
|---|---:|---:|
| Uniform | −0.045898 | −0.046069 |
| Rigid | −0.019257 | −0.019429 |
| Matched | −0.022053 | −0.022225 |

The change is $[-1.999784893+0.280817238]\,u=-1.718967654\,u$. The benefit of the lower required directional momentum is smaller than the fall in canonical ray energy. An evolving history with these moments has the same conclusion at this order for any averaging window within the expansion. Unknown higher orders limit that inference.

## A separate test for the exact population

Suppose an exact collisionless continuation on the same complete optical paths exists and approaches the saved resting population in $L^1$ in the remote past. For the normalized reference measure,

$$
 |\mathcal A[I]-\mathcal A[J]|\le\langle |I-J|^{3/4}\rangle
 \le \langle |I-J|\rangle^{3/4}.
$$

Continuity and conservation then fix its inventory at the resting value **at every amplitude**. Normalized by the common starting $E_0^{3/4}$, the finite reference gives 0.999825431469. The lowest of the three initial floors is 0.999985811174. Even the permitted mixing during preparation has the wrong sign to reach that full population. The normalized difference exceeds 0.00016037. This difference measures a moment of the intensity. It gives no missing energy or particle mass.

The exact statement is conditional on the transport assumptions, the stated past limit and the inventory separation. The quoted resting value comes from numerical quadrature. This argument leaves open a different moving history with the same low moments, initial flows outside the tested set, or a derived exchange with another sector. A momentum transfer alone does not demonstrate such an exchange.
