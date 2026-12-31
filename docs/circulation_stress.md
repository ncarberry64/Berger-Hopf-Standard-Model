# Current, work and pressure from the same moving state

[Circulation study](BHSM_CIRCULATION.md) · [State and fields](circulation_moving.md) · [Parent inverse](circulation_streams.md) · [Calculation](../src/bhsm/systems/circulation_stress.py) · [Independent checks](../tests/test_systems_circulation_moving.py)

Use the normalized optical densities of [the moving pair](circulation_moving.md). Physical stresses multiply these by $1/(2\pi^2 R^4 s^4)$ for the conformal scale $s$. This reuses the [symmetric spinor stress](slice_stress.md) with the orbital derivatives retained. Fix a stationary phase $e^{-iE\tau}$. At either angular origin the orthonormal directions are
$$
 e_r=2\sqrt{y(1-y)}\,\partial_y=-K_1,\quad
 e_1=\sqrt y K_3-\sqrt{1-y} K_2,\quad
 e_2=\sqrt{1-y}K_3+\sqrt y K_2 .
$$
Use the angles' torus symmetry elsewhere. With $\alpha_i=T\sigma(e_i)$ the mechanical derivative along each of these vectors is
$$
 \Pi_i=-i e_i+\sigma(e_i)/2-A(e_i).
$$
Here $e_i$ differentiates the spinor components in the invariant frame. The second term is the spin connection. The two tangential orbital derivatives act on the two spin rows with eigenvalues $(n,n+1)/\sqrt y$ and $(0,1)/\sqrt{1-y}$. The added occupation contributes
$$
 \mathcal E=(E-V)f,\quad
 m_i=\tfrac12\Re\psi^\dagger[\Pi_i+(E-V)\alpha_i]\psi,\quad
 P_{ij}=\Re\psi^\dagger\alpha_{(i}\Pi_{j)}\psi .
$$
Parentheses mean the average of both orders. Evaluate the negative-energy state with its own eigenvalue before subtraction. Equivalently add the reflected energy and spatial stress and subtract the reflected momentum with angles exchanged. For example the radial pressure of the added state is
$$
 P_{rr}=\tfrac12(U^TTU+D^TTD)+2\sqrt{y(1-y)}(D^TTU'-U^TTD') .
$$
The momentum in the radial direction and the two mixed radial stresses vanish.

The electromagnetic fields have components
$$
 E_r=-2\sqrt{y(1-y)}V',\qquad
 B_2=2\sqrt{1-y}(yp)',\qquad B_1(y)=B_2(1-y).
$$
Add $h=(E_r^2+B^2)/(2\lambda)$, $E\times B/\lambda$ and $hI-(EE^T+BB^T)/\lambda$ to the three respective expressions. No scalar potential energy should be counted twice. With $U_E=\int\rho V/2$ and $U_B=\int J\cdot A/2$, the integrated total is $2E-U_E+U_B$.

## Test the force directly

For a tensor of this symmetry the normal divergence is
$$
 {\cal D}P=2\sqrt{y(1-y)}\left[P'_{rr}+
       \frac{P_{rr}-P_{11}}{2y}-\frac{P_{rr}-P_{22}}{2(1-y)}\right].
$$
The electromagnetic contribution satisfies
$$
 {\cal D}P_{\rm em}=-(\rho E_r+\sqrt y J^1B_2-\sqrt{1-y}J^2B_1).
$$
The moving pair supplies the opposite force. With a varying mass term $\mu s$, the sum has divergence $-2\sqrt{y(1-y)}\mu m s'$, where $m$ is the signed scalar density $\psi^\dagger M\psi$ including subtraction. Its energy minus spatial trace equals $\mu s m$. All these identities and the total angular integrals are checked on the numerical solution. The radial current vanishes and the electric force does no work. Pressure can balance while circulation continues.

## What the parent still has to do

At $n=5$ on the fixed optical chart the integrated energy is 12.99947, including 0.00122445 electric and 0.00175174 magnetic. The average radial pressure is 1.00029. Only 0.00052729 comes from the electromagnetic field. At the equatorial cut the combined radial pressure is about 0.188. Its variation with position is consistent with the two unequal tangential pressures. A small local divergence alone does not allow an arbitrary stationary metric.

The integrated angular numbers are $5,-5$ and the local momentum is nonzero. Neither disappears by integrating the charge to zero. The parent must take the opposite momentum, the shear and the unequal normal stresses together. A uniform background pressure would leave those anisotropies intact.
