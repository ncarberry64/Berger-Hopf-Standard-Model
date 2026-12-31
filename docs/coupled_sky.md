# How both shear polarizations reach the same paths

[Coupled response](BHSM_COUPLED_RESPONSE.md) · [Hamiltonian and optical kernels](coupled_rays.md) · [Tensor basis](../src/bhsm/systems/coupled_geometry.py) · [Calculation](../src/bhsm/systems/coupled_sky.py) · [Checks](../tests/test_systems_coupled_sky.py)

**On the stationary population the two shear families interact through the rays.** A perturbation of either family can affect the lapse, both shift families and all other tensors. These effects disappear between distinct polarizations in the uniform radiation limit. A single direction distribution and the same orbit phases are used for every entry.

## Use one set of vertices

Retain the [canonical optical Hamiltonian](coupled_rays.md#what-the-paths-experience), with exponential spatial strain. The angles are $\phi,\psi$, latitude $y=|z_1|^2$ and momentum ratios $X,Y$. On a reference orbit $z=z_1=Ae^{it}+Be^{-it}$ with the amplitudes given by the two [uniform orbit coordinates](coupled_rays.md#compute-the-common-response). In the orthonormal frame toward increasing $y,\phi,\psi$ the velocity and tensor coefficients are

$$
 v=\left(\frac{\operatorname{Re}(\bar z\dot z)}{\sqrt{y(1-y)}},
   \frac{X}{\sqrt y},\frac{Y}{\sqrt{1-y}}\right),\qquad
 V_j=-\frac{z}{2\sqrt y}\,v^T T_j(y)v .
$$

$T_j(y)$ suppresses the common complex phase and includes its tensor normalization $\langle T_j^*:T_j\rangle=5/8$. The columns start with the lapse including the dipole, then the first tensor family in order of radial index, its tensor curls in the same order and finally the toroidal and poloidal shifts. For each odd orbital frequency $k$, the phase average supplies the physical residue

$$
 B_k=\left\langle\overline{V_k} V_k^T
        [k(4I+XI_X+YI_Y)-I_X]\right\rangle .
$$

All $V_k$ are calculated on the same orbit. In the tensor part the direct Hamiltonian Hessian at fixed covectors is

$$
 K_{ij}=\left\langle I\left[\tfrac12(T_i v)^\dagger T_j v-\bar V_i V_j\right]\right\rangle .
$$

The lapse–tensor entries are $\langle I\bar V_h V_j\rangle$. All of these matrices use optical energy units before multiplication by $\gamma$. The direct terms and pole terms are applied together. On the saved smooth comparison, for the first tensor and its curl the two cross entries are approximately $K_{12}=-0.10932537$ and $(B_{+1})_{12}=-1.53252959$ in this polarization convention.

## Resolve the phase without sampling an axis

Let $n$ run from zero to $N-1$ in each tensor family. For the first family, write $p(y)$ for its normalized Jacobi polynomial of degree $n$. The contraction including phase, before multiplication by $-1/2$, is

$$
 Y\left[(-i\dot z-5Xz)p+2Xz(1-y)p'\right] .
$$

For the tensor curl, write $T_{rr}=\sqrt y\,R$, $T_{\phi\phi}=\sqrt y\,P$ and $T_{r\phi}=-i\sqrt{y(1-y)}R$. The second contraction is

$$
 z\left[R+\frac{P-3R}{y}X^2-\frac{2R+P}{1-y}Y^2\right]-2iX\dot z R .
$$

Here $R=(2p-(1-y)p')/(2n+4)$, and $P$ is the corresponding component in the [tensor basis](../src/bhsm/systems/coupled_geometry.py). The Jacobi equation gives $P(0)=3R(0)$ and $P(1)=-2R(1)$. The apparent divisions thus leave polynomials of degree at most $n$. Both contractions have only odd Fourier frequencies through $2n+1$. This also explains why a tensor with higher spatial degree can couple to a low orbital resonance.

Use $J$ lapse profiles above the dipole and $M$ shift profiles per family. Set $L=\max(J+1,M,N+1)$. Each vertex changes sign upon translation by $\pi$. Reflection $t\mapsto-t$ conjugates it, because the radial speed changes sign and the mixed radial entries are imaginary. We therefore need only the $L$ first-quadrant midpoint samples

$$
 t_i=\frac{\pi(i+1/2)}{2L},\qquad
 V_k=\frac1L\sum_{i=0}^{L-1}\operatorname{Re}\big[V(t_i)e^{-ikt_i}\big]
 \quad(k\ \text{odd}).
$$

These samples avoid $y=0,1$ without altering the orbit weights. The formula is the full $4L$ point sum after grouping symmetry-related samples. The direct Hessian needs one extra order for products of tensors each contracted with a single velocity. Their real parts reduce using $v_r^2=1-X^2/y-Y^2/(1-y)$ to polynomials in $y$ of degree at most $n_i+n_j+2$, so the $4L$ point mean integrates them as well.

## Cross-checks

- Keeping only the original shear rows of the larger matrices recovers the [single tensor](coupled_rays.md), including the mixed terms with both shift families.
- In uniform radiation every tensor has $\gamma K_{jj}=1/8$ and the zero-frequency response $K_{jj}-\sum_k(B_k)_{jj}/k$ vanishes. The two polarizations at a given radial index have identical residues and no cross response.
- On the opposed stationary pair, exchanging the angular planes reverses orbital frequency with the [signed transformation of the shift](coupled_rays.md#checks-on-the-signs-and-the-two-axes). Both shear families are even under reversal of velocity.
- A separate full-period integration with a displaced origin checks the frequency cutoff and the quarter-period reduction. Direct integration over the local sky at each latitude checks the canonical second derivatives. At $(J,M,N)=(14,10,10)$ increasing the two direction quadratures from 50 to 56 nodes changes each entry of $\gamma B_k$ by less than $10^{-13}$ and each entry of $\gamma K$ by less than $4\times10^{-15}$ in the numerical comparison. These checks concern the finite optical response. They do not establish convergence of the full gravitational system.
