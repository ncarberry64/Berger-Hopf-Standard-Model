# How the moving parent deforms under directional pressure

[Coupled response](BHSM_COUPLED_RESPONSE.md) · [Joint equations](coupled_response.md) · [Calculation](../src/bhsm/systems/coupled_geometry.py) · [Tests](../tests/test_systems_coupled_geometry.py)

Allow neighbors to change their relative angle and stretch in different directions. A scalar scale alone cannot represent the [first measured force](formation_shear.md). The deformation also changes which motions meet the momentum constraint.

## Two shear families for each axis

Write the metric with reference spatial metric $g_0$ on the unit optical three-sphere as

$$
 ds^2=R^2s^2[-F^2dt^2+m_{ij}(dx^i+\beta^i dt)(dx^j+\beta^j dt)],
 \quad m=g_0\exp Q,\quad s=S+u,\quad F=1+h.
$$

Here $S(y)$ is the saved equilibrium scale. The trace-free symmetric strain $Q$ is transverse relative to $g_0$. In the [shift convention](coupled_shift.md) $\beta$ is transverse too. Fix the dipole of $u$ and retain the dipole of $h$. Use the orthonormal frame in increasing $y$, $\phi$, $\psi$ order with $y=\cos^2 x$ and $\partial_r=2\sqrt{y(1-y)}\partial_y$. Angle brackets use normalized angular averages and $dy$. The clock variation $h$ in this page is distinct from the tensor denoted by $h$ in the frame and stress calculations.

For the first $\phi$ harmonic suppress a common $e^{i\phi}$. At $n=0,1,\ldots$ define $\Omega_n=4+2n$, $\kappa_n=\Omega_n^2-1$ and

$$
 p=c_nP_n^{(2,1)}(2y-1),\qquad
 c_n^2=\frac{5/8}{\kappa_n(n+1)/(2\Omega_n(n+3))}.
$$

The odd family's nonzero entries and their transposes are

$$
 T^o_{r\psi}=-i(1-y)p/2,\qquad
 T^o_{\phi\psi}=\sqrt{1-y}\left[(1-5y)p/2+y(1-y)p'\right].
$$

The divergence equation fixes the second entry from the first. Taking the curl on the first index gives $T^e=\operatorname{curl} T^o/\Omega_n$, where $(\operatorname{curl} T)_{ij}=\epsilon_{ikl}\nabla_k T_{lj}$. The Jacobi equation $y(1-y)p''+(2-5y)p'+n(n+4)p=0$ gives the reverse curl $\Omega_n T^o$. This gives $(-\Delta+2)T=\kappa_n T$ for the rough Laplacian on these transverse traceless tensors. Direct covariant differentiation checks the two curls, trace and divergence. Both families have squared norm $5/8$, with the first odd tensor normalized as in the earlier shear calculation. The second angular axis follows by the [exchange of planes](coupled_response.md#both-angular-directions).

## Curvature and kinetic terms

Set $\gamma=\lambda/3$. Express the spatial action in the reference volume. Since $\det\exp Q=1$, integration by parts in the conformal curvature gives the spatial integrand

$$
 \frac{1}{2\gamma}
 \left[ Fs^2\mathcal R[m]+6F|\nabla s|_m^2+
 4s\nabla s\cdot_m\nabla F-2\ell Fs^4\right].
$$

The kinetic part through second order is

$$
 \frac{1}{2\gamma}
 \left[-6(\dot u-\beta\cdot\nabla S)^2+
 \frac{S^2}{4}|\dot Q-\mathcal L_\beta g_0|^2\right].
$$

Trace and trace-free rates separate because $\operatorname{div}_{0}\beta=0$. The [scalar terms](selection_joint.md#gravitational-equations-and-constraints) are retained. Write $W_{ij}=\bar T_i:T_j$, $Z_{ij}=\sum_a\bar T_{i,ra} T_{j,ra}$, $S_r=\partial_r S$. The tensor inertia and gravitational stiffness in the Hamiltonian are

$$
 \begin{aligned}
 M^T_{ij}&=\frac{\langle S^2 W_{ij}\rangle}{4\gamma},\\
 K^T_{ij}&=\frac{1}{4\gamma}\left\langle
 \left[\frac{\kappa_i+\kappa_j}{2}S^2+\frac12\Delta(S^2)\right]W_{ij}
 -12 S_r^2 Z_{ij}\right\rangle .
 \end{aligned}
$$

To obtain the curvature term vary $\langle w\mathcal R[m]\rangle$ at fixed volume with $w=S^2$. The trace-free first variation pairs with $-w\operatorname{Ric}+\nabla^2 w$. On the unit sphere $D\operatorname{Ric}[T]=(-\Delta+6)T/2$. Raising an index in the variation subtracts $2T$ from this derivative. For the Hessian, integrate the connection variation against a transverse test. The derivative on the first index cancels the raised-index variation of $\nabla^2 w$ and the remaining symmetrized term is $-\langle\Delta w\,W_{ij}\rangle/4$. Change the sign to form the Hamiltonian. The inverse metric in the gradient energy contributes the $Z$ term. A separate fiber curvature evaluation checks the first diagonal on a nonconstant scale.

For scalar test function $f_i$ the new mixed entries follow by varying the two spatial gradient terms and integrating the derivative off the test,

$$
 H_{u_i q_j}=-\frac6\gamma\langle\bar f_i T_j:\nabla^2S\rangle,\qquad
 H^{\rm grav}_{h_i q_j}=\frac1\gamma\langle\bar f_i
 (S_r^2 T_{j,rr}-2S T_j:\nabla^2S)\rangle .
$$

The direct [charged and electromagnetic](coupled_tensor.md) and [path](coupled_sky.md) terms must be added exactly once. The total clock and shear entry reduces by the stationary stress equation to $-\langle\bar f_i T_j:\nabla^2(S^2)\rangle/(2\gamma)$. The largest absolute discrepancy on the finest grid is below $2\times10^{-12}$.

## Momentum and the missing dipole row

Let $M$ contain $-6I/\gamma$ for retained scale modes and $M^T$ for tensors. For a shift profile $B_l$ write

$$
 R^s_{il}=-i\langle \bar f_i B_l\cdot\nabla S\rangle,\qquad
 (M^T R^T_{\rm motion})_{il}=
 -\frac{i}{4\gamma}\langle S^2 \bar T_i:\mathcal L_{B_l}g_0\rangle .
$$

Stack these projections as $R_m$. The [frame calculation](coupled_frame.md) supplies the tensor projection before division by inertia and the independent spin rotation entries. In the Fourier convention the speed vector is $Y=i(\dot u,\dot q)+R_m\beta$. If $L$ denotes the shift Hessian of the kinetic Lagrangian at zero coordinate speeds, the Legendre transform gives

$$
 H_{Y\beta}=-M R_m,\qquad H_{\beta\beta}=R_m^\dagger M R_m-L.
$$

For $S=1$ the projection vanishes and both vector families give $L_{nn}=((3+2n)^2-4)/(2\gamma)$. Only retained speeds enter the square completion. The fixed scale dipole still contributes to $L$. Its implied speed $Y_0=R^s_{0l}\beta_l$ enters the independent check of its evolution equation. The finest calculation recovers that omitted row to $3\times10^{-12}$ in the saved normalization. These checks apply to the projected perturbations about the smooth comparison.
