# A solved example of current, magnetism and pressure together

[Gap study](BHSM_GAP_FLOW.md) · [Shift equation](gap_metric.md) · [Calculation](../src/bhsm/systems/gap_counterflow.py) · [Independent field and work tests](../tests/test_systems_gap_counterflow.py)

This comparison has **fixed charge patterns**. It gives a simple case in which matter can follow the normal observers without accumulating charge. The voltage-controlled stack is a different experiment. Keep the same normal Pauli orientation and $\lambda=\kappa s/(2q)$ as in the [metric calculation](gap_metric.md).

## Shift two charge patterns

Take two planar layers at $z=0,H$ carrying $\sigma_b=A\cos kx$ and $\sigma_t=B\cos(kx-\varphi)$, $k>0$, with $\varphi=kX$. Each is neutral over a period. $X$ translates a pattern. For a moiré system it need not equal the distance an atom slides. For example a registry phase $\mathbf G\cdot\delta$ gives the same phase as $\mathbf k\cdot\mathbf X$ with $\mathbf k=(R_\theta-I)^T\mathbf G$.

Each sheet gives potential $\sigma_i e^{-k|z-z_i|}/(2Zk)$. Remove self-energies and average per projected area. With $L=ABe^{-kH}/(4Z)$ the interaction, outward pressure and internal shear on the top pattern are

$$
 U_{12}=L\cos\varphi/k,\qquad
 P=-\partial_H U_{12}=L\cos\varphi,\qquad
 T=-\partial_X U_{12}=L\sin\varphi.
$$

The induced velocity is purely in $y$, $v_y=\lambda D_x$. Since the charges are independent of $y$, lab current $\rho v_y$ is conserved. Averaging each sheet's current gives

$$
 \boxed{\overline K_{t,y}=\lambda Z T,\qquad
 \overline K_{b,y}=-\lambda Z T,\qquad
 P^2+(\overline K_{t,y}/(\lambda Z))^2=L^2}
$$

for nonzero $\lambda$. This is circulation relative to stationary laboratory coordinates. The charges are at rest with respect to the normal observers. A finite sheet would need a return path. The pair carries no net current through the stack. The largest pressure and largest opposite currents occur a quarter of a pattern period apart. Polarization reversal flips the currents with no change of the electric forces. A uniform normal load alone loses the sign of the phase.

## Why the apparent uniform field cancels

In the gap $\overline{D_xD_z}=-ZT$ and outside it the average vanishes. Hence $\overline M_{g,x}=+\overline K_{t,y}$ inside. Integrating the mean Ampère equation across the lower sheet gives the opposite term from the actual current, $-\overline K_{t,y}$. The total mean $Z B_x$ is zero throughout, with no uniform applied field. The predicted field of the two currents alone would be wrong. If charges are pinned to laboratory coordinates, the currents are absent and the shift contribution remains.

Locally, including the distributional sheet terms in the symmetric thin-layer limit,

$$
 \rho v_y+(\nabla\times\mathbf M_g)_y
 =\lambda(\rho D_x-\partial_z(D_zD_x)-\partial_x D_x^2)
 =-\tfrac{\lambda}{2}\partial_x(D_x^2+D_z^2).
$$

The second equality uses Gauss's law and $\partial_z D_x=\partial_x D_z$. For these two waves the remaining source between the sheets is $-\lambda kAB e^{-kH}\sin(2kx-\varphi)/2$. It has twice the spatial frequency and zero average. The exterior region has no such source. Magnetic fields can extend out of the gap. A field map and a spatial average answer different questions. In particular $ZB_z$ in a current-free exterior Fourier component decays as $e^{-2k\,\mathrm{distance}}$.

For a general cell the in-plane part of the cancellation follows from $\langle\rho\mathbf D_\parallel\rangle=\partial_z\langle D_z\mathbf D_\parallel\rangle$ by periodicity. Steady advection is a separate condition. The shift-only integral of $M_{g,z}$ for the interaction is $\lambda Z(1+kH)U_{12}$ by vertical scaling. The infinite stripes do not specify the return paths needed for an absolute moment.

## Work of the vector perturbation itself

To isolate the vector constraint at fixed canonical source, take the stationary quadratic functional
$\int[\mathbf v\cdot\mathbf P_c-|\nabla\mathbf v|^2/(4\kappa)]$. Varying it yields the shift equation. Its value at the solution is $\frac12\int\mathbf P_c\cdot\mathbf v$. This is a constrained exchange term with the sign for $ds^2=-dt^2+|d\mathbf x-\mathbf vdt|^2$. It is not a positive elastic energy for an independently variable shift. The charged Hamiltonian has linear perturbation $+\mathbf v\cdot\mathbf p$.

Here $P_{c,y}=-s\partial_x\rho/(4q)$. The two cross terms give

$$
 U_{v,12}=\frac{\kappa Z k^2}{8q^2}U_{12},\qquad
 (P_v,T_v)=\frac{\kappa Z k^2}{8q^2}(P,T).
$$

The tests evaluate each sheet's momentum in the other sheet's shift and differentiate the energy independently. These derivatives hold the patterns, $k$ and spin fixed. They isolate one vector-sector correction, excluding scalar gravity, material strain, the work required to maintain the sources and changes to their preparation. The charge waves are imposed. No physical carbon equilibrium or terminal current follows.
