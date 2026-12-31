# Charge crossing the moving differential

[Deformed charge zero](deformation_marker.md) · [Conventions for the charged field](deformation_spin.md) · [Observer comparison](electron_observer.md) · [Calculation](../src/bhsm/systems/moving_flux.py) · [Tests](../tests/test_systems_moving_flux.py)

**The two charged populations continue to cross the contour where their signed densities cancel.** During the growing bend most of the crossing cancels upon integration. The smaller net transport reduces the separation of charge. The full parent remains neutral. An electric displacement crossing the contour, as in the [relative winding calculation](electron_knot.md), is a separate measurement.

## What a moving cut can contain

Use the smooth winding-five opposed pair with the [saved quadratic deformation](deformation_solve.md). The instantaneous amplitude $a$ is the magnitude of the largest first-order charged coefficient on either axis, with equal amplitudes. Write $\rho$ for canonical added-minus-removed density on the solver slice. Its integral includes the round angular mean and $dy$. Physical electric sign is applied separately. The common factor $s^{-3}$ for the normal observer preserves the sign on this regular slice.

For every region $U$ on this slice,

$$
 \int_U\rho \le Q_+ = \int\max(\rho,0).
$$

The near-midpoint graph bound in the [quadratic snapshot](electron_knot.md) makes $y>Y(\phi,\psi)$ this maximizing region, with $Y$ the zero of the slice-normal density. It need not be a round region or a material contact. A fall of $Q_+$ limits separation on this slice even if an alternative enclosure is chosen. This alone gives no threshold for survival of an excitation.

At $y=1/2$ let $g=\rho_0'$, and write $Y=1/2+a d+O(a^2)$. On a common slice any nearby graph has charge

$$
 Q_U = Q_0+a^2\left[\int_{1/2}^1\langle\rho_2\rangle dy+
 \frac{\langle\rho_1^2\rangle-\langle(\rho_1+gd)^2\rangle}{2g}\right]+O(a^3).
$$

Angle brackets average over both angles. The normal choice $d=-\rho_1/g$ maximizes the bracket. The old interior contribution is $-0.46483672756$ and the moving-cut contribution is $+0.15029628499$. Reconstructing the fields yields $Q_0=0.96872199208$ and $Q_{+,2}=-0.31454044257$. The [earlier marker](deformation_marker.md) gives coefficients $-0.31453387342$, $-0.31454026280$, $-0.31454044257$ across its three field resolutions. Only the finest stores the complete field packet used below.

## Independent current measurement

With $j$ the tetrad current per reference volume, $Q$ the trace-free strain, $h$ the optical lapse perturbation and $\beta$ the shift, the [Dirac Hamiltonian](deformation_spin.md) gives the reference flux

$$
 F=(1+h)e^{-Q/2}j-\beta\rho .
$$

For coordinate flux multiply its components by $2\sqrt{y(1-y)}, 1/\sqrt y, 1/\sqrt{1-y}$ respectively. Positive influx to $y>Y$ per optical time is

$$
 \Phi = \left[F^y-F^\phi Y_\phi-F^\psi Y_\psi-\rho\,\dot Y\right]_{Y}.
$$

The first harmonic of the proper signed current normal to this moving world tube is the first variation of $\Phi$ divided by $S(1/2)^3$, in units of occupation per $2\pi^2R^3$. The unperturbed normal current vanishes and the radial conversion at the midpoint is one. At order two the angle-averaged coordinate flux in integrated charge units per optical time is

$$
 \langle F_2^y\rangle +\langle d\,\partial_yF_1^y\rangle
 -\langle F_1^\alpha\partial_\alpha d\rangle
 -\langle(\rho_1+gd)\dot d\rangle,\qquad \alpha=\phi,\psi.
$$

The term proportional to $d\partial_\alpha d$ has zero mean by periodicity, as does a derivative of the second-order location against the stationary angular current. The background radial current vanishes everywhere. Include the lapse, shift, and inverse-triad variations in both orders of $F$.

## Two observer choices

For the second graph determine the zero seen in the local frame where the total energy flux vanishes. At first order use $d=(v\cdot j_0-\rho_1)/g$. The [constrained momentum](../src/bhsm/systems/electron_relative.py) gives the angular tilt $v_i=\delta j^{\rm total}_i/(E^{\rm total}+P_i^{\rm total})$. The radial current of the unperturbed charge is zero. The second wave exchanges the two angles, reverses momentum, and takes the complex conjugate. The graph shift per complex harmonic between definitions is $0.00010031280\,|a|$. Evaluate both regions by integrating the conserved current against **the same slice normal**. No global rest slicing for the moving energy observers is assumed.

| Quantity | Normal-selected graph | Energy-frame-selected graph |
|---|---:|---:|
| Proper normal signed flux RMS per $\lvert a\rvert$ | 0.159231513 | 0.159275735 |
| Charge change per $a^2$ | −0.314540443 | −0.314540518 |
| Mean radial current per $a^2$ | −0.00104830012 | −0.00104830012 |
| Evaluation on displaced graph | −0.00040557504 | −0.00001774322 |
| Angular slope contribution | +0.00074452333 | +0.00052896985 |
| Swept density contribution | 0 | −0.00017227851 |
| Net influx per $a^2$ | −0.000709351830 | −0.000709352000 |

The first-order flux oscillates in sign and integrates to zero without locking the two angular phases. For the normal-selected graph the interface speed multiplies zero signed density. It still enters the individual occupation fluxes. The energy-frame-selected graph needs the swept term even for signed charge.

For both cuts, $2\,\mathrm{Im}(z)\,Q_{U,2}$ computed separately from the density agrees with the summed current to $2.6\times10^{-12}$ in the quadratic coefficient. Changing the interpolation from 68 to 84 terms shifts the reported coefficients by less than $10^{-10}$. This checks continuity in the finite projection. No trajectory is advanced. The calculation supplies no estimate of omitted nonlinear orders, long-time persistence or physical lifetime.
