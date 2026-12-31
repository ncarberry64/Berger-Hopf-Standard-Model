# Transport through the moving edges and torque inside them

[Physical result](BHSM_MOMENTUM_EXCHANGE.md) · [Passing profiles](../src/bhsm/systems/sky_exchange.py) · [Moving cuts](../src/bhsm/systems/torque_budget.py) · [Balances](../artifacts/systems/torque_budget.json) · [Returns](../artifacts/systems/return_exchange.json)

## Separate transport from torque

Use the canonical phase measure of the [previous passing calculation](passing_regions.md). The unit reference momentum has components $v=(v_r,v_\phi,v_\psi)$ at $y=|z_1|^2$. In optical time $t$ the normalized null Hamiltonian and radial ray speed are

$$
L^2=v^\mathsf{T}e^{-Q}v,\qquad
\mathcal H=(1+h)L-\beta\cdot v,\qquad
\dot y=2\sqrt{y(1-y)}
\left((1+h)\frac{(e^{-Q}v)_r}{L}-\beta_r\right).
$$

Here $h$ is the lapse perturbation, $Q$ the strain and $\beta$ the shift. In the canonical integral use
$X_\phi=\sqrt y\,v_\phi$ and $X_\psi=\sqrt{1-y}\,v_\psi$. Those factors distinguish angular momentum from the previously measured unit-tangent flow. The optical normalization already accounts for common dilation.

For $f=X_\phi,X_\psi,\mathcal H$ take the corresponding density $J_f=\langle I f\rangle$ and flux $F_f=\langle I f\dot y\rangle$, with $I$ the transported brightness. Integrate the Hamiltonian transport equation over the other coordinates and momenta. Angle derivatives integrate to zero on the closed surface. This leaves

$$
\partial_t J_f+\partial_y F_f=T_f,\qquad
(T_\phi,T_\psi,T_{\mathcal H})=
\big(-\langle I\partial_\phi\mathcal H\rangle,0,
\langle I\partial_t\mathcal H\rangle\big).
$$

The $\psi$ torque vanishes by symmetry. Evaluate $F$ from the radial speed and $T$ from the lapse, shift and strain derivatives independently of the change in $J$. The optical energy equation measures work separately. On the whole surface the order-24 change in mean canonical passing energy is $-4.31283\times10^{-9}$ with a work discrepancy of $-2.66\times10^{-18}$. Local normal energy has a different weighting.

For a cap $C$ with moving edge $b(t)$, set $\sigma=-1$ above the cut and $+1$ below it. The pole has zero flux. Then

$$
\frac{d}{dt}\int_C J_f\,dy
=\int_C T_f\,dy+\sigma\left(\dot b J_f-F_f\right)_{y=b}.
$$

Determine $b$ from the cap’s fraction of total proper volume without using the transport. The upper background edge is about 0.900053, the lower one its reflection, with wider edges from twice the original latitude widths. Write $b=b_0+\delta_2+\delta_4$ through degree four in the angular means. The stationary radial flux and torque vanish. Retain $F'_2\delta_2$ in the edge flux, $\dot\delta_2(J_2+J'_0\delta_2)+\dot\delta_4 J_0$ in the fourth-degree sweep and $\sigma\delta_2 T_2$ in the integrated source. Compute the storage integral separately with its own moving endpoints.

As a check, project onto $P_l(2y-1)$ before applying any cut. For an exponential time factor with $w=-i\omega_p$ the residual is

$$
\frac{wJ_l-T_l}{2l+1}
-2\sum_{\substack{k<l\\ k+l\ \mathrm{odd}}}F_k.
$$

At order 24 the largest launch-weighted absolute angular residual over the first 44 tests is $2.04\times10^{-16}$ on an absolute scale of $6.11\times10^{-4}$. This tests the transport equation integrated against smooth polynomials. A sharp edge probes additional modes.

## Two different ways to count a return

Let $\tau$ be volume-weighted mean normal proper time and $P=2\pi$. For storage $A$ the second mean minus the first is

$$
\Delta A=\frac1P\left(\int_P^{2P}A\,d\tau-\int_0^P A\,d\tau\right)
=\int_0^{2P}\left(1-\left|\tau/P-1\right|\right)\frac{dA}{d\tau}\,d\tau .
$$

Use one optical-time primitive for each rate, dividing by $w$ before applying the normal-time means. Include the perturbation of the clock and the endpoints. An arbitrary constant cancels. Removing the triangular weight gives the actual endpoint impulse instead. In the [return calculation](../src/bhsm/systems/return_exchange.py) the reconstructed normal-time series must agree with both quantities. Sign changes are bracketed at 1024 and 4096 subdivisions. This resolves the observed changes, without excluding an unresolved double crossing.

