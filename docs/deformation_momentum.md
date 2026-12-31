# Does the longitudinal momentum also balance?

[Parent deformation](BHSM_DEFORMATION.md) · [Gravity](deformation_gravity.md) · [Field momentum](deformation_maxwell.md) · [Calculation](../src/bhsm/systems/deformation_momentum.py) · [Tests](../tests/test_systems_deformation_momentum.py)

Choosing a transverse coordinate shift removes the gradient part from the unknowns. That leaves a useful independent check. We evaluate the missing gradient equations on the solution without using those rows to determine any amplitude.

## Independent shift tests

Use each of the mean, the two second harmonics and the two mixed harmonics. For a scalar harmonic $f_j$ with $-\Delta f_j=\lambda_j f_j$ take
$$
 c_j=\frac{\nabla f_j}{\sqrt{\lambda_j}} .
$$
Start at the first nonconstant harmonic and use four consecutive profiles per angular sector. The constant mode has no gradient. These tests have unit norm, symmetric derivative and divergence $-\sqrt{\lambda_j} f_j$. Integration by parts makes each orthogonal to all retained transverse shifts. The tests verify these relations directly, including the connection terms.

For each direction $c_j$ evaluate the variation of the full action with respect to the shift. Keep the solved second-order fields acting through the linear coefficients and all products of two first-order fields at the same angular number. The gravitational row includes the divergence terms in [the kinetic action](deformation_gravity.md#keep-the-dependence-on-the-moving-frame), even though the evaluated shift itself has zero divergence. The electromagnetic term is minus the projection of $D\times B$ in the canonical field variables divided by the coupling. The signed matter terms include the response of the charged columns as well as the derivatives of the momentum and frame operators.

## Recover the path contribution directly

The path Hamiltonian couples the coordinate shift to the canonical momentum. The shift row has no separate explicit shear correction at fixed covector. Along a reference path the test equals the derivative of its scalar profile,
$$
 c_j\cdot v = \frac{1}{\sqrt{\lambda_j}}\frac{d}{d\tau} f_j(z(\tau)).
$$
Differentiate the sampled orbital Fourier series. All five angular sectors have even total parity and period $\pi$ in $\tau$. The derivative multiplies each harmonic by $ik$ with even $k$.

The saved second-order path drive is $I_{2,\mathrm{drive}}$. To form the response to the computed second-order geometry, evaluate the Hamiltonian variation $V_2=h_2-b_2\cdot v-Q_2(v,v)/2$ on the same paths. With angular numbers $(m,n)$, second-order frequency $\omega_2$ and the [optical derivatives](coupled_rays.md#compute-the-common-response), the induced brightness is
$$
 (I_{2,\mathrm{induced}})_k =
 \frac{k Z-m I_X-n I_Y}{\omega_2-k}(V_2)_k .
$$
The test row is
$$
 -\langle \overline{c_j\cdot v}\,
  (I_{2,\mathrm{drive}}+I_{2,\mathrm{induced}})\rangle .
$$
Here the brackets integrate over both plane ratios and the reference orbit. The energy row and directional pressure use their own metric variations. The momentum check uses the canonical brightness directly.

## Interpret the result

In the check at 26 quadrature nodes per plane ratio, 48 orbital samples, eight radial orders and charged order 16, the largest absolute residual among the 20 rows is below $3\times10^{-10}$ in unscaled optical units. Individual contributions reach about $10.9$. In the first double harmonic the norms of the driven and induced path contributions over four tests are about $15.9$ and $8.9$. Keeping both is important for the cancellation.

In the saved diagnostic, the terms are gravity, Maxwell, signed charged motion, driven paths and induced paths. The reported norms are per sector and term. Each residual is stored as a real and imaginary pair after summing the five complex contributions. This verifies the selected gradients independently of the transverse solve. It does not test every higher radial gradient, the full set of spatial Einstein equations or stability at finite amplitude.
