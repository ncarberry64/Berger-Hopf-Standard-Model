# Follow the charge zero as the parent changes shape

[Deformation study](BHSM_DEFORMATION.md) · [Original marker](equilibrium_marker.md) · [Calculation](../src/bhsm/systems/deformation_marker.py) · [Tests](../tests/test_systems_deformation_marker.py)

A charge pattern can keep nearly the same size while the charge on one side changes. Here we evaluate both the proper length of a loop on the displaced zero of signed density and the signed charge up to that moving cut. The marker belongs to the smooth pair. Its interpretation as a material edge remains open.

## Locate the zero

Work on the solver's time slice with fixed angular labels, $y=|z_1|^2$ and angle-averaged measure $dy$. For each order $l$ and angular harmonic $k$, form the canonical charge density

$$
 \rho_{l,k}=\sum_{i+j=l,\;p+q=k}
 \sum_{c=1}^2 w_c(\chi_{i,-p,c})^\dagger\chi_{j,q,c},
 \qquad w_1=1,\quad w_2=-1.
$$

Here $\chi_{i,p,c}$ is the spinor contribution in the sector shifted by $p$ from background column $c$. The complex bra in the equation carries the opposite angular label. Including the mean perturbation of each reference column is essential. The common conversion from canonical to proper density is positive for a regular metric and leaves the charge zero unchanged.

Write $Y=1/2+a d_1+a^2d_2+a^3d_3$ with $a$ the small instantaneous amplitude of the largest first-axis charged entry. The coefficients are angular functions. For the following expressions evaluate every density and derivative at $1/2$ and put $g=\rho'_0$. The simple zero with $g\simeq3.75196733$ gives

$$
 \begin{aligned}
 gd_1&=-\rho_1,\\
 gd_2&=-\rho_2-\rho'_1d_1-\rho''_0d_1^2/2,\\
 gd_3&=-\rho_3-\rho'_2d_1-\rho'_1d_2-\rho''_1d_1^2/2
       -\rho''_0d_1d_2-\rho'''_0d_1^3/6.
 \end{aligned}
$$

The calculation takes Taylor coefficients by removing the angular basis components' polar square roots and projecting the remaining regular functions onto Legendre polynomials. It compares 68 and 84 terms. Products through third order have angular numbers at most three on each axis. Nine samples per angle suffice to recover the requested mean and first coefficients. At third order only the directly computed $(1,0)$ spinor and metric harmonic and its conjugate are needed for the first-axis readout. The lower-order products use both angular directions, including their mixed terms.

## Length on the bent surface

At fixed $\phi$ the tangent of the loop on the charge zero in the reference orthonormal frame is

$$
 v=\left(\frac{\partial_\psi Y}{2\sqrt{Y(1-Y)}},0,\sqrt{1-Y}\right).
$$

Write $s=S+u$ and let $Q$ be the shear. The circumference divided by the background circumference is

$$
 \frac{C_\phi}{C_0}=\left\langle
 \frac{s(Y,\phi,\psi)}{S(1/2)}
 \sqrt{2v^T\exp(Q(Y,\phi,\psi))v}
 \right\rangle_\psi .
$$

Use the displaced location in the scale and strain as well as the tangent. At second order this introduces a contribution from the radial slope of the zero and its contraction with off-diagonal shear. Both survive the loop average. The exchanged calculation fixes $\psi$, uses the angular component $\sqrt Y$ on $\phi$, and differentiates the location along $\phi$. In a deformed geometry these are coordinate-defined loops on the chosen slice. They need not be geodesics.

The output lists the first harmonic at order one, the constant at order two and the first harmonic at order three. The first coefficient reduces to the [earlier circumference](coupled_response.md#a-return-of-one-length) with its shear term. The second-axis first harmonic, second-order mean and doubled coefficients are checked by exchange. A direct finite-surface calculation independently tests the cubic length expansion in each direction. The third-order dynamics are reconstructed only on the first axis.

For the convention $e^{-izt}$ the first harmonic is proportional to $e^{-izt}(C_1+a^2 C_3)$ at the retained order, where $\dot a=(\operatorname{Im}z)a$. Its logarithmic frequency correction per squared amplitude is $2i(\operatorname{Im}z)C_3/C_1$. This quantity depends on the measured loop as well as on the motion of the fields. It does not define a new eigenfrequency of the stationary state.

## Charge on one side

The positive-side charge is the angular mean of the integral from $Y$ to 1. The background value is about $0.968722$. At the next nonzero order,

$$
 \Delta Q_+ /a^2=
 \int_{1/2}^1\!\langle\rho_2\rangle\,dy
 +\frac{\langle\rho_1(1/2)^2\rangle}{2g}
 +O(a^2).
$$

The first term is the change within the old half. The second is the contribution of the moving cut. It is positive for this orientation because $\rho_1=-gd_1$. The series uses the nearby simple zero and the original signs away from it. New zero surfaces, large movements and changes of slicing would require a fresh charge calculation.
