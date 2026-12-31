# A gravity check after angular compensation

[Excited pair](parent_excited.md) · [Calculation](../src/bhsm/systems/parent_dipole.py) · [Checks](../tests/test_systems_parent_dipole.py)

**The spin-balanced launch cancels all six angular charges and still needs an opposing energy dipole.** In the conditional four-dimensional gravity comparison the missing first moment is almost one quarter of the integrated matter energy. A pressure correction that is constant over the sphere contributes zero to this moment. The result holds with or without the small electric displacement.

## Which part of the gravitational source is tested?

Use the [Einstein comparison](axis_gravity.md) and the [extrinsic curvature convention](compact_twist.md#how-the-surface-creates-a-differential-rotation), $K=-\mathcal L_n g/2$ for the spatial metric $g$. The matter variables are energy $\rho=T(n,n)$ and momentum $j_i=-T(n,e_i)$ in the same normal frame. With $K_s=\operatorname{tr}K$ the constraints are
$$
 {}^{(3)}\mathcal R+K_s^2-K^i{}_jK^j{}_i=2\kappa\rho+2\Lambda,\qquad
 \nabla_j(K^j{}_i-K_s\delta^j_i)=\kappa j_i .
$$
Linearize about a homogeneous solution with round spatial radius $R$, $H=\dot R/R$ in proper time and $K^i{}_j=-H\delta^i_j$. Write $B^i{}_j$ for the variation of the **mixed** matrix, including the variation of the inverse metric, and $b_s=\operatorname{tr} B$. The two equations become
$$
 \delta\mathcal R-4H b_s=2\kappa\delta\rho,\qquad
 \nabla_j(B^j{}_i-b_s\delta^j_i)=\kappa\delta j_i .
$$
The variation of the connection against the background identity cancels. All source variations include any changes of background matter and of its normal frame.

For any unit embedding coordinate $f$ on the round sphere, $\nabla_i\nabla_j f=-fg_{ij}/R^2$. The adjoint of the scalar-curvature derivative applied to $f$ is
$\nabla\nabla f-g\Delta f-f\,\mathrm{Ric}=0$ since $\mathrm{Ric}=2g/R^2$. Thus $\int f\delta\mathcal R\,dV=0$ for every regular metric perturbation by parts. Test the second constraint against $\nabla f$. Its left integral is $-2\int f b_s\,dV/R^2$. Eliminating the common trace gives the necessary condition
$$
 D_f=R\int f\,\delta\rho\,dV,\qquad
 P_f=R^2\int \nabla f\cdot\delta j\,dV,\qquad
 \boxed{D_f-HR P_f=0}.
$$

Here $dV$ is the background measure. Varying the integral of the **unsubtracted** energy over a moving region would give additional volume and region terms. A spatial relabeling leaves these first-order tests unchanged on a homogeneous background. A change of slice to proper time displaced by $\ell$ adds $\dot\rho\,\ell$ and $-(\rho+p)\nabla\ell$ to the two source variations for the homogeneous isotropic total background. These contributions cancel by $\dot\rho=-3H(\rho+p)$ and $\Delta f=-3f/R^2$. The opposite sign convention for the displacement flips both changes. Checking a partial source alone is meaningful only after fixing how it is added and identifying which other increments are missing.

## Insert the actual launch

The test treats the entire signed matter and field stress as a specified first-order source increment in this gravity comparison. This is a linear response test of an existing solution. No physical smallness of the gravitational backreaction or equivalence to a higher-dimensional equation is assumed.

Use $W=uI+i\boldsymbol\sigma\cdot\mathbf w$ in the negative Killing frame and $T=i\sigma_3W$. Choose $t=-w_3$ and $u=w_0$ as the two relevant coordinates. On spin $h=\pm1$, $\xi_h^\dagger T\xi_h=t+i h u$. Let $E_j=\sqrt{k_j^2+\mu_0^2}$ with $k_1=3/2$, $k_2=5/2$, $S=E_1+E_2$, $\omega=E_2-E_1=4/S$ and $b=\alpha_1^\dagger\alpha_2$ for the real positive-energy rest vectors.

At launch the spatial potential and magnetic field vanish. In the symmetric stress the covariant time derivative removes the scalar potential from the matter energy. The occupied energy density in units $1/(RV)$ is $S(1+bt)/2$ per leg, $V=2\pi^2R^3$. The two subtracted negative energies contribute positively. In the deficit paired with $h=+1$ the second mode is displaced by $e^{i\delta}$, so that $t$ in that contribution becomes $t\cos\delta+u\sin\delta$. Hence the matter density times $RV$ is
$$
 \frac S2 [4+b((3+\cos\delta)t+\sin\delta\,u)].
$$
The Gauss potential is a first harmonic. Its squared gradient is even under the antipodal map, so the electric field contributes no first energy moment here. Its momentum also vanishes initially. Counting that field energy once preserves the matter result.

To obtain the integrated gradient momentum at this instant one may take the free evolution with the same initial spinors. The matter momentum on the launch slice is the same, since the covariant derivatives remove the local potential and the spatial connection is unchanged. For a constant-radius free evolution the continuity of energy gives $P_f=\partial_\tau D_f$ in conformal time. Each occupied interference term evolves as $t\cos(\omega\tau)+h u\sin(\omega\tau)$. The paired deficit gives the same term, with $\omega\tau$ replaced by $\omega\tau+\delta$ only in the displaced leg. Differentiating and using the mean squares $\langle t^2\rangle=\langle u^2\rangle=1/4$ yields
$$
 (D_t,D_u)=\frac{Sb}{8}(3+\cos\delta,\sin\delta),\qquad
 (P_t,P_u)=\frac b2(-\sin\delta,\cos\delta-1).
$$
The other two first harmonics vanish. The tests evaluate the signed momentum directly from the local symmetric spinor tensor and integrate the degree-three or lower polynomials on eight axis points. This free comparison only computes the launch observables of the displaced state.

The prescribed radius has $H=0$ at launch. Since $b>1-\mu_0^2$ and $S>4$, throughout $0\le\delta\le10^{-4}$ the new source has $D_t>1.999999$. The complementary increments must supply $D_t<-1.999999$ in the same units. Changing only the homogeneous background energy or pressure cannot accomplish this. For a nonzero displacement even choosing a different $H$ with the same launch moments cannot help, since $D_tP_u-D_uP_t=-Sb^2\sin^2(\delta/2)/4$.

## What persists at constant radius?

With no slip the free comparison is exact for the intrinsic screened pair. Then
$$
 D_t=Sb\cos(\omega\tau)/2,\qquad P_t=-2b\sin(\omega\tau).
$$
At fixed radius the linearized Hamiltonian condition on the isolated increment fails except at the isolated zeros of the cosine. If the perturbed slice is also required to have spatially constant mean curvature, then $\int f b_s=0$ and $P_f=0$ is separately necessary. The two functions above never vanish together. These constraints specify what the other sources must return. A full parent solution may require changes of the material, geometry or domain. Neither the prescribed metric nor the existence of the required return is derived here.
