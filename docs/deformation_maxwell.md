# Maxwell reaction in the moving metric

[Parent deformation](BHSM_DEFORMATION.md) · [Gravitational variation](deformation_gravity.md) · [Linear pressure](coupled_tensor.md) · [Calculation](../src/bhsm/systems/deformation_maxwell.py) · [Tests](../tests/test_systems_deformation_maxwell.py)

The same variation that gives electric and magnetic fields in a changing geometry must also supply their pressure and momentum. Both contributions use fixed canonical field variables.

## Hamiltonian and time derivative

Use the displacement $D$, the magnetic flux $B=\operatorname{curl}A$, the scalar potential $V$ and the vector potential $A$. The displacement includes the longitudinal component. In the reference orthonormal frame put $F=1+h$ and $m=\exp Q$ for the clock factor and the volume-preserving spatial metric. The field Hamiltonian relative to the unit optical measure is

$$
 H_M=\frac{1}{\lambda}\int
 \left[\frac{F}{2}(D^T m D+B^T m B)-b\cdot(D\times B)+\nabla V\cdot D\right].
$$

The scale cancels in these variables. The shift $b$ multiplies the momentum with a minus sign. Differentiation in $V$ gives $-\operatorname{div}D/\lambda$ upon integration by parts. The charge term in that constraint comes from the charged columns and is counted separately.

For Fourier time dependence $e^{-izt}$, the time form has $G_{AD}=-i/\lambda$ and $G_{DA}=i/\lambda$. The field equations use $H-zG$ in the linear problem. Thus the time term on a vector potential test is $+izD/\lambda$ and the one on a displacement test is $-izA/\lambda$. With transverse displacement $iP$ the matrix between the two transverse coefficient families is $-zI/\lambda$. The time form is independent of the geometry for these canonical variables.

## Geometry and field loads

The lapse variation is half the sum of the two metric contractions divided by $\lambda$. The shift variation is $-D\times B/\lambda$. At fixed canonical fields a test strain $U$ produces

$$
 \frac{F}{2\lambda}(D^T M_U D+B^T M_U B),\qquad
 M_U=\sum_{k\ge1}\frac1{k!}\sum_{j=0}^{k-1}Q^j U Q^{k-1-j}.
$$

Keeping every placement of the test is important for mixed angular deformations. Variations in $D$ and $B$ use $F mD-B\times b+\nabla V$ and $F mB-b\times D$ respectively before division by $\lambda$. The test fields supply both the vector potential and its curl. The shift and Gauss terms are included in the same differentiation as the pressure.

Use the [same label and test rules](deformation_gravity.md#extract-each-row-of-the-equations) as for gravity, with positive variation of the Hamiltonian. The first, second and third residuals require the exponential through degree two, three and four respectively. This computes the field contribution to each harmonic at the summed angular number and frequency, without adding any driving pulse.

## Independent checks

The linear tests check the vector potential and displacement pairing, Gauss row and both curl polarizations. For the largest unscaled curl entries, about $10^6$ in the test, subtracting the exact diagonal gives absolute roundoff up to $9\times10^{-8}$. Dividing by both curl eigenvalues and restoring the coupling gives the spatial orthogonality matrix within $2\times10^{-12}$. A separate test evaluates the full exponential at finite amplitudes and extracts the coefficient of an independent test variation through cubic order. This checks all terms of the Hamiltonian together on a synthetic field, without a physical interpretation of the synthetic values.
