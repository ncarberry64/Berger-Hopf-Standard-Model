# Deriving the parent deformation from pressure and momentum

[Result](BHSM_DEFORMATION.md) · [Field conventions](../src/bhsm/systems/deformation_fields.py) · [Signed matter](../src/bhsm/systems/deformation_matter.py) · [Solve](../src/bhsm/systems/deformation_solve.py) · [Feedback](deformation_return.md)

## Starting state and selection of the forced response

Use the opposed charged columns of the [joint stationary comparison](BHSM_JOINT_EQUILIBRIUM.md) with fixed occupations and the [saved growing motion](timing_feedback.md). The isolated growing motion passes the [quadratic budget tests](timing_constraints.md). A phase change alone on the original comparison fails them. This distinction matters on a closed parent. No new path population or incident disturbance is introduced here.

Restore the original linear geometry and its charged and field columns. Normalize the largest charged coefficient on the first axis to one and use equal amplitude on the exchanged axis. Write $a=a_0e^{\sigma t}$ and $z=\nu+i\sigma=-1.000276683971+0.001127600352i$. The positive angular waves $A=(1,0)$ and $B=(0,1)$ have frequencies $z$ and $-\bar z$ for the convention $e^{i(m\phi+n\psi)-i Zt}$. Include their negative partners. Every unordered pair of first-order waves with total $(m,n)$ drives a second-order coefficient at

$$
 Z=(m-n)\nu+2i\sigma .
$$

Thus the mean and sum have zero real frequency, but they change in time. The difference and the two doubles have real frequencies of magnitude $2|\nu|$. Solve for this particular response with no independent homogeneous motion. The passing distribution uses the past-decaying forcing on the original optical slicing. Arbitrary formation transients need separate initial data.

## Unknowns and sources

For each of the five [angular sectors](deformation_basis.md), use $y=|z_1|^2$ and the positive radial derivative $2\sqrt{y(1-y)}\partial_y$. Expand the scale $s=S+u$, the optical lapse $1+h$, transverse shift $b$, and trace-free transverse strain $Q$ in the spatial metric $R^2s^2\exp Q$. Keep the uniform scale. Omit the uniform lapse and rigid rotations as free coordinates and check their equations after the solve. For Maxwell retain transverse $A_{\rm em}$ and $D_T=iP$ in the vector basis, scalar potential $V$ and the displacement along $-\nabla f/\sqrt L$ for each $-\Delta f=L f$, $L>0$. Fix the constant electric potential. Call the combined field vector $f_2$.

* The [saved pressure record](timing_pressure.md) determines specific projections. It includes only selected shift and strain tests. Reuse the first eight lapse loads and verify them against the same flight law. Complete the projections for the shift, shear and higher lapse profiles. Add the [change in the paths induced by the new geometry](deformation_optical.md) to the operator. The known load and this response each enter once.
* Take the negative [gravitational action variation](deformation_gravity.md), the [Maxwell variation](deformation_maxwell.md) and the [moving-frame charged variations](deformation_spin.md) on the same fields. Test with opposite angular index and frequency $-Z$ in the action. For physical conjugate fields use $-\bar Z$. For each repeated input divide the mixed derivative by its multiplicity factorial. Two equal waves give a half, two distinct waves give one.
* For each charged column $j$ keep both shifted angular sectors, including the occupied state in the mean. Let $\eta_j=+1,-1$ for the added and missing columns and $\epsilon=\pm1$ for the ket and conjugate equations. In the shifted eigenbasis the diagonal is $\Delta_{j\epsilon}=\eta_j(E_{j\epsilon}-\eta_j E_0-\epsilon Z)$. The complex frequency retains the occupation and phase response. The same interaction produces the field source and the charged force. For speed, the spinor field variation factors through 30 local component values and first derivatives. The [tests](../tests/test_systems_deformation.py) also perform the direct contraction.

Write $s_2,r_2$ for the known field and matter gradients, $M$ for the linear field matrix including the passing response and fixed-column variation, and $C$ for the linear coupling to matter. Then

$$
 M f_2+C^\dagger p_2=-s_2,\qquad
 \Delta p_2+C f_2=-r_2 .
$$

Eliminate $p_2$ on the retained rows,

$$
 (M-C^\dagger\Delta^{-1}C) f_2=-s_2+C^\dagger\Delta^{-1} r_2,\qquad
 p_2=-\Delta^{-1}(C f_2+r_2).
$$

The matrix in these phases is complex symmetric. Diagonal scaling conditions the solve without changing the equations. Insert both columns into the original system for the residuals. In each signed column also check
$2\operatorname{Re}\langle\chi_0,\chi_{2,0}\rangle+\sum_{k=\pm A,\pm B}\|\chi_{1,k}\|^2=0$.

## Shape of the solution

These are norms per $a^2$ for one Fourier coefficient on the finest grid in the reference basis. The radial profile of the angular mean need not be constant. Negative partners follow by conjugation. Norms discard sign and phase. Use the [stored coefficients](../artifacts/systems/deformation.json) for the actual response.

| Angular numbers | Scale | Lapse | Shift | Shear |
|---|---:|---:|---:|---:|
| (0,0) | 0.0145301 | 0.0409665 | 0.0452344 | 0.0356328 |
| (2,0) | 0.000612561 | 0.00179007 | 0.00358964 | 0.00352322 |
| (0,2) | 0.000612561 | 0.00179007 | 0.00358964 | 0.00352322 |
| (1,1) | 0.0000217105 | 0.0000596312 | 0.0000539405 | 0.0000638005 |
| (1,−1) | 0.00000250890 | 0.00000722413 | 0.0000154372 | 0.0000189579 |

The largest absolute residual in the omitted clock and rotation rows is $9.85\times10^{-9}$. The two normalization errors are $1.07\times10^{-9}$ and $-5.75\times10^{-10}$. Four additional [longitudinal momentum tests](deformation_momentum.md) per sector give a maximum of $2.20\times10^{-11}$. These tests use the row normalizations in the calculation. They do not bound every unresolved spatial mode.

For the [proper geometry](deformation_size.md) the double curvature magnitude refines to 0.112406 on each axis, the sum to 0.040042 and the difference to 0.040037. The second-order angular mean of curvature is −0.160227 in this chart. The area-weighted integrated curvature still vanishes through second order. Use the [moving zero](deformation_marker.md) and [cubic response](deformation_return.md) to test recovery.
