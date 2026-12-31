# Does the smooth charge boundary restore itself?

[Joint equilibrium](BHSM_JOINT_EQUILIBRIUM.md) · [Calculation](../src/bhsm/systems/equilibrium_marker.py) · [Tests](../tests/test_systems_equilibrium_marker.py)

**A first angular distortion grows on the existing smooth equilibrium even when the local clock, spatial scale and passing rays respond to the charge and electromagnetic field.** A circle on the moving zero of charge density changes its proper circumference. Following only the signed charge inside the original half would miss this effect.

The [stationary branch](circulation_streams.md) has an opposed charge and vacancy with a signed half-volume contrast of 0.968722. Its scale and optical streams already balance the static stress. Here the charge zero is a marker in that smooth solution. It has no separate tension, ray reflection or mechanical degree of freedom. The five occupied histories remain at trip 1432. Neither formation of the stationary streams nor the physical identification of this marker is assumed to be solved.

## A distortion that changes a measurable length in the model

Use $y=\cos^2 x$. The signed density in reference measure vanishes at $x=\pi/4$ and its derivative with respect to $y$ there is $g=3.75196733$. Write $u$ for the variation of spatial scale $S$, and $\delta\rho$ for the density coefficient in the first angular harmonic $\exp(i\phi-i\omega t)$. The zero moves by $q=\delta\rho(1/2)/g$ because $dy/dx=-1$ there. Conversion to proper density multiplies the background zero and hence leaves this displacement unchanged.

The second angle $\psi$ still generates a symmetry. Its circle at the zero has proper circumference proportional to $S\sin x$. Since $S_x=0$ at the center, its fractional perturbation on the same slice is

$$
 \frac{\delta C}{C}=\frac{u(1/2)}{S(1/2)}+q .
$$

This combination survives a change of radial coordinate. Such a change contributes equal and opposite terms to the moving location and to the local circumferential metric variation. The charge zero is tied to the observers normal to the slice. Their time convention matters because the resting current is nonzero. Throughout this calculation the spatial dipole is fixed to zero and the shift vanishes. Tilting the time slice would require the current correction derived in the [contact comparison](equilibrium_response.md#separate-a-real-bend-from-a-coordinate-change). The perturbed charge integrated over the half still has zero first variation. The bulk term has zero azimuthal average and the endpoint term contains the unperturbed density zero.

All reported amplitudes are for the positive Fourier coefficient normalized to unit Euclidean norm of the matter perturbation. The real perturbation adds the complex conjugate and is scaled by an arbitrarily small overall amplitude. Thus 0.0115211 is a linear response coefficient, with no assigned displacement in physical units.

## Let the same population both drive and react

The [held-geometry scan](selection_modes.md#what-is-resolved) already located growth near angular frequency one. The [scalar metric calculation](selection_joint.md#gravitational-equations-and-constraints) followed frequency four. Here use the first angular number and retain both signed columns, both Maxwell polarizations, Gauss response and the metric vertices of that same action. Every ray follows its complete orbit. The [passing response](encapsulation_contact.md#include-the-returning-paths-in-the-geometry-equation) applies with the entire reflection term absent.

Take unit complex harmonics $H_j=\sqrt{2j+2}\,z_1P_j^{(0,1)}(2y-1)$ for $j=0,\ldots,N$. The phase labels $X,Y$ and the stationary intensity $I$ are those of the original streams. For the flight coefficients $H_{j,k}$ the pole residues on the lapse are

$$
 B_{ab,k}=\left\langle\overline H_{a,k}H_{b,k}
 [k(4I+XI_X+YI_Y)-I_X]\right\rangle .
$$

Factor each real symmetric residue into signed squares. A term of sign $\eta$ and column $b$ contributes a variable satisfying $(\omega-k)r=\eta b^T h$, feeding $br$ back to the lapse constraint. The reciprocal coupling preserves the signed angular form and accounts for both signs of the passing paths. The opposite axis follows by exchange of the opposed columns and reversal of angular passage. The stationary stream intensity satisfies $I(Y,X)=I(-X,-Y)$, giving the same growth with the opposite sense of travel.

**Degree one needs special treatment.** The $j=0$ spatial harmonic has zero trace-free Hessian. For the uniform optical bath its scalar response is degenerate. Its density response in gravitational units is $6/(\omega^2-1)$ and the scale row has coefficient $6(\omega^2-1)$ with off-diagonal entries $-6$, giving zero determinant. Fix the spatial dipole coefficient to zero, retain the dipole lapse and its constraint, then explicitly evaluate the omitted spatial equation on the resulting mode. Its residual after multiplication by $\gamma$ is below $10^{-14}$ at both final resolutions. This tests consistency in the restricted scalar equations. No independent gravitational shift or tensor equation is imposed.

## Growth and balance

Find the growing generalized eigenvalue within $|\omega-1|<0.003$ and refine it with a bordered residual correction. For the convention above, positive imaginary part gives growth.

| Scale profiles starting at degree three | Frequency | Growth per optical time | Magnitude of fractional circumference coefficient |
|---:|---:|---:|---:|
| 1 | 1.000185538 | 0.000179736 | 0.0114790 |
| 2 | 1.000185595 | 0.000179339 | 0.0113290 |
| 4 | 1.000181756 | 0.000180985 | 0.0115197 |
| 6 | 1.000181726 | 0.000180996 | 0.0115211 |
| 8 | 1.000181725 | 0.000180996 | 0.0115211 |
| 10 with finer matter and ray resolution | 1.000181725 | 0.000180996 | 0.0115211 |

The previous held-geometry growth rate was 0.0001769829. The new rate is about **2.27% larger**, with a linear doubling time of about 3,830 optical time units. The eight-profile charge-zero coefficient has magnitude 0.011521109 and the local scale term has magnitude $2.15\times10^{-8}$. The proper circumference variation therefore persists when the scale responds.

At eight profiles the angular form splits into approximately −0.00592598 from matter, +0.00000505 from Maxwell, +0.00592093 from rays and $-6.74\times10^{-10}$ from the metric. The sum before rounding and the total quadratic energy are each below $10^{-12}$ in magnitude. This cancellation is possible because the signed quadratic form is indefinite.

Increasing spin order from 15 to 19, wave order from 38 to 45 per polarization, quadrature from 40 to 44 nodes per label and scale profiles from 8 to 10 changes the growth rate by less than $2\times10^{-12}$ and the circumference coefficient by less than $2\times10^{-10}$. The tests check the uniform limit, reversal of the angular population and the reconstruction of the passing response by the signed frequency variables. These are numerical checks in finite projections. The growing branch precludes linear restoration of arbitrary disturbances in those projections. Its doubling time gives no physical lifetime. Stability in the full gravity system and nonlinear evolution remain open.
