# Proper volume, area and curvature of the charge marker

[Parent deformation](BHSM_DEFORMATION.md) · [First angular measurement](coupled_response.md#a-return-of-one-length) · [Calculation](../src/bhsm/systems/deformation_size.py) · [Checks](../tests/test_systems_deformation_size.py)

How much does the parent itself change size, and what happens to the surface separating charges of opposite sign? Measure proper geometry on the same optical time slice. The marker is the smooth torus of zero signed charge near $y=1/2$. It has no independent material wall. Results depend on the slicing and the assumed smooth state.

## Two integrated measurements

Write the spatial metric as $R^2 s^2\exp Q$ in the reference orthonormal frame with $s=S+\epsilon u_1+\epsilon^2 u_2$ and $Q=\epsilon Q_1+\epsilon^2 Q_2$. The first angular amplitudes are normalized as in the [pressure calculation](timing_pressure.md). The formulas give coefficients of $\epsilon^2$. First-order terms in the integrated measurements vanish by angular averaging. Trace-free shear leaves the volume element $R^3s^3$ times the reference one, so

$$
 V_2/V_0=3\langle S^2u_2+Su_1^2\rangle/\langle S^3\rangle .
$$

In the canonical spinor variables the signed density is the added norm minus the missing norm. Multiplying by a positive metric factor preserves its zero. Keep both signed sidebands and all quadratic products. Write the zero as $y=1/2+\epsilon d_1+\epsilon^2d_2$. At the center $\rho_0''=0$ by reflection and

$$
 d_1=-\rho_1/\rho_0',\qquad d_2=-(\rho_2+d_1\rho_1')/\rho_0'.
$$

At each angle evaluate the induced two-metric by pulling the spatial metric back with the tangent columns
$$
 E=\begin{pmatrix}
 \partial_\phi y/(2\sqrt{y(1-y)})&\partial_\psi y/(2\sqrt{y(1-y)})\\
 \sqrt y&0\\0&\sqrt{1-y}
 \end{pmatrix}.
$$
Put $S_c=S(1/2)$, $g=2s^2 E^T\exp(Q) E/S_c^2=I+\epsilon A+\epsilon^2 B$. Expand the exponential to include $Q_1^2/2$, the fields on the shifted marker to include $d_1\partial_y Q_1$ and $d_1\partial_y u_1$, and the scale to include $S''d_1^2/2$. The radial slopes of the marker give both a squared-gradient term and a mixed radial shear term. The fractional area coefficient follows from the determinant,

$$
 \mathcal A_2/\mathcal A_0=
 \langle \tfrac12\operatorname{tr} B+\tfrac18(\operatorname{tr} A)^2-
 \tfrac14\operatorname{tr}(A^2)\rangle_{\phi,\psi}.
$$

Subtract $2V_2/(3V_0)$ to measure the fractional change of $\mathcal A/V^{2/3}$. A uniform rescaling alone cancels in this ratio.

## Curvature independent of angular relabeling

The marker starts flat. To compare second-order angular variations without a first-order change of angular labels, use the conformal chart to first order. Preserve the two marked cycles. For each first wave $k$ set

$$
 \xi_k=-i(A_k-I\operatorname{tr} A_k/2)k/|k|^2,\qquad P=\partial\xi .
$$
The inverse coordinate change $\theta_{\rm old}=\theta-\epsilon\xi$ gives first metric coefficient $A-P-P^T=f I$ and second coefficient
$$
 C=B-\xi\cdot\partial A+P^TP-P^TA-AP .
$$
The Gaussian curvature in units of $2/(R^2 S_c^2)$ is
$$
 K_1=-\tfrac12\Delta f,\qquad
 K_2=\tfrac12(\partial_i\partial_j C_{ij}-\Delta\operatorname{tr}C)
     +\tfrac14\Delta(f^2)+\tfrac12f\Delta f.
$$
The last two terms follow by expanding $-\Delta\log(1+\epsilon f)/(2(1+\epsilon f))$. A second-order coordinate change adds only a symmetrized gradient to $C$, which drops out. Constant choices of angle origins leave the harmonic magnitudes unchanged. The code checks the area again in this chart and checks $\langle K_2+f K_1\rangle=0$ as required for the integrated curvature of a torus.

At 8 scalar profiles, spin order 16 and optical grid $(36,48)$ the volume coefficient is about $-1.36\times10^{-7}$ and the area coefficient is about $-0.09081$. The dimensionless second-order double harmonics of the curvature have magnitude about $0.10445$ each and both mixed harmonics are near $0.04004$. These numbers multiply the squared amplitude. The much larger relative change of the charge marker includes displacement through space. It cannot be interpreted as a comparable compression of the full parent or as evidence for stable encapsulation.