Use initial reference amplitudes divided by 16 and phases $(0.4,-0.7,1)$. Project the upper passing motion along $-\phi$ and the lower along $+\psi$. The following are differences of successive means through fourth degree at order 24 with 72 passing profiles, in $10^{-9}$ model units.

| Pair | Crossing | Moving edge | Torque | Residual | Change |
|---|---:|---:|---:|---:|---:|
| Narrow | −731.40384 | −1.16993 | −12.60309 | −0.00106 | −745.17792 |
| Wider | +90.15033 | −0.47336 | −9.55515 | +0.00199 | +80.12381 |
| Added bands | +821.55417 | +0.69657 | +3.04793 | +0.00305 | +825.30172 |

The inner contribution to the bands is minus the narrow transport, $+732.57377$. The outer contribution is the wider transport, $+89.67697$. Their signs describe convergence onto the bands. In raw components the upper $\phi$ change is $+738.089$ and the lower $\psi$ change is $-7.089$. The latter differs in sign from the lower unit-tangent flow result. Both the angular lever arm and the choice of radial weights matter.

At primary orders 16 and 24, matched optical grids $50^2\times72$ and $62^2\times104$ and profile counts 56 and 72, the [phase bounds](resolution_windows.md) show outward net transport from the narrow pair exceeding four fifths of its loss, adverse torque there and inward transport through the outer edge of the bands. The comparisons allow independent 1% component changes to the computed matrices for nonzero mixtures of up to $1/16$ of each reference magnitude. At $1/64$ the nominal order-24, 72-profile polynomials retain the two transport signs, narrow loss and adverse torque in all 194 neighboring pairs of 195 intervals. The four-fifths bound was tested only on the initial comparison. No claim extends these inequalities to the omitted orders.

## Independent release

Replay the [finite history](finite_regions.md) with 64 steps per optical circuit and two additional samples for interpolation. Verify the original digest of all 131 slices in both analyses. The [passing calculation](../scripts/bhsm_live_exchange.py) uses the finite nonlinear grid $25^2\times52$. The [matter calculation](../src/bhsm/systems/live_matter.py) differentiates the spin Hamiltonian in the direction of the azimuthal variation of the geometry with spinors and potentials held fixed. It constructs the Lorentz torque separately from the displacement and magnetic field. Measure the Maxwell stress and the charged transport on the same moving cuts. See the [charged](charged_exchange.md) and [field](field_exchange.md) identities.

The following integrals use the **unweighted** transport rate over the full two intervals, with the passing and charged pair each in its own stationary sense. The two middle columns separate the signs of each summed rate in original model units.

| Pair | Sign changes | Positive impulse | Negative impulse | Net transport | Positive time |
|---|---:|---:|---:|---:|---:|
| Passing | 8 | $+2.993405\times10^{-4}$ | $-3.002204\times10^{-4}$ | $-8.79930\times10^{-7}$ | 55.76% |
| Charged | 8 | $+1.175782\times10^{-4}$ | $-1.173923\times10^{-4}$ | $+1.85939\times10^{-7}$ | 52.21% |

Positive duration alone cannot tell which impulse wins. The individual lower passing reversal count is sensitive to resolution. The raw signs count transfers of signed moments and cannot establish that particular rays return. A positive charged transport impulse can coexist with negative transport in the comparison of means.

At 32 passing profiles and degree-seven interpolation the finite narrow passing change is $-752.62725\times10^{-9}$ and its moving-edge transfer is $-746.56691\times10^{-9}$. The change is within 1.00% of the fourth-degree result. The narrow residual is $6.59\times10^{-9}$, with magnitude rising to about $5.14\times10^{-8}$ at 44 profiles. Variation of profile count from 20 to 44 preserves the main direction but exposes radial sensitivity. The charged pair mean balance has residual $4.36\times10^{-13}$ at 96 profiles. The inherited finite constraint diagnostic reaches $1.76\times10^{-7}$. These different residuals check different equations and cannot serve as error bars on the physical effect.

[Finite passing data](../artifacts/systems/sixth_live_exchange_24.json) · [Finite matter data](../artifacts/systems/sixth_live_matter_24.json) · [Cross-check](../scripts/bhsm_exchange_audit.py) · [Reproduction](BHSM_CONTINUE.md#continue-with-momentum-exchange)
